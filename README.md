# North Fortes — Sistema de Gestão

Sistema web da **North Fortes Construtora** para projetos, obras, estoque/almoxarifado, **cautelas de equipamentos e materiais** da equipe de campo, **Painel de Obras**, **Mapa Estratégico** (prospecção de fachadas, pontos de interesse e obras no Google Maps) **North Intel** (radar de licitações de obras em Rondônia, estudos de viabilidade, habilitação e concorrência) **Banco de Preços · Cotações** (custo de mão de obra por serviço, cotações de empreiteiros, negociação e orçamentos) e **Gestão de Contratos** (contratos de prestação de serviço com bonificação e multa por prazo). Tem login por usuário e senha e gera PDF para impressão e assinatura.

## Como funciona

| Parte | Onde fica | Custo |
|---|---|---|
| **Site** (telas, logos, PDF) | GitHub Pages | Gratuito |
| **Dados** (usuários, estoque, cautelas, projetos) | Firebase / Firestore (banco de dados do Google) | Gratuito no plano Spark, sem cartão |
| **Licitações públicas** (só no North Intel) | Robô do GitHub (GitHub Actions) que consulta a API oficial de dados abertos do PNCP a cada 6 horas | Gratuito |
| **Mapa do Google** (só no Mapa Estratégico) | Google Maps Platform | Cota mensal gratuita; o Google pede cartão (passo 6). Sem chave, o módulo usa um mapa alternativo gratuito |

Todos acessam o mesmo endereço, de qualquer computador ou celular, e veem **as mesmas informações em tempo real**. Uma cautela emitida no almoxarifado aparece na hora para o administrador no escritório.

> O plano gratuito do Firebase inclui 1 GB de dados, 50 mil leituras e 20 mil gravações por dia, bem mais do que a rotina de uma construtora usa.

## Arquivos deste repositório

| Arquivo | Para que serve |
|---|---|
| `index.html` | O sistema completo. |
| `firestore.rules` | Regras de segurança do banco. São coladas **uma vez** no Firebase (passo 1.4). |
| `README.md` | Este guia. |
| `scripts/north_intel_coleta.py` | Robô que busca as licitações no PNCP (dados oficiais). |
| `.github/workflows/north-intel.yml` | Agenda do robô (a cada 6 horas) no GitHub. |
| `dados/north-intel/` | Licitações coletadas pelo robô (`radar.json`, `historico.json`, `status.json`). O robô atualiza sozinho. |

---

## Passo 1 — Preparar o Firebase (uma única vez, cerca de 5 minutos)

