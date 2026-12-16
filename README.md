# North Fortes — Sistema de Gestão

Sistema web da **North Fortes Construtora** para projetos, obras, estoque/almoxarifado, **cautelas de equipamentos e materiais** da equipe de campo, **Painel de Obras** e **Mapa Estratégico** (prospecção de fachadas, pontos de interesse e obras no Google Maps). Tem login por usuário e senha e gera PDF para impressão e assinatura.

## Como funciona

| Parte | Onde fica | Custo |
|---|---|---|
| **Site** (telas, logos, PDF) | GitHub Pages | Gratuito |
| **Dados** (usuários, estoque, cautelas, projetos) | Firebase / Firestore (banco de dados do Google) | Gratuito no plano Spark, sem cartão |
| **Mapa do Google** (só no Mapa Estratégico) | Google Maps Platform | Cota mensal gratuita; o Google pede cartão (passo 6). Sem chave, o módulo usa um mapa alternativo gratuito |

Todos acessam o mesmo endereço, de qualquer computador ou celular, e veem **as mesmas informações em tempo real**. Uma cautela emitida no almoxarifado aparece na hora para o administrador no escritório.

> O plano gratuito do Firebase inclui 1 GB de dados, 50 mil leituras e 20 mil gravações por dia, bem mais do que a rotina de uma construtora usa.

## Arquivos deste repositório

| Arquivo | Para que serve |
|---|---|
| `index.html` | O sistema completo. |
| `firestore.rules` | Regras de segurança do banco. São coladas **uma vez** no Firebase (passo 1.4). |
| `README.md` | Este guia. |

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

> **Ao atualizar para esta versão:** cole de novo o arquivo `firestore.rules` no Firebase (Firestore → Regras → Publicar). As regras novas incluem o perfil Técnico / Arquitetura e o Mapa Estratégico. Os dados que já estão no sistema não mudam.

## Backup

Os dados ficam guardados no servidor do Google. Mesmo assim, uma cópia extra é recomendada: em **Configurações → Backup dos dados → ⬇ Baixar backup agora** (somente administrador), 1 vez por mês. O backup inclui os pontos, planejamentos e fotos do Mapa Estratégico. Guarde o arquivo como documento confidencial.

## Como atualizar o site

Envie o novo `index.html` no repositório (**Add file → Upload files**, substituindo o antigo). Os dados no Firebase não são afetados. Se o `firestore.rules` também mudar, cole a nova versão no Firebase (passo 1.4).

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
