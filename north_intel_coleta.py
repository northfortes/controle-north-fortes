#!/usr/bin/env python3
"""
NORTH INTEL — coletor de licitações (roda no GitHub Actions, sem dependências externas).

Fonte oficial: PNCP (Portal Nacional de Contratações Públicas), lido pela API de Dados Abertos
do Compras.gov.br (dadosabertos.compras.gov.br), que espelha as contratações da Lei 14.133
de órgãos federais, estaduais e municipais.

Gera, na pasta dados/north-intel/:
  radar.json      licitações de engenharia/obras abertas ou encerradas há pouco (para o Radar)
  historico.json  contratações de engenharia com resultado e vencedores (Inteligência competitiva)
  status.json     data da última coleta, totais, erros e fontes

Configuração por variáveis de ambiente (opcionais):
  NI_UFS            estados, separados por vírgula            (padrão: RO)
  NI_MODALIDADES    códigos de modalidade do Compras.gov.br    (padrão: 3,5,6 = concorrência, pregão, dispensa)
  NI_DIAS_RADAR     dias de publicação consultados a cada coleta (padrão: 150)
  NI_DIAS_HISTORICO dias mantidos no histórico                 (padrão: 365)
  NI_MAX_VENCEDORES consultas de vencedores por coleta          (padrão: 400)
"""
import json, os, re, sys, time, unicodedata, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timedelta, timezone

BASE = 'https://dadosabertos.compras.gov.br'
EP_CONTRATACOES = '/modulo-contratacoes/1_consultarContratacoes_PNCP_14133'
EP_RESULTADOS = '/modulo-contratacoes/3.1_consultarResultadoItensContratacoes_PNCP_14133_Id'
_AQUI = os.path.dirname(os.path.abspath(__file__))
_RAIZ = os.path.dirname(_AQUI) if os.path.basename(_AQUI) == 'scripts' else _AQUI
PASTA = os.environ.get('NI_PASTA') or os.path.join(_RAIZ, 'dados', 'north-intel')
UFS = [u.strip().upper() for u in os.environ.get('NI_UFS', 'RO').split(',') if u.strip()]
MODALIDADES = [int(m) for m in os.environ.get('NI_MODALIDADES', '3,5,6').split(',') if m.strip()]
DIAS_RADAR = int(os.environ.get('NI_DIAS_RADAR', '150'))
DIAS_HIST = int(os.environ.get('NI_DIAS_HISTORICO', '365'))
MAX_VENC = int(os.environ.get('NI_MAX_VENCEDORES', '400'))
TAM_PAG = int(os.environ.get('NI_TAM_PAGINA', '500'))
PAUSA = float(os.environ.get('NI_PAUSA', '1.2'))
FUSO = timezone(timedelta(hours=-4))  # Porto Velho
AGORA = datetime.now(FUSO)
ERROS = []
CHAMADAS = {'ok': 0, 'falhas': 0}

