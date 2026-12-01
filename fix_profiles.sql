-- Rode no SQL Editor do Supabase (como administrador).
-- 1) Diagnóstico: usuários do Auth que NÃO têm perfil (por isso não conseguem gravar nada).
select u.id, u.email
from auth.users u
left join public.profiles p on p.id = u.id
where p.id is null;

-- 2) Correção: cria o perfil de todos os usuários existentes.
--    Se quiser liberar só alguns, adicione: and u.email in ('fulano@email.com')
insert into public.profiles (id, nome, email)
select u.id, coalesce(u.raw_user_meta_data->>'nome', split_part(u.email,'@',1)), u.email
from auth.users u
where u.email is not null
on conflict (id) do nothing;

-- 3) Libera a gravação de tutores sem CPF direto pelo sistema (campos comuns apenas).
grant insert (nome, telefone, email, endereco), update (nome, telefone, email, endereco) on public.tutores to authenticated;