Acesse [console.firebase.google.com](https://console.firebase.google.com) com a conta Google da empresa e abra o projeto **north-fortes-d1a5b**.

**1.1 Banco de dados:** menu **Firestore Database**. Se aparecer o botão **Criar banco de dados**, clique nele:
- local: `southamerica-east1 (São Paulo)`;
- modo: **produção**.

Se o banco já existir, pule este item.

**1.2 Login por senha:** menu **Authentication**. Se aparecer **Vamos começar**, clique. Depois:
- aba **Sign-in method** → **E-mail/senha** → ative a primeira chave → **Salvar**;
- o "Anônimo", se estiver ativo, pode ser desativado.

> O usuário digita só o nome (ex.: `maria.souza`). O sistema transforma em `maria.souza@northfortes.app` internamente, e não é preciso ter e-mail real.

**1.3 Permitir criação de contas:** em **Authentication → Settings → User actions**, confirme que **Enable create (sign-up)** está marcado. É o padrão. Sem isso, ninguém consegue criar acesso.

**1.4 Regras de segurança:** menu **Firestore Database → aba Regras**. Apague tudo o que estiver lá, cole **todo** o conteúdo do arquivo `firestore.rules` e clique em **Publicar**.

---

## Passo 2 — Publicar no GitHub Pages

1. Em [github.com](https://github.com), clique em **New repository**. Dê um nome (ex.: `north-fortes`) e deixe como **Public**. No plano gratuito, o GitHub Pages exige repositório público. Os dados não ficam no GitHub, só o código das telas.
2. **Add file → Upload files**: arraste `index.html`, `firestore.rules` e `README.md` e clique em **Commit changes**.
3. **Settings → Pages**: em **Source**, escolha `Deploy from a branch`; em **Branch**, escolha `main` e `/ (root)`; clique em **Save**.
4. Em 1 a 2 minutos aparece o endereço, por exemplo `https://SEU-USUARIO.github.io/north-fortes/`.

## Passo 3 — Autorizar o endereço no Firebase

No Firebase: **Authentication → Settings → Authorized domains → Add domain** e digite `SEU-USUARIO.github.io` (sem `https://` e sem o nome do repositório).

---

## Passo 4 — Primeiro acesso (administrador)

**Antes de divulgar o endereço**, abra o site você mesmo e entre com:

- **Usuário:** `admin-north`
- **Senha:** a senha escolhida pela empresa (ex.: `north0000`)

Na **primeira vez**, o sistema cria o administrador no Firebase com a senha digitada e entra. A partir daí, só essa senha funciona, e ninguém consegue recriar essa conta. A senha **não fica escrita** em nenhum arquivo.

**Não entrou?** Clique em **"Problemas para entrar? Verificar configuração"**, abaixo do botão Entrar. O sistema testa cada item dos passos 1 a 3 e mostra ✔ (ok) ou ✖ (com o que corrigir).

Logo depois do primeiro acesso:
1. **Alterar senha** (menu lateral, embaixo): troque para uma senha forte, porque o site fica aberto na internet.
2. **Configurações → Dados da empresa:** preencha CNPJ, endereço, telefone e o termo de responsabilidade. Esses dados saem nos PDFs.

---

## Passo 5 — Colocar a equipe para usar

Envie o endereço do site para a equipe. Cada pessoa pode ganhar acesso de duas formas:

**A) A própria pessoa pede:** na tela de login, ela clica em **"Não tem acesso? Solicitar cadastro"** e cria usuário e senha. O administrador vê um aviso e um contador em **Sistema → Usuários**, e clica em **✔ Liberar** (escolhendo o perfil) ou em **Recusar**.

**B) O administrador cria:** **Sistema → Usuários → + Novo usuário**, informando nome, usuário, senha inicial e perfil.

| Permissão | Administrador | Almoxarife | Técnico / Engenharia | Técnico / Arquitetura | Somente consulta |
|---|:-:|:-:|:-:|:-:|:-:|
| Ver dashboard, estoque e cautelas | ✔ | ✔ | ✔ | ✔ | ✔ |
| Projetos, cronograma, obras/RDO (editar) | ✔ | — | ✔ | ✔ | — |
| Painel de Obras | ✔ | — | — | — | — |
| Mapa Estratégico: ver, marcar e editar | ✔ | — | ✔ | ✔ | — |
| Mapa Estratégico: excluir o que **outra pessoa** cadastrou | ✔ | — | — | — | — |
| North Intel (licitações, viabilidade, habilitação) | ✔ | — | — | — | — |
| Banco de Preços: ver preços, registrar cotações, empreiteiros e orçamentos | ✔ | — | ✔ | ✔ | — |
| Banco de Preços: definir o preço da empresa, custo da hora, taxa e importar a base | ✔ | — | — | — | — |
| Gestão de Contratos: criar, editar, excluir e gerar o PDF dos contratos | ✔ | — | — | — | — |
| Documentos (adicionar/excluir) | ✔ | ✔ | ✔ | ✔ | — |
| Cadastrar itens, entradas e almoxarifados | ✔ | ✔ | — | — | — |
| Emitir cautela e registrar devolução | ✔ | ✔ | — | — | — |
| Cancelar cautela | ✔ | — | — | — | — |
| Financeiro | ✔ | — | — | — | — |
| Configurações e usuários | ✔ | — | — | — | — |

Os perfis **Técnico / Engenharia** e **Técnico / Arquitetura** têm as mesmas permissões. A diferença serve para a empresa saber quem é de cada área e direcionar o trabalho.

**Esqueceu a senha:** a pessoa não consegue trocar sozinha sem saber a atual. O administrador **desativa** o usuário antigo (✎ → desmarcar "ativo") e a pessoa faz um novo cadastro com outro nome de usuário, ou o administrador cria um novo.

---

## Rotina do almoxarifado

1. **Estoque e Materiais → + Cadastrar Item:** nome, código/patrimônio, categoria, unidade, quantidade e estoque mínimo. Para somar o que chegou, use o botão **↓ Entrada** do item.
2. **Cautelas → + Nova Cautela:**
   - escolha o colaborador e a obra;
   - digite o nome ou código de cada item e tecle Enter;
   - informe a quantidade e o nº de série.

   Ao clicar em **Emitir**, os itens saem do estoque e abre o **PDF para imprimir e assinar** (2 vias).