# ---------------- classificação por segmento (mesmas regras do site) ----------------
SEGMENTOS = [
    ('pavimentacao', 'Pavimentação', r'paviment|asfalt|cbuq|recapeament|tapa[- ]?buraco|bloquete|paver|meio[- ]fio|sarjet|lajot|tratamento superficial'),
    ('drenagem', 'Drenagem', r'drenage|galeria|bueiro|boca de lobo|pluvia|canal |canaliza|tubula[cç]'),
    ('terraplenagem', 'Terraplenagem', r'terraplen|terraplan|aterro|cascalh|patrolament|encasc'),
    ('rodoviaria', 'Obras rodoviárias', r'rodovi|estrada|vicinal|ponte|acostament|\bbr[- ]?\d{3}|\bro[- ]?\d{3}|travessia|bueiros? celular|obra de arte'),
    ('edificacoes', 'Edificações', r'constru[cç][aã]o d[eao]s? (?:\d+ |\(\w+\) )*(?:escola|creche|unidade|predio|edificio|sede|ginasio|quadras?|campos? de futebol|arquibancada|posto|centro|hospital|ubs|forum|nucleo|residencia|casa|moradia|galpao|barrac|cemiterio|biblioteca|teatro|mercado|feira|terminal|delegacia|quartel)|edifica[cç]|unidades habitaciona'),
    ('reformas', 'Reformas', r'reforma|revitaliza|recupera[cç][aã]o d|restaura|adequa[cç][aã]o (?:f[ií]sica|predial|de espa)|requalifica|substitui[cç][aã]o (?:integral )?d[aeo]s? (?:sistema de )?cobertura|pintura|impermeabiliz|cobertura|telhad'),
    ('ampliacoes', 'Ampliações', r'amplia[cç]'),
    ('manutencao', 'Manutenção predial', r'manuten[cç][aã]o (?:predial|preventiva e corretiva (?:predial|d[aeo]s? (?:edifica|predio|imove|instala))|de (?:predio|edifica|imove))|conserva[cç][aã]o predial'),
    ('urbana', 'Infraestrutura urbana', r'urbaniza|pra[cç]a|cal[cç]ada|ilumina[cç][aã]o p[uú]blica|saneament|abastecimento de [aá]gua|esgot|rede de (?:agua|distrib|coleta)|po[cç]o tubular|reservat[oó]rio|cisterna|sinaliza[cç][aã]o (?:vi[aá]ria|horizontal|vertical)|ciclovia|cercament|muro'),
    ('projetos', 'Projetos de engenharia', r'elabora[cç][aã]o (?:de )?(?:projeto|estudo)|projeto (?:b[aá]sico|executivo|arquitet|complementar|estrutural)|levantamento topogr|topografi|sondage|georreferenc|estudos? (?:geot|hidrol|ambient)'),
    ('tecnicos', 'Serviços técnicos especializados', r'supervis[aã]o|fiscaliza[cç][aã]o (?:de obra|t[eé]cnica|e acompanhamento)|gerenciamento de obra|consultoria (?:t[eé]cnica|de engenharia)|laudo|per[ií]cia|apoio [aà] fiscaliza'),
]
RX_SEG = [(k, n, re.compile(rx)) for k, n, rx in SEGMENTOS]
RX_ENG = re.compile(r'\bobras?\b|engenharia|constru[cç][aã]o (?:civil|d[aeo]s?\b)|empreitada|infraestrutura predial|manuten[cç][aã]o predial|instala[cç][oõ]es (?:f[ií]sicas|el[eé]tricas|hidr)|pavimenta|edifica[cç]|cobertura|telhad|impermeabiliz|alvenaria|estrutura met[aá]lica|pintura (?:d[aeo]s? (?:paredes|fachada|edif|predi|sala|im[oó]v)|predial|externa|interna)|forro|fachada|demoli[cç]')
# expressões que contêm "obra" mas não indicam obra (secretaria de obras, mão de obra)
RX_RUIDO = re.compile(r'secretaria (?:municipal |estadual )?de obras(?: e servi[cç]os p[uú]blicos)?|\bsemosp\b|\bseosp\b|m[aã]o[- ]de[- ]obra')
# serviços que não são de engenharia
RX_NAO_OBRA = re.compile(r'limpeza (?:de fossa|interna|predial|e desinfec|de caixa)|desentupiment|dedetiza|desratiza|vigil[aâ]ncia|portaria|motorista|recep[cç][aã]o|copeir|apoio (?:t[eé]cnico, )?administrativo|refei[cç]|g[eê]neros aliment|transporte escolar|loca[cç][aã]o de ve[ií]cul|combust[ií]ve|coffee|buffet|coquetel|\beventos?\b|\bcursos?\b|treinamento|capacita[cç][aã]o (?:d[aeo]s|profissional|t[eé]cnica)|consultoria (?:t[eé]cnica )?(?:especializada )?em gest|funer[aá]ri|transmiss[aã]o (?:ao vivo|simult)|live streaming|licen[cç]as? (?:de (?:uso|software)|corporativ|anua)|software|\bapi\b|rastreamento|telemetria|monitoramento eletr|interna[cç][aã]o|comunica[cç][aã]o institucional|caminh[aã]o[- ]cegonha|lavanderia|odontol|\bshows?\b|pirot[eé]cn|estandes?\b|tendas?\b|assessoria cont[aá]bil|piscina|jardin|poda de [aá]rvores|ro[cç]agem|elevadores?\b|grupos? geradores?|ar[- ]condicionado|climatiza|arquivos? deslizantes?|reprografia|pel[ií]cula|insulfilm|controle de (?:vetores|pragas)|coleta de (?:lixo|res[ií]duos)|res[ií]duos s[oó]lidos')
RX_NAO_OBRA_FORTE = re.compile(r'coffee|buffet|coquetel|funer[aá]ri|medicina do trabalho|engenharia cl[ií]nica|live streaming|transmiss[aã]o (?:ao vivo|simult)|caminh[aã]o[- ]cegonha|oxigenoterapia|interna[cç][aã]o em|licen[cç]as? de softwares?|servi[cç]os? odontol')
RX_OBRA_FORTE = re.compile(r'\bobras?\b|constru[cç][aã]o (?:d|civil)|reforma|engenharia|pavimenta|drenagem|projetos? (?:b[aá]sico|executivo|arquitet)|edifica[cç]|amplia[cç][aã]o d|urbaniza|\bpontes?\b|bueiro|galeria|po[cç]o tubular|cobertura met|terraplen|recapeamento|sinaliza[cç][aã]o vi[aá]ria')
RX_AQUISICAO = re.compile(r'aquisi[cç]|\bcompra\b|fornecimento (?:parcelado )?de (?:materia|equip|pe[cç]as|insumo|massa|combust|tubo|ve[ií]cul)')
RX_SERVICO = re.compile(r'execu[cç]|presta[cç][aã]o de servi|servi[cç]os? de|\bobras? de|constru[cç][aã]o|reforma|instala[cç]|implanta[cç]|contrata[cç][aã]o de empresa|elabora[cç]')


