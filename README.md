# North Fortes — Sistema de Gestão

Sistema web da **North Fortes Construtora** para projetos, obras, estoque/almoxarifado e **cautelas de equipamentos e materiais** da equipe de campo. Tem login por usuário e senha e gera PDF para impressão e assinatura.

## Como funciona

| Parte | Onde fica | Custo |
|---|---|---|
| **Site** (telas, logos, PDF) | GitHub Pages | Gratuito |
| **Dados** (usuários, estoque, cautelas, projetos) | Firebase / Firestore (banco de dados do Google) | Gratuito no plano Spark, sem cartão |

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

| Permissão | Administrador | Almoxarife | Técnico / Engenharia | Somente consulta |
|---|:-:|:-:|:-:|:-:|
| Ver dashboard, estoque e cautelas | ✔ | ✔ | ✔ | ✔ |
| Projetos, cronograma, obras/RDO (editar) | ✔ | — | ✔ | — |
| Documentos (adicionar/excluir) | ✔ | ✔ | ✔ | — |
| Cadastrar itens, entradas e almoxarifados | ✔ | ✔ | — | — |
| Emitir cautela e registrar devolução | ✔ | ✔ | — | — |
| Cancelar cautela | ✔ | — | — | — |
| Financeiro | ✔ | — | — | — |
| Configurações e usuários | ✔ | — | — | — |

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

A aba **Painel de Obras** (menu Operação) é um painel completo por obra, igual ao painel do Sítio Castro. Só **Administrador** e **Técnico / Engenharia** veem essa aba.

**Ao abrir a aba**, você escolhe entre:
- **abrir o painel de uma obra existente**: os cards mostram avanço físico × previsto, contrato, gasto, lucro projetado e situação (No prazo / Atrasada);
- **+ Nova obra**: cadastre nome, cliente, contrato e impostos, e as etapas com receita, meta de custo e datas. Há modelos prontos de etapas (obra residencial, reforma, topografia).

**Trazer o painel antigo do Sítio Castro:** no painel antigo, clique em **Baixar backup (.json)**. Aqui, em **+ Nova obra**, escolha esse arquivo no campo "Importar um painel antigo". O sistema traz etapas, gastos, recebimentos, avanços e a lixeira, e preenche o nome e o contrato.

**Dentro de cada obra**, três abas:
1. **Dashboards**: indicadores, evolução financeira, andamento, despesas por período, composição do custo, custo × meta, físico × financeiro, lucro por etapa, rentabilidade, alertas, fornecedores e últimos lançamentos. Tudo com filtros por período, etapa e tipo de custo.
2. **Lançamentos e controle**: avanço físico por etapa com Curva S, gasto × meta × receita, resultado por etapa (meta e receita editáveis na tabela), lançar gasto, recebimentos e aditivos, lista de gastos com CSV, e materiais do almoxarifado enviados à obra (se ela estiver vinculada a um projeto). Inclui também lixeira e cópias de segurança.
3. **Equipe e estrutura**: organograma da obra (quem responde a quem) e a lista da equipe.

Só o **Administrador** pode excluir uma obra (em Editar obra → Excluir obra, digitando o nome para confirmar).

> **Ao atualizar para esta versão:** cole de novo o arquivo `firestore.rules` no Firebase (Firestore → Regras → Publicar). As regras novas incluem o Painel de Obras.

## Backup

Os dados ficam guardados no servidor do Google. Mesmo assim, uma cópia extra é recomendada: em **Configurações → Backup dos dados → ⬇ Baixar backup agora** (somente administrador), 1 vez por mês. Guarde o arquivo como documento confidencial.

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