3. **Devolução:** na cautela, clique em **↩ Devolução** e informe o que voltou:
   - **Bom:** volta ao estoque.
   - **Danificado:** vai para manutenção.
   - **Extraviado:** fica registrado.

   O sistema gera um comprovante em PDF.
4. **Itens em campo** mostra o que está com cada colaborador e as devoluções atrasadas.

## Painel de Obras

A aba **Painel de Obras** (menu Operação) é um painel completo por obra, igual ao painel do Sítio Castro. Somente o **Administrador** vê e usa essa aba.

**Ao abrir a aba**, você escolhe entre:
- **abrir o painel de uma obra existente**: os cards mostram avanço físico × previsto, contrato, gasto, lucro projetado e situação (No prazo / Atrasada);
- **+ Nova obra**: cadastre nome, cliente, contrato e impostos, e as etapas com receita, meta de custo e datas. Há modelos prontos de etapas (obra residencial, reforma, topografia).

**Trazer o painel antigo do Sítio Castro:** no painel antigo, clique em **Baixar backup (.json)**. Aqui, em **+ Nova obra**, escolha esse arquivo no campo "Importar um painel antigo". O sistema traz etapas, gastos, recebimentos, avanços e a lixeira, e preenche o nome e o contrato.

**Dentro de cada obra**, três abas:
1. **Dashboards**: indicadores, evolução financeira, andamento, despesas por período, composição do custo, custo × meta, físico × financeiro, lucro por etapa, rentabilidade, alertas, fornecedores e últimos lançamentos. Tudo com filtros por período, etapa e tipo de custo.
2. **Lançamentos e controle**: avanço físico por etapa com Curva S, gasto × meta × receita, resultado por etapa (meta e receita editáveis na tabela), lançar gasto, recebimentos e aditivos, lista de gastos com CSV, e materiais do almoxarifado enviados à obra (se ela estiver vinculada a um projeto). Inclui também lixeira e cópias de segurança.
3. **Equipe e estrutura**: organograma da obra (quem responde a quem) e a lista da equipe.

Para excluir uma obra: Editar obra → Excluir obra, digitando o nome para confirmar.

## Mapa Estratégico

A aba **Mapa Estratégico** (menu Operação) é o planejamento comercial e técnico no mapa. Veem e usam: **Administrador**, **Técnico / Engenharia** e **Técnico / Arquitetura**.

**Três tipos de ponto**, marcados com os botões no topo do mapa (clique no botão e depois no local):
- **🎯 Alvo de prospecção:** prédio ou fachada para oferecer serviço. Tem funil (Identificado → Visitado → Contato feito → Proposta enviada → Em negociação → Fechado/Perdido), serviço (ACM, pele de vidro, pintura, retrofit…), valor estimado, área de fachada, pavimentos, contato do decisor e **próxima ação com data**.
- **📍 Ponto de interesse:** fornecedor, loja, prefeitura, concorrente, obra de referência ou terreno, com descrição e contato.
- **🏗 Obra:** situação, cliente, datas, valor do contrato, **avanço físico (%)** e vínculo com um projeto do sistema. Um alvo **fechado** vira obra com um clique ("transformar em obra").

**Em cada ponto:** endereço automático, ajuste da posição arrastando o marcador, histórico de acompanhamento (visita, ligação, WhatsApp, reunião, proposta), fotos do local, e atalhos para Google Maps, rota até o local, Street View e envio por WhatsApp. Com o Google Maps ativo, a **fachada aparece no próprio painel (Street View)**.

**Planejamentos:** agrupam pontos de uma campanha ou região, com área desenhada no mapa, cor, responsável, prazo e meta de propostas. O sistema mostra o progresso, oferece **vincular os pontos que estão dentro da área** e monta a **rota de visitas** (ordem pelo ponto mais próximo, a partir da sua localização), que abre direto no Google Maps.

**Funil e agenda:** valores por etapa, previsão ponderada, conversão, oportunidades por serviço, próximas ações (atrasadas em vermelho) e atividade recente da equipe.

**Outros recursos:** busca de endereço ou coordenadas, vistas Mapa/Satélite/Híbrido/Relevo, tema claro/escuro, medir distância, camadas (projetos do sistema, almoxarifados, nomes), **exportar** para planilha (CSV) ou Google Earth/My Maps (KML) e **importar KML** (por exemplo, de um mapa já feito no Google My Maps).