def normalizar(t):
    t = unicodedata.normalize('NFD', (t or '').lower())
    return ''.join(c for c in t if unicodedata.category(c) != 'Mn')


def classificar(objeto, info=''):
    obj = RX_RUIDO.sub(' ', normalizar(objeto))
    # a informação complementar só ajuda quando o objeto é curto/vago (ela costuma ter texto padrão do órgão)
    t = obj if len(obj.split()) >= 8 else obj + ' ' + RX_RUIDO.sub(' ', normalizar((info or '')[:300]))
    inicio = ' '.join(obj.split()[:20])
    if RX_NAO_OBRA_FORTE.search(inicio):
        return False, []
    nao, forte = RX_NAO_OBRA.search(obj), RX_OBRA_FORTE.search(obj)
    if nao and (not forte or nao.start() < forte.start()):
        return False, []  # o assunto principal do objeto não é obra
    aq, sv = RX_AQUISICAO.search(obj), RX_SERVICO.search(obj)
    if aq and (not sv or aq.start() < sv.start()):
        return False, []  # compra de material/equipamento: não é obra
    seg = [k for k, n, rx in RX_SEG if rx.search(t)]
    obra = bool(seg) or bool(RX_ENG.search(t))
    if obra and not seg:
        seg = ['construcao']
    return obra, seg


