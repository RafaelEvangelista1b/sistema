# VetCare — Documentação do Sistema

## Introdução e problema

Clínicas que controlam cadastros e consultas manualmente podem perder informações, duplicar registros e ter dificuldade para acompanhar retornos. O VetCare reúne as informações de tutores, pets e agendamentos em uma aplicação web.

## Objetivo e solução

Disponibilizar autenticação, painel com indicadores e operações de consulta, cadastro, edição, pesquisa e exclusão de registros, com relacionamentos mantidos no PostgreSQL. O sistema se adapta a computadores e celulares.

## Tecnologias e arquitetura

Frontend: HTML5, React, TypeScript, Vite, Tailwind CSS e React Router. Backend gerenciado: Supabase Auth, PostgreSQL, RLS e Edge Functions Deno. A aplicação usa a chave pública anon no navegador; operações privilegiadas da Edge Function usam secrets do Supabase. A publicação SPA está preparada para Vercel.

## Requisitos funcionais

- RF01 Autenticar e encerrar sessão com Supabase Auth.
- RF02 Proteger as rotas internas e recuperar a sessão após atualização.
- RF03 Exibir indicadores reais e próximos atendimentos.
- RF04 Cadastrar, pesquisar, editar e excluir tutores, respeitando relações.
- RF05 Cadastrar e editar pets obrigatoriamente associados a tutores.
- RF06 Cadastrar, pesquisar, filtrar por data/status, editar e excluir agendamentos.
- RF07 Apresentar tutor e pet vinculados a cada atendimento.
- RF08 Criptografar CPF no servidor e impedir duplicidade por HMAC.

## Requisitos não funcionais

- RNF01 Interface responsiva e acessível por teclado.
- RNF02 Persistência PostgreSQL e integridade por chaves e constraints.
- RNF03 Segredos nunca incluídos no cliente ou repositório.
- RNF04 Políticas RLS em todas as tabelas privadas.
- RNF05 Não simular dados quando o Supabase não estiver conectado.

## Regras de negócio

Cada pet deve possuir tutor. Agendamento deve referenciar tutor e pet correspondentes. Status aceitos: agendado, confirmado, concluido e cancelado. CPF é validado, cifrado com AES-GCM e não armazenado em claro. Um HMAC separado permite busca/deduplicação sem revelar CPF. Acesso é restrito a usuários com perfil previamente autorizado pela administração.

## Funcionalidades

O login valida e-mail e senha. O painel agrega totais das tabelas e lista atendimentos futuros. As páginas de gestão oferecem busca, tabela e modal de inclusão/edição. Agenda dispõe de filtro de data e status e ordena pelo horário. Telas vazias e mensagens de erro são exibidas quando aplicável.

## Banco de dados

`profiles` associa funcionário a `auth.users`; `tutores` armazena dados pessoais e CPF cifrado; `pets` referencia tutor; `agendamentos` referencia tutor e pet. Índices auxiliam buscas e ordenação. O DER está em `docs/DER.md`.

## Segurança

RLS protege as quatro tabelas. A equipe só recebe acesso após um administrador inserir seu perfil. A Edge Function verifica JWT e perfil autorizado. CPF usa AES-GCM com IV aleatório; HMAC-SHA-256 com segredo distinto atende busca exata. Uma ação protegida permite recuperação do CPF quando necessária. Configure secrets de 32 bytes no Supabase. Não registrar CPFs em logs. A chave service role nunca deve sair da Edge Function.

## Instalação e execução

Consulte `README.md`: instale dependências, configure `.env.local`, execute o script SQL, publique a Edge Function e rode `npm run dev`. Para produzir o bundle, use `npm run build`.

## Configuração Supabase

Crie projeto, execute `script_db.sql` no SQL Editor, crie usuário em Authentication e associe-o a `profiles` com UUID do Auth. Defina `CPF_ENCRYPTION_KEY` e `CPF_LOOKUP_KEY` como base64 de chaves distintas de 32 bytes. Faça deploy da função `cpf-operations`. Os registros de seed são fictícios e não contêm CPFs.

## Hospedagem Vercel

Conecte o repositório GitHub, configure as variáveis públicas `VITE_SUPABASE_URL` e `VITE_SUPABASE_ANON_KEY`, use build `npm run build` e saída `dist`. As rotas são reescritas via `vercel.json`. Configure Edge Functions e secrets no Supabase.

## Dados de demonstração

O seed cria três tutores fictícios, três pets e três agendamentos. Os CPFs ficam ausentes até que sejam cadastrados por operação protegida; perfis de Auth são criados manualmente para não presumir IDs inexistentes.