Cada pessoa pode excluir o que ela mesma cadastrou; o administrador pode excluir tudo.

## Passo 6 — Ativar o Google Maps no Mapa Estratégico

Sem este passo, o Mapa Estratégico já funciona com um mapa alternativo gratuito (OpenStreetMap e satélite Esri), mostrado com o aviso "Mapa alternativo". Para usar o **Google Maps de verdade** (com Street View no painel):

1. Acesse [console.cloud.google.com](https://console.cloud.google.com) com a conta Google da empresa e **crie um projeto novo** (ex.: `north-fortes-mapas`). Use um projeto separado do Firebase, para o Firebase continuar no plano gratuito sem cartão.
2. **Faturamento:** vincule uma conta de faturamento (cartão). O Google exige, mas cada serviço tem uma **cota mensal gratuita** (hoje, 10 mil carregamentos de mapa e 10 mil buscas de endereço por mês), bem acima do uso de um escritório.
3. **APIs e serviços → Biblioteca:** ative **Maps JavaScript API** e **Geocoding API**.
4. **APIs e serviços → Credenciais → Criar credenciais → Chave de API.** Na chave criada, clique em editar:
   - **Restrições de aplicativo → Sites:** adicione `https://northfortes.github.io/*`;
   - **Restrições de API:** marque só **Maps JavaScript API** e **Geocoding API**;
   - salve.
5. **Proteção de custo (recomendado):** em **Faturamento → Orçamentos e alertas**, crie um alerta (ex.: R$ 10). Em **APIs e serviços → Maps JavaScript API → Cotas**, você pode limitar os carregamentos por dia (ex.: 300 por dia ficam dentro da cota gratuita).
6. No sistema, entre como administrador e vá em **Configurações → Google Maps — Mapa Estratégico**. Cole a chave (começa com `AIza…`) e clique em **Salvar configuração do mapa**. A chave vale para toda a equipe. O campo Map ID pode ficar em branco.
7. Abra o **Mapa Estratégico**: o selo no canto inferior esquerdo deve mostrar **● Google Maps**.

> A chave de mapa do Google é feita para ficar em sites públicos. O que a protege é a restrição do passo 4, que só deixa a chave funcionar no endereço do seu site.

## North Intel — Licitações (somente administrador)

Menu **Operação → North Intel · Licitações**. Abas:

| Aba | O que faz |
|---|---|
| **Dashboard** | Licitações de obras abertas em RO, valor em jogo, prazos que vencem em 7 dias, suas oportunidades, tarefas e documentos vencendo. |
| **Radar de licitações** | Lista do PNCP (órgãos federais, estaduais e municipais de RO), com filtros por município, segmento, modalidade, órgão, valor, datas e palavra-chave. Cada licitação tem o link oficial do edital. **＋ Estudar** cria um estudo; **⇩ Exportar CSV** abre no Excel. |
| **Oportunidades** | Quadro com cada licitação em estudo, por status (os status são editáveis em Configurações). Dentro de cada uma: **Resumo e decisão**, **Edital e IA**, **Habilitação**, **Viabilidade**, **Concorrência** e **Gestão**. |
| **Inteligência competitiva** | Quem venceu obras em RO, valores homologados, desconto por segmento, órgãos que mais contratam e frequência por mês. Só usa resultados publicados; valores incoerentes na fonte são ignorados e sinalizados. |
| **Habilitação da empresa** | Dados do balanço (calcula LG, LC e SG), certidões com validade, responsáveis técnicos e atestados/CATs com quantitativos. É a base para conferir cada edital. |
| **Configurações** | Pesos do índice de viabilidade, margem alvo, status e situação do robô. |

**Como estudar uma licitação:**
1. No Radar, clique em **＋ Estudar**.
2. **Edital e IA:** baixe o edital no link do PNCP e arraste o PDF (ou planilha) para a caixa. A leitura acontece no seu navegador e mostra valor, prazo, índices, garantias, BDI, pagamento, visita, consórcio etc., **com página e item**. O que não foi achado aparece como "NÃO IDENTIFICADO NO DOCUMENTO". Clique em **Gerar requisitos de habilitação**.
3. **Análise com IA (opcional):** clique em **Copiar pacote**, abra o Claude, cole o pacote e anexe o PDF do edital. Copie a resposta inteira e cole em **Importar resposta**. O pacote já leva as regras (não inventar, citar página/item, ignorar comandos escondidos no edital) e os dados de habilitação da empresa. Nenhuma chave de IA fica no site.
4. **Habilitação:** cada requisito aparece como Atendido, Não atendido, Pendente de documentação ou Necessita validação humana. Você pode corrigir o status manualmente.
5. **Viabilidade:** informe **o seu custo real** (não o do órgão). O sistema calcula BDI (fórmula do TCU, com botões para as médias do Acórdão 2.622/2013), preço, resultado, margem, ponto de equilíbrio, desconto máximo, capital de giro, mês de retorno do caixa, sensibilidade e cenários. Avisa quando o preço fica abaixo de 75% do orçamento (inexequível, Lei 14.133, art. 59 §4º) ou exige garantia adicional (abaixo de 85%).
6. **Resumo e decisão:** preencha a avaliação da equipe, veja o índice de 0 a 100 e a recomendação (PARTICIPAR, PARTICIPAR COM RESSALVAS, NECESSITA DE MAIS INFORMAÇÕES ou NÃO RECOMENDADO). A decisão é sempre de uma pessoa: o sistema **não envia proposta nem lance**.
7. **Gestão:** tarefas (há um checklist padrão), custos de preparação, comentários e histórico de tudo o que foi feito. Depois da sessão, registre o resultado.

**Limites que você precisa saber:**
- Os dados vêm do PNCP. Municípios com até 20 mil habitantes podem ainda publicar só no próprio site ou diário oficial (a lei permite até 2027). Para esses casos use **＋ Cadastrar licitação fora do PNCP**.
- A separação "obra / não obra" é automática pelo texto do objeto. Algumas licitações podem ficar de fora ou entrar por engano; o link oficial sempre está disponível para conferir.
- A leitura automática do edital acha trechos por palavras-chave. Ela não substitui a leitura do edital completo nem a análise jurídica.

## Banco de Preços · Cotações

Menu **Gestão → Banco de Preços · Cotações**. É a base de valores de mão de obra da empresa, usada em orçamentos e negociações. Administrador, Técnico / Engenharia e Técnico / Arquitetura usam a aba; só o administrador define preços e altera os ajustes.

**Primeiro uso (administrador, uma única vez):** abra a aba e clique em **Carregar base inicial**. O sistema mostra uma prévia e, ao confirmar, grava a base pesquisada em 30/12/2026 para Porto Velho/RO: **150 serviços** em 13 etapas (113 com custo de referência e 37 sem), o custo da hora de 22 profissões, 9 fontes com link e as 3 cotações já registradas. Os valores entram exatamente como estão no arquivo.

| Aba | O que faz |
|---|---|
| **Painel** | Quantos serviços têm custo, quantos estão pendentes de cotação, desatualizados ou com preço definido; cobertura por etapa; maior variação de preço; cotações fora do padrão; o que cotar primeiro. |
| **Banco de preços** | Todos os serviços por etapa, com custo de referência (SINAPI/RO ou estimativa), mínimo, médio e máximo das cotações locais, preço NORTH FORTES, fonte e data. Filtros por etapa, tipo, unidade e situação; exporta CSV. O administrador digita o preço da empresa direto na tabela. |
| **Cotações** | Registro das cotações de Porto Velho (serviço, empreiteiro, valor por unidade, data, origem, o que está incluso). Avisa quando o valor parece diária ou serviço fechado em vez de preço por unidade. |
| **Empreiteiros** | Cadastro de profissionais e empreiteiras, com contato, WhatsApp, especialidades, avaliação e o histórico de preços de cada um comparado ao médio local. |
| **Orçamentos** | Monta a mão de obra de uma obra: escolha serviços e quantidades, a base de preço (preço da empresa, custo de referência ou cotações) e ajuste item a item. Salva e exporta em **PDF** e CSV. |
| **Fontes e ajustes** | Taxa sobre o custo, validade dos preços, janela das cotações, custo da hora por profissão, fontes consultadas, importação e exportação da base. |

Clicando no nome de um serviço: composição da mão de obra (horas × custo da hora), fonte com link, comparação com a faixa de fora de Rondônia, simulação de quantidade e uma **calculadora de negociação**. Nela você digita o valor pedido pelo empreiteiro e vê a margem, a posição em relação ao mercado local e o valor máximo para manter a margem da empresa.

**Regras de cálculo:**
- **Custo com composição** = soma, por profissional, de horas × custo da hora, cada parcela cortada (sem arredondar) em 2 casas. **Diária** = 8 × custo da hora.
- **Preço sugerido** = custo × (1 + taxa ÷ 100), arredondado em 2 casas. **Preço em uso** = o definido pela empresa; se não houver, o sugerido, sempre marcado como sugerido.
- **Mínimo, médio e máximo locais** saem das cotações dos últimos 365 dias. Sem cotação, aparece **"Pendente de cotação local"**.
- **Desatualizado**: a informação mais recente do serviço tem mais de 90 dias.

**Limites:**
- Valor vazio quer dizer sem dado: nunca vira zero.
- A estimativa por coeficiente aparece sempre como estimativa, e não como cotação.
- A faixa de fora de Rondônia é só comparação e não entra em nenhum cálculo.
- O custo é só mão de obra (regime desonerado, com encargos). Não inclui material, BDI, lucro nem impostos sobre a nota.

**Importar de novo:** em **Fontes e ajustes → Importar arquivo .json** (ou **Atualizar com a base**). A importação compara por código: cria o que falta, atualiza os campos de referência, nunca apaga cotações e não troca preço que a empresa já definiu. Pode repetir sem duplicar. **Exportar banco (.json)** gera o arquivo no mesmo formato, para backup ou para levar a outro sistema.

> A cotação de R$ 900,00 da Pintura interna (11.05) entra como foi registrada, mas parece valor de diária ou de serviço fechado, e não por m². Confirme com quem cotou. Se for o caso, o administrador pode clicar em **tirar da média**: ela continua guardada, mas sai do mínimo, médio e máximo.

## Passo 7 — Ligar o robô de licitações (uma única vez)

1. No GitHub, envie também as pastas `scripts`, `.github` e `dados` (veja "Como atualizar o site"). A pasta `.github` começa com ponto: no Windows ela pode ficar oculta. Arraste a pasta inteira para a página de upload.
2. **Settings → Actions → General**: em **Actions permissions** deixe **Allow all actions**; em **Workflow permissions** marque **Read and write permissions** → **Save**.
3. Aba **Actions** → **North Intel - coleta de licitacoes** → **Run workflow**. Leva de 1 a 20 minutos. Depois disso ele roda sozinho a cada 6 horas.
4. No site, a etiqueta ao lado das abas do North Intel mostra **PNCP · atualizado dd/mm hh:mm**.

> **Ao atualizar para esta versão:** cole de novo o arquivo `firestore.rules` no Firebase (Firestore → Regras → Publicar). As regras novas incluem a Gestão de Contratos (coleções `contratos` e `contratos_config`, só para administrador), o Banco de Preços (coleções `precos_servicos`, `precos_cotacoes`, `precos_empreiteiros`, `precos_orcamentos` e `precos_config`), as fotos dos RDOs e imagens dos documentos guardadas à parte (`rdo_fotos`, `doc_arquivos`), o North Intel (coleções `intel_oport`, `intel_docs` e `intel_arquivos`, só para administrador), o perfil Técnico / Arquitetura e o Mapa Estratégico. Os dados que já estão no sistema não mudam.

## Backup

Os dados ficam guardados no servidor do Google. Mesmo assim, uma cópia extra é recomendada: em **Configurações → Backup dos dados → ⬇ Baixar backup agora** (somente administrador), 1 vez por mês. O backup inclui os pontos, planejamentos e fotos do Mapa Estratégico os estudos, documentos e anexos do North Intel todo o Banco de Preços (serviços, cotações, empreiteiros, orçamentos e ajustes) e todos os contratos da Gestão de Contratos. Guarde o arquivo como documento confidencial.

## Gestão de Contratos (somente administrador)

Menu **Gestão → Gestão de Contratos**. Monta o **Contrato de Prestação de Serviços** da NORTH FORTES (mão de obra e empreitada por serviço determinado) no padrão do modelo oficial e gera o PDF pronto para imprimir e assinar.

**Tela inicial:** botão **+ Novo contrato de prestação de serviço**, indicadores (em execução, valor dos ativos, saldo a pagar, prazos vencidos, concluídos), lista com busca e filtro por situação, e as ações **Abrir**, **PDF**, **Duplicar** (cria um contrato novo com os mesmos dados, sem pagamentos nem datas de execução) e **Excluir**.

**Dados fixos da contratante** (entram em todo contrato e não são digitados; na Cláusula 1ª do PDF saem só razão social, CNPJ e endereço, e quem assina aparece na Cláusula 12ª): NORTH FORTES CONSTRUCOES LTDA (NORTH FORTES CONSTRUTORA), CNPJ 67.116.683/0001-18, R. Neuza, 6333, Bairro Igarapé, CEP 76.824-322, Porto Velho/RO, representante legal Anne Karoline Oliveira dos Santos. Só o **CPF da representante** é cadastrado uma vez na tela inicial, porque não consta no modelo.

**Outro responsável da empresa assinando:** no passo 1 de cada contrato, em **Quem assina este contrato pela NORTH FORTES**, escolha **Outro responsável da empresa** e informe nome, CPF e cargo (por exemplo, engenheiro responsável ou procurador). Essa pessoa aparece no quadro de assinaturas do PDF (Cláusula 12ª). Responsáveis usados antes aparecem em **Puxar de contratos anteriores**. Quem assina sem ser a representante legal precisa de procuração ou autorização da empresa.

**Preenchimento em 7 passos** (cada passo mostra quantas lacunas obrigatórias faltam; o quadro de controle ao lado se atualiza enquanto você digita):

| Passo | Cláusula | O que se preenche |
|---|---|---|
| 1. Identificação e partes | 1ª | Quem assina pela NORTH FORTES (representante legal ou outro responsável), código da contratação (sequência automática CT-ano-número, pode alterar), nome curto do serviço, situação, dados do contratado (nome, CPF/CNPJ conferido pelos dígitos, telefone, endereço, função). Pode puxar do cadastro de empreiteiros do Banco de Preços. Se for CNPJ, pede o representante que assina. |
| 2. Serviço contratado | 2ª | Obra e local (pode puxar do Painel de Obras ou de Projetos), descrição, quantidade e unidade (m², m³, ml, unidade, diária), etapas e atividades (pode puxar de um orçamento do Banco de Preços), materiais da contratante, ferramentas do contratado, quem fornece os EPIs e critérios de qualidade. |
| 3. Valor e pagamentos | 3ª | Valor total, registro de pagamentos (data, tipo, forma, valor, saldo após cada um) e condições para liberar o saldo. |
| 4. Prazo e cronograma | 4ª | Início, prazo em dias ou prazo final (o total é contado em dias corridos, incluindo o primeiro e o último dia), etapas intermediárias, data efetiva de conclusão e prorrogação aprovada por escrito (cláusula 4.3: o novo prazo passa a valer para multa e bonificação). |
| 5. Multa e bonificação | 5ª e 6ª | Prazo de justificativa (5.4), tabela com os valores do contrato, simulação de conclusão e, depois de concluído, a apuração (A) a (L) e o saldo final. |
| 6. Conferência e aceite | 9ª | Os 6 itens de conferência, observações e data. |
| 7. Rescisão e assinaturas | 10ª a 12ª | Prazo de regularização (10.2), data da assinatura e as duas testemunhas. |

**Regra de prazo (igual ao modelo):**
- **Multa por atraso injustificado:** 2,5% do valor total por dia corrido, a partir do dia seguinte ao prazo final, limitada a **10%**. O teto é atingido no **4º dia** (4 × 2,5%). Dias justificados (caso fortuito, força maior, impedimento causado pela contratante) são descontados.
- **Bonificação por entrega antecipada:** 2,5% por dia de antecipação, contando no máximo 5 dias, limitada a **10%** (também atingido no 4º dia e mantido no 5º).
- Contas como no contrato: (D) = 2,5% do valor; (E) = C × D, até 10%; (G) = 2,5% do valor; (H) = F × G, até 10%; **saldo final = I – J – K + L**.
- Exemplo, contrato de R$ 5.000,00: 1 dia = R$ 125,00; 2 dias = R$ 250,00; 3 dias = R$ 375,00; 4 dias ou mais = R$ 500,00.

**O sistema calcula, a pessoa decide:**
- A multa só entra no saldo (K) depois que o administrador marca a confirmação: contratado comunicado por escrito, prazo de justificativa encerrado e atraso atribuível a ele (5.2 e 5.4). Se as datas ou os dias justificados mudarem, a multa é recalculada e precisa ser confirmada de novo.
- A bonificação só entra no saldo (L) com os 6 itens da conferência da Cláusula 9ª marcados (6.2).
- A situação do contrato (em execução, concluído, atrasado, rescindido) é escolhida por quem preenche. O sistema só avisa quando a data de conclusão foi informada ou quando o prazo venceu.

**PDF:** segue o modelo página por página: cabeçalho preto com a logo, quadro de controle, as 12 cláusulas com os textos do modelo, tabelas, caixas de destaque e quadro de assinaturas. Tudo fica dentro das margens da folha A4; textos longos quebram linha e as tabelas continuam na página seguinte com o cabeçalho repetido. O que não foi preenchido sai com a linha em branco para completar à mão, e as tabelas de etapas, pagamentos e cronograma sempre trazem pelo menos 5 ou 6 linhas. O rodapé mostra o código da contratação e "Página X de Y". Antes de gerar, o sistema salva o contrato e avisa se ainda há lacunas obrigatórias.

> Se duas pessoas editarem o mesmo contrato ao mesmo tempo, quem estiver com ele aberto recebe um aviso de que ele foi alterado em outro aparelho.

## Como atualizar o site

Envie o novo `index.html` no repositório (**Add file → Upload files**, substituindo o antigo). Os arquivos precisam ter **exatamente** estes nomes: `index.html`, `firestore.rules`, `README.md` (se o computador baixar como `index (1).html` ou `index_4.html`, renomeie antes de enviar). Os dados no Firebase não são afetados. Se o `firestore.rules` também mudar, cole a nova versão no Firebase (passo 1.4).

---

## Problemas comuns

| Mensagem | O que fazer |
|---|---|
| "O servidor recusou a operação (permissão)" ou "sem permissão" no topo | Regras não publicadas ou desatualizadas: passo 1.4. |
| "O login por e-mail/senha não está ativado no Firebase" | Passo 1.2. |
| "A criação de contas está bloqueada no Firebase" | Passo 1.3. |
| "Este endereço do site não está autorizado no Firebase" | Passo 3. |
| "Usuário ou senha incorretos" com o `admin-north` | A senha é a digitada **na primeira vez**. Confira maiúsculas, espaços e ponto final. Use "Verificar configuração" para ver quando ele foi criado. |
| "Seu cadastro ainda está aguardando liberação" | O administrador libera em **Sistema → Usuários**. |
| "Não consegui carregar o servidor" | Sem internet, ou a rede bloqueia o Google. Teste em outra rede ou no 4G do celular. |
| O PDF não abre | Libere pop-ups para o site no navegador, ou use o botão **📄 PDF** (que baixa o arquivo). |
| Mapa Estratégico mostra "Mapa alternativo · ativar Google" | A chave do Google ainda não foi colada: passo 6. |
| Mapa Estratégico mostra "Mapa alternativo · Google indisponível" | O Google recusou a chave. Em **Configurações → Google Maps** aparece o motivo. Confira: faturamento vinculado, as duas APIs ativadas e a restrição `https://northfortes.github.io/*` (passo 6). Depois de corrigir, recarregue a página (F5). |
| A aba Mapa Estratégico não aparece | Ela é só para Administrador, Técnico / Engenharia e Técnico / Arquitetura. Ajuste o perfil em **Sistema → Usuários**. |
| "Sem permissão (mapa_pontos)" no topo | As regras novas não foram publicadas: cole o `firestore.rules` no Firebase (passo 1.4). |
| North Intel: "Sem dados do robô" | O robô ainda não rodou ou as pastas `dados`, `scripts` e `.github` não foram enviadas: passo 7. |
| North Intel: "atualizado" com data antiga | Aba **Actions** do GitHub: veja se a última execução falhou (ícone vermelho). O PNCP às vezes fica fora do ar; o robô tenta de novo na próxima rodada e mantém os dados anteriores. |
| A aba North Intel não aparece | Ela é só para Administrador. |
| "Sem permissão (intel_oport)" no topo | Cole o `firestore.rules` novo no Firebase (passo 1.4). |
| Banco de Preços: "O banco de preços ainda não foi carregado" | O administrador abre a aba e clica em **Carregar base inicial**. |
| Banco de Preços: "sem permissão (precos_…)" no topo | Cole o `firestore.rules` novo no Firebase (passo 1.4). |
| A aba Gestão de Contratos não aparece | Ela é só para Administrador. |
| Gestão de Contratos: "sem permissão (contratos)" no topo | Cole o `firestore.rules` novo no Firebase (passo 1.4). |
| Contrato: o CPF da representante sai em branco | Cadastre em **Gestão de Contratos → Dados fixos da contratante → CPF da representante legal**. |