# ---------------- acesso à API com paciência (a API é lenta e limita excesso de chamadas) ----------------
def chamar(caminho, params, tentativas=5):
    url = BASE + caminho + '?' + urllib.parse.urlencode(params)
    espera = 5
    for n in range(1, tentativas + 1):
        try:
            req = urllib.request.Request(url, headers={'Accept': 'application/json', 'User-Agent': 'NorthIntel/1.0 (North Fortes Construtora; coleta de dados abertos)'})
            with urllib.request.urlopen(req, timeout=300) as r:
                corpo = r.read()
            CHAMADAS['ok'] += 1
            time.sleep(PAUSA)
            if not corpo.strip():
                return {}
            return json.loads(corpo)
        except urllib.error.HTTPError as e:
            codigo = e.code
            if codigo in (429, 500, 502, 503, 504) and n < tentativas:
                print(f'  ! HTTP {codigo}, nova tentativa em {espera}s', flush=True)
                time.sleep(espera); espera *= 2; continue
            CHAMADAS['falhas'] += 1
            raise RuntimeError(f'HTTP {codigo} em {caminho} {params}')
        except Exception as e:  # timeout, conexão
            if n < tentativas:
                print(f'  ! {type(e).__name__}: {e}; nova tentativa em {espera}s', flush=True)
                time.sleep(espera); espera *= 2; continue
            CHAMADAS['falhas'] += 1
            raise RuntimeError(f'{type(e).__name__} em {caminho}: {e}')


def contratacoes(uf, modalidade, dt_ini, dt_fim):
    pagina, total_pag, todos = 1, 1, []
    while pagina <= total_pag:
        t0 = time.time()
        d = chamar(EP_CONTRATACOES, {
            'pagina': pagina, 'tamanhoPagina': TAM_PAG, 'codigoModalidade': modalidade, 'unidadeOrgaoUfSigla': uf,
            'dataPublicacaoPncpInicial': dt_ini.strftime('%Y-%m-%d'), 'dataPublicacaoPncpFinal': dt_fim.strftime('%Y-%m-%d')})
        res = d.get('resultado') or []
        total_pag = d.get('totalPaginas') or 0
        print(f'  {uf} modalidade {modalidade} página {pagina}/{max(total_pag, 1)}: {len(res)} registros ({time.time() - t0:.0f}s)', flush=True)
        todos.extend(res)
        pagina += 1
    return todos


def num(v):
    try:
        return round(float(v), 2) if v is not None else None
    except (TypeError, ValueError):
        return None


def enxuto(x):
    obra, seg = classificar(x.get('objetoCompra'), x.get('informacaoComplementar'))
    cnpj, ano, seq = x.get('orgaoEntidadeCnpj') or '', x.get('anoCompraPncp'), x.get('sequencialCompraPncp')
    return {
        'id': x.get('numeroControlePNCP') or x.get('idCompra'),
        'idCompra': x.get('idCompra'),
        'orgao': x.get('orgaoEntidadeRazaoSocial'),
        'cnpj': cnpj,
        'esfera': x.get('orgaoEntidadeEsferaId'),
        'uf': x.get('unidadeOrgaoUfSigla'),
        'municipio': x.get('unidadeOrgaoMunicipioNome'),
        'ibge': x.get('unidadeOrgaoCodigoIbge'),
        'unidade': x.get('unidadeOrgaoNomeUnidade'),
        'modalidade': x.get('modalidadeNome'),
        'modoDisputa': x.get('modoDisputaNomePncp'),
        'numero': x.get('numeroCompra'),
        'ano': ano,
        'seq': seq,
        'processo': x.get('processo'),
        'objeto': (x.get('objetoCompra') or '').strip(),
        'info': (x.get('informacaoComplementar') or '').strip()[:700],
        'valorEstimado': num(x.get('valorTotalEstimado')),
        'valorHomologado': num(x.get('valorTotalHomologado')),
        'sigiloso': (x.get('orcamentoSigilosoCodigo') or 1) != 1,
        'srp': bool(x.get('srp')),
        'amparo': x.get('amparoLegalNome'),
        'instrumento': x.get('tipoInstrumentoConvocatorioNome'),
        'publicacao': x.get('dataPublicacaoPncp'),
        'abertura': x.get('dataAberturaPropostaPncp'),
        'encerramento': x.get('dataEncerramentoPropostaPncp'),
        'atualizacao': x.get('dataAtualizacaoPncp'),
        'situacao': x.get('situacaoCompraNomePncp'),
        'temResultado': bool(x.get('existeResultado')),
        'excluida': bool(x.get('contratacaoExcluida')),
        'obra': obra,
        'segmentos': seg,
        'link': f'https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}' if cnpj and ano and seq else None,
    }


