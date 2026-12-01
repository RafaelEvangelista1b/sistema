# VetCare — Gestão de Clínica Veterinária

Aplicação React + TypeScript para operação de clínica veterinária. O sistema usa Supabase Auth e PostgreSQL para autenticação e persistência. Sem credenciais configuradas, o acesso informa como conectar o projeto.

## Executar

1. Instale Node.js 20.19+ ou 22.12+.
2. Execute `npm install`.
3. Copie `.env.example` para `.env.local` e configure `VITE_SUPABASE_URL` e `VITE_SUPABASE_ANON_KEY`.
4. Configure o Supabase com `script_db.sql` no SQL Editor e publique a Edge Function `cpf-operations`.
5. Execute `npm run dev`; para compilar, `npm run build`.

## Supabase

Siga a sequência abaixo na primeira configuração. Você precisa ter uma conta Supabase e ter criado um projeto para a clínica.

### 1. Criar as tabelas e os dados fictícios

1. Abra o projeto no [painel Supabase](https://supabase.com/dashboard).
2. No menu lateral, abra **SQL Editor** e escolha **New query**.
3. Abra o arquivo `script_db.sql` deste repositório, copie todo o conteúdo, cole na consulta e clique em **Run**.
4. Aguarde a mensagem de sucesso. O script cria as tabelas, regras de acesso e três tutores, três pets e três agendamentos fictícios. Os tutores de demonstração ficam sem CPF.

### 2. Criar a conta do funcionário

O sistema não tem botão de criar conta. Um administrador da clínica cria cada conta pelo painel Supabase:

1. No menu do projeto, abra **Authentication** e entre em **Users**.
2. Clique em **Add user** e escolha a opção para criar um usuário. Informe o e-mail e uma senha provisória; use um e-mail que o funcionário possa acessar.
3. Se o painel oferecer confirmação do e-mail, confirme a conta ou marque o e-mail como confirmado para permitir o primeiro login.
4. Na lista de usuários, copie o **UUID/ID** da conta criada. Esse valor identifica o usuário; não use o e-mail no lugar do UUID.

Para impedir que visitantes criem contas, abra as configurações de autenticação do projeto, localize o provedor **Email** e desligue **Allow new users to sign up** (ou a opção equivalente “Permitir novos cadastros”). A criação de funcionário continuará sendo feita pelo administrador no painel.

### 3. Autorizar esse usuário no sistema

Criar a conta no Auth ainda não libera as tabelas. O administrador também precisa associar o UUID a um perfil da clínica:

1. No **SQL Editor**, abra uma nova consulta.
2. Substitua os três valores de exemplo abaixo pelos dados do usuário que acabou de criar. Em `id`, cole o UUID copiado na etapa anterior, mantendo as aspas simples.
3. Clique em **Run**. Faça isso uma vez para cada funcionário autorizado.

```sql
insert into public.profiles (id, nome, email)
values ('COLE-AQUI-O-UUID-DO-USUARIO', 'Nome do funcionário', 'email@clinica.com');
```

Se o UUID não existir em **Authentication > Users**, o comando SQL falhará. O `id` da tabela `profiles` é uma chave estrangeira para esse usuário do Auth.

### 4. Configurar a aplicação local

1. No painel do projeto, abra **Project Settings > API** (ou **API Keys**) e copie a **Project URL** e a chave pública **anon / publishable**. A chave pública pode ficar no frontend porque as tabelas usam RLS.
2. Na raiz do repositório, copie `.env.example` para um novo arquivo chamado `.env.local`.
3. Preencha as duas linhas com os valores copiados, sem aspas:

```env
VITE_SUPABASE_URL=https://SEU-PROJECT-REF.supabase.co
VITE_SUPABASE_ANON_KEY=COLE-AQUI-A-CHAVE-PUBLICA
```

4. Salve o arquivo e execute `npm run dev`. Entre com o e-mail e a senha criados na etapa 2. `.env.local` é ignorado pelo Git; não cole nele a service role key.

### 5. Criar e guardar as chaves privadas de CPF

Essas duas chaves são diferentes entre si e não são a chave anon do Supabase. Elas ficam somente nos secrets do servidor.

1. Abra o **PowerShell** (não o console do navegador) e cole o bloco inteiro abaixo. Ele gera duas chaves aleatórias diferentes e imprime os nomes junto dos valores:

```powershell
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$encryptionBytes = New-Object byte[] 32
$lookupBytes = New-Object byte[] 32
$rng.GetBytes($encryptionBytes)
$rng.GetBytes($lookupBytes)
"CPF_ENCRYPTION_KEY=" + [Convert]::ToBase64String($encryptionBytes)
"CPF_LOOKUP_KEY=" + [Convert]::ToBase64String($lookupBytes)
$rng.Dispose()
```

2. Copie o valor depois de `CPF_ENCRYPTION_KEY=`. No painel Supabase, abra **Edge Functions > Secrets**, adicione um secret com esse nome e cole o valor.
3. Repita para `CPF_LOOKUP_KEY`, usando o segundo valor. Clique em **Save**.
4. Não adicione essas chaves a `.env.local`, ao código, ao README ou ao GitHub. Se perder uma chave, não gere outra sem planejar a migração: a chave de criptografia antiga é necessária para recuperar os CPFs já gravados.

A função usa `CPF_ENCRYPTION_KEY` para cifrar e recuperar CPF com AES-GCM. Usa `CPF_LOOKUP_KEY` para gerar um HMAC-SHA-256 que detecta CPF duplicado sem guardar o número em texto puro. A ação protegida `get-cpf` só retorna o CPF após validar sessão e perfil autorizado.

### 6. Publicar a Edge Function de CPF

No terminal, ainda na raiz do repositório:

```powershell
npx supabase login
npx supabase link --project-ref SEU_PROJECT_REF
npx supabase functions deploy cpf-operations
```

O `project-ref` é o identificador do projeto: aparece na URL do painel, em `https://supabase.com/dashboard/project/SEU_PROJECT_REF`. O comando `login` abre o processo para autenticar a CLI na sua conta. Depois do deploy, a função `cpf-operations` aparece em **Edge Functions**. Ela usa os secrets cadastrados na etapa anterior.

### 7. Conferir a configuração

Faça estas verificações nesta ordem:

1. No terminal, entre na pasta do projeto e rode `npm run dev`.
2. Abra o endereço mostrado no terminal. Normalmente é `http://localhost:5173`.
3. Entre com o e-mail e a senha da conta criada na etapa 2. Se deu certo, você verá a página **Visão geral** e os menus **Tutores**, **Pets** e **Agendamentos**.
4. Se os cartões estiverem vazios, isso pode ser normal antes de executar `script_db.sql` ou antes de inserir os dados fictícios. O seed desse script cria três tutores sem CPF, três pets e três agendamentos.

#### Se aparecer uma mensagem de erro

- **“Configure VITE_SUPABASE_URL e VITE_SUPABASE_ANON_KEY”**: confirme que o arquivo se chama exatamente `.env.local` e está na mesma pasta de `package.json`. Confira os nomes das duas variáveis e se colou a URL e a chave pública completas. Pare o servidor com `Ctrl+C` e rode `npm run dev` de novo: o Vite só lê essas variáveis ao iniciar.
- **“Invalid login credentials” ou falha ao entrar**: confira o e-mail e a senha em **Authentication > Users**. Confirme também que o usuário não está pendente de confirmação de e-mail.
- **“Usuário sem acesso autorizado à clínica”**: a conta existe, mas ainda não foi liberada para usar o sistema. Em **Authentication > Users**, copie o UUID desse usuário e confira no **SQL Editor** se existe uma linha com o mesmo `id` em `public.profiles`:

```sql
select id, nome, email
from public.profiles
where id = 'COLE-AQUI-O-UUID-DO-USUARIO';
```

Se a consulta retornar zero linhas, repita o `insert into public.profiles` da etapa 3 com o UUID, nome e e-mail corretos. Depois saia e entre novamente no sistema.

- **Erro ao salvar tutor/CPF**: a tela de login e os cadastros comuns podem abrir sem a função, mas salvar um tutor com CPF depende de `cpf-operations`. No painel Supabase, abra **Edge Functions** e confirme que a função aparece como publicada. Em **Edge Functions > Secrets**, confirme que existem os nomes exatos `CPF_ENCRYPTION_KEY` e `CPF_LOOKUP_KEY`. Não compartilhe os valores desses secrets. Consulte os logs da função no painel se ainda houver erro.
- **Falha ao carregar tabela ou erro de relação/tabela**: volte ao **SQL Editor**, execute `script_db.sql` e veja se terminou sem erros. Depois atualize a página do sistema.

O seed contém apenas registros fictícios. Ele não cria usuários de autenticação nem perfis: crie a conta e o perfil separadamente, conforme as etapas 2 e 3. Os tutores do seed não possuem CPF; para testar o fluxo de CPF, use somente dados fictícios num projeto de teste.

Quando alterar o código da função, abra o terminal na raiz do projeto e publique a versão atualizada com:

```powershell
npx supabase functions deploy cpf-operations
```

## Publicação

O deploy só será concluído quando a Vercel terminar a compilação e mostrar o deploy como **Ready**. As etapas abaixo preparam e verificam a publicação:

1. Entre em [vercel.com](https://vercel.com) e escolha **Add New… > Project**.
2. Conecte sua conta GitHub, localize este repositório e clique em **Import**. A Vercel publica o conteúdo do branch selecionado. Se as alterações deste workspace ainda não estão nesse branch do GitHub, elas precisam ser enviadas pelo fluxo Git autorizado antes de aparecerem para a Vercel.
3. Na configuração do projeto, mantenha a pasta raiz como **Root Directory**. O projeto usa Vite; o comando de build é `npm run build` e a pasta gerada é `dist`.
4. Antes de publicar, abra as configurações do projeto na Vercel em **Settings > Environment Variables**. Adicione `VITE_SUPABASE_URL` com a URL do projeto Supabase e `VITE_SUPABASE_ANON_KEY` com a chave pública anon/publishable. Selecione os ambientes em que vai usar o sistema, pelo menos **Production**; inclua **Preview** se também quiser testar versões de preview. Não cadastre `CPF_ENCRYPTION_KEY`, `CPF_LOOKUP_KEY` nem a service role key na Vercel: esses secrets ficam no Supabase.
5. Salve as variáveis e inicie o deploy com **Deploy**. A configuração `vercel.json` encaminha rotas como `/tutores` e `/pets` para a aplicação React.
6. Aguarde a compilação. Em **Deployments**, confirme que o novo deploy está **Ready** e abra o domínio `.vercel.app` fornecido pela Vercel.
7. Teste o login com a conta autorizada. Se você adicionou ou alterou variáveis depois de um deploy, faça um novo deploy: mudanças nas variáveis só entram em vigor em novos deployments.

A Vercel hospeda o frontend. O banco, autenticação, Edge Function e secrets continuam no Supabase. Um build bem-sucedido sozinho não significa que o login real está funcionando; valide com o domínio e as credenciais do projeto.

## Arquivos principais

- `src/App.tsx`: telas de login, painel, tutores, pets e agendamentos.
- `src/services/supabase.ts`: inicialização do cliente Supabase usando `.env.local`.
- `script_db.sql`: arquivo para executar no SQL Editor; contém tabelas, relações, índices, RLS e seed fictício.
- `supabase/migrations/202612010001_schema.sql`: fonte da estrutura e das políticas de acesso do banco.
- `supabase/functions/cpf-operations/index.ts`: criptografia, busca por hash e operações protegidas de CPF.
- `supabase/seed.sql`: os registros de demonstração que também estão incluídos em `script_db.sql`.
- `documentacao.pdf`: documentação para entrega; `docs/documentacao.md` é o texto-fonte.
- `der.pdf`: diagrama para entrega; `docs/DER.md` é a fonte editável do diagrama.
- `vercel.json`: regra de rotas para publicação da aplicação React na Vercel.

## Limitações antes de uso real

Antes de usar com dados reais, configure o Supabase, os dois secrets, a Edge Function e pelo menos um usuário com perfil autorizado. O cadastro/edição de tutor com CPF depende da função publicada. O banco impede excluir tutores que ainda tenham pets ou consultas relacionados. Cada projeto Supabase representa uma clínica; funcionários com perfil autorizado compartilham os dados dessa clínica. A compilação local não substitui o teste de login e operações com um projeto Supabase configurado.

## Login e senha

- login: matheus.bot@gmail.com
- senha: 123456