def ler(nome, padrao):
    try:
        with open(os.path.join(PASTA, nome), encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return padrao


def gravar(nome, obj):
    os.makedirs(PASTA, exist_ok=True)
    caminho = os.path.join(PASTA, nome)
    tmp = caminho + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, caminho)


def data_iso(s):
    try:
        return datetime.fromisoformat(s.replace('Z', '')).replace(tzinfo=FUSO) if s else None
    except ValueError:
        return None


def main():
    t0 = time.time()
    print(f'NORTH INTEL — coleta {AGORA:%d/%m/%Y %H:%M} | UFs {UFS} | modalidades {MODALIDADES}', flush=True)
    hist_ant = ler('historico.json', {})
    base = {h['idCompra']: h for h in hist_ant.get('contratacoes', []) if h.get('idCompra')}
    primeira = not base
    dias = DIAS_HIST if primeira else DIAS_RADAR
    dt_fim, dt_ini = AGORA, AGORA - timedelta(days=dias)
    print(f'Janela de publicação: {dt_ini:%d/%m/%Y} a {dt_fim:%d/%m/%Y} ({"primeira coleta" if primeira else "coleta incremental"})', flush=True)

    brutos, consultas = [], []
    for uf in UFS:
        for m in MODALIDADES:
            try:
                r = contratacoes(uf, m, dt_ini, dt_fim)
                brutos.extend(r)
                consultas.append({'uf': uf, 'modalidade': m, 'registros': len(r), 'ok': True})
            except Exception as e:
                ERROS.append(f'{uf}/modalidade {m}: {e}')
                consultas.append({'uf': uf, 'modalidade': m, 'registros': 0, 'ok': False, 'erro': str(e)[:200]})
                print('  ERRO', e, flush=True)

    vistos = {}
    for x in brutos:  # controle de duplicidade: mesma contratação pode vir repetida entre páginas
        e = enxuto(x)
        if not e['idCompra']:
            continue
        ant = vistos.get(e['idCompra'])
        if not ant or (e['atualizacao'] or '') >= (ant['atualizacao'] or ''):
            vistos[e['idCompra']] = e
    obras = [e for e in vistos.values() if e['obra'] and not e['excluida']]
    print(f'Registros: {len(brutos)} | únicos: {len(vistos)} | engenharia/obras: {len(obras)}', flush=True)

    # ---------- radar: abertas + encerradas nos últimos 45 dias ----------
    limite_passado = AGORA - timedelta(days=45)
    radar = []
    for e in obras:
        enc = data_iso(e['encerramento'])
        if enc and enc >= limite_passado:
            radar.append(e)
    if any(not c['ok'] for c in consultas):
        # alguma consulta falhou: mantém o que já estava no radar anterior para não "sumir" licitação aberta
        ids = {e['idCompra'] for e in radar}
        for e in ler('radar.json', {}).get('itens', []):
            enc = data_iso(e.get('encerramento'))
            if e.get('idCompra') not in vistos and e.get('idCompra') not in ids and enc and enc >= limite_passado:
                e['mantidoDaColetaAnterior'] = True
                radar.append(e)
    radar.sort(key=lambda e: e['encerramento'] or '')
    abertas = [e for e in radar if (data_iso(e['encerramento']) or AGORA) >= AGORA and e['situacao'] not in ('Revogada', 'Anulada')]

    # ---------- histórico: une com a base anterior e busca vencedores novos ----------
    corte = AGORA - timedelta(days=DIAS_HIST)
    for e in obras:
        ant = base.get(e['idCompra'], {})
        novo = dict(e)
        novo['vencedores'] = ant.get('vencedores')
        novo['vencedoresEm'] = ant.get('vencedoresEm')
        base[e['idCompra']] = novo
    base = {k: v for k, v in base.items() if (data_iso(v.get('publicacao')) or AGORA) >= corte}
    # reclassifica a base inteira com as regras atuais (regras podem ter sido melhoradas)
    for k in list(base):
        ob, sg = classificar(base[k].get('objeto'), base[k].get('info'))
        if not ob:
            del base[k]
        else:
            base[k]['segmentos'] = sg
    pendentes = [v for v in base.values() if v.get('temResultado') and v.get('vencedores') is None]
    pendentes.sort(key=lambda v: v.get('publicacao') or '', reverse=True)
    print(f'Vencedores a consultar: {len(pendentes)} (limite desta coleta: {MAX_VENC})', flush=True)
    for i, v in enumerate(pendentes[:MAX_VENC]):
        try:
            d = chamar(EP_RESULTADOS, {'tipo': 'idCompra', 'codigo': v['idCompra']})
            itens = d.get('resultado') if isinstance(d, dict) else d
            venc = {}
            for it in itens or []:
                if (it.get('situacaoCompraItemResultadoNome') or '').lower().startswith('cancel'):
                    continue
                ni = it.get('niFornecedor') or it.get('nomeRazaoSocialFornecedor')
                w = venc.setdefault(ni, {'ni': it.get('niFornecedor'), 'nome': it.get('nomeRazaoSocialFornecedor'), 'porte': it.get('porteFornecedorNome'), 'valor': 0.0, 'itens': 0})
                w['valor'] = round(w['valor'] + (num(it.get('valorTotalHomologado')) or 0), 2)
                w['itens'] += 1
            v['vencedores'] = sorted(venc.values(), key=lambda w: -w['valor'])
            v['vencedoresEm'] = AGORA.isoformat(timespec='seconds')
            if (i + 1) % 25 == 0:
                print(f'  vencedores {i + 1}/{min(len(pendentes), MAX_VENC)}', flush=True)
        except Exception as e:
            ERROS.append(f'vencedores {v["idCompra"]}: {e}')
            if len([x for x in ERROS if x.startswith('vencedores')]) > 20:
                print('  muitas falhas seguidas; o restante fica para a próxima coleta', flush=True)
                break

    if not brutos and ERROS:
        # nada coletado (fonte fora do ar): registra o erro e mantém os dados anteriores intactos
        st = ler('status.json', {})
        st.update({'ultimaTentativa': AGORA.isoformat(timespec='seconds'), 'ultimaFalha': ERROS[:20], 'ok': False})
        gravar('status.json', st)
        print('Nenhum dado coletado; dados anteriores mantidos.', flush=True)
        sys.exit(1)
    hist = sorted(base.values(), key=lambda v: v.get('publicacao') or '', reverse=True)
    meta = {'fonte': 'PNCP — Portal Nacional de Contratações Públicas, via API de Dados Abertos do Compras.gov.br',
            'url': BASE, 'ufs': UFS, 'modalidades': MODALIDADES, 'atualizadoEm': AGORA.isoformat(timespec='seconds')}
    gravar('radar.json', dict(meta, total=len(radar), abertas=len(abertas), itens=radar))
    gravar('historico.json', dict(meta, dias=DIAS_HIST, total=len(hist), contratacoes=hist))
    gravar('status.json', dict(meta, ok=not ERROS or len(brutos) > 0, erros=ERROS[:50], consultas=consultas,
                               chamadas=CHAMADAS, janela={'inicio': dt_ini.strftime('%Y-%m-%d'), 'fim': dt_fim.strftime('%Y-%m-%d'), 'dias': dias},
                               totais={'registros': len(brutos), 'unicos': len(vistos), 'obras': len(obras), 'radar': len(radar), 'abertas': len(abertas),
                                       'historico': len(hist), 'comVencedor': sum(1 for h in hist if h.get('vencedores'))},
                               duracaoSegundos=round(time.time() - t0)))
    print(f'Concluído em {time.time() - t0:.0f}s | radar {len(radar)} ({len(abertas)} abertas) | histórico {len(hist)} | erros {len(ERROS)}', flush=True)


if __name__ == '__main__':
    main()
