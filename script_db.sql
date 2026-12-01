create extension if not exists pgcrypto;

create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  nome text not null,
  email text not null,
  created_at timestamptz not null default now()
);
create table if not exists public.tutores (
  id uuid primary key default gen_random_uuid(),
  nome text not null check (length(trim(nome)) between 2 and 160),
  cpf_encrypted text,
  cpf_lookup_hash text unique,
  telefone text not null,
  email text not null,
  endereco text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check ((cpf_encrypted is null) = (cpf_lookup_hash is null))
);
create table if not exists public.pets (
  id uuid primary key default gen_random_uuid(),
  tutor_id uuid not null references public.tutores(id) on delete restrict,
  nome text not null,
  especie text not null,
  raca text,
  sexo text check (sexo is null or sexo in ('Macho','Fêmea','Não informado')),
  data_nascimento date,
  peso numeric(7,2) check (peso is null or peso > 0),
  observacoes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (id, tutor_id)
);
create table if not exists public.agendamentos (
  id uuid primary key default gen_random_uuid(),
  tutor_id uuid not null references public.tutores(id) on delete restrict,
  pet_id uuid not null references public.pets(id) on delete restrict,
  data_agendamento date not null,
  horario time not null,
  tipo_atendimento text not null,
  observacoes text,
  status text not null default 'agendado' check (status in ('agendado','confirmado','concluido','cancelado')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint agendamentos_pet_tutor_fk foreign key (pet_id, tutor_id) references public.pets(id, tutor_id) on delete restrict,
  check (data_agendamento >= date '2000-01-01')
);
create index if not exists pets_tutor_id_idx on public.pets(tutor_id);
create index if not exists pets_nome_idx on public.pets using btree(nome);
create index if not exists agendamentos_data_horario_idx on public.agendamentos(data_agendamento, horario);
create index if not exists agendamentos_tutor_id_idx on public.agendamentos(tutor_id);
create index if not exists agendamentos_pet_id_idx on public.agendamentos(pet_id);
create index if not exists agendamentos_status_idx on public.agendamentos(status);

create or replace function public.touch_updated_at() returns trigger language plpgsql as $$ begin new.updated_at = now(); return new; end $$;
drop trigger if exists tutores_touch_updated_at on public.tutores;
create trigger tutores_touch_updated_at before update on public.tutores for each row execute function public.touch_updated_at();
drop trigger if exists pets_touch_updated_at on public.pets;
create trigger pets_touch_updated_at before update on public.pets for each row execute function public.touch_updated_at();
drop trigger if exists agendamentos_touch_updated_at on public.agendamentos;
create trigger agendamentos_touch_updated_at before update on public.agendamentos for each row execute function public.touch_updated_at();

alter table public.profiles enable row level security;
alter table public.tutores enable row level security;
alter table public.pets enable row level security;
alter table public.agendamentos enable row level security;
drop policy if exists "profile self read" on public.profiles;
create policy "profile self read" on public.profiles for select to authenticated using (id = auth.uid());
-- Não há policy de INSERT em profiles: associação de funcionários deve ser feita
-- por administrador via SQL/servidor, nunca pelo próprio usuário autenticado.
drop policy if exists "clinic staff tutors" on public.tutores;
create policy "clinic staff tutors" on public.tutores for all to authenticated using (exists(select 1 from public.profiles p where p.id = auth.uid())) with check (exists(select 1 from public.profiles p where p.id = auth.uid()));
drop policy if exists "clinic staff pets" on public.pets;
create policy "clinic staff pets" on public.pets for all to authenticated using (exists(select 1 from public.profiles p where p.id = auth.uid())) with check (exists(select 1 from public.profiles p where p.id = auth.uid()));
drop policy if exists "clinic staff appointments" on public.agendamentos;
create policy "clinic staff appointments" on public.agendamentos for all to authenticated using (exists(select 1 from public.profiles p where p.id = auth.uid())) with check (exists(select 1 from public.profiles p where p.id = auth.uid()));
revoke insert, update on public.tutores from authenticated;
grant select, delete on public.tutores to authenticated;
-- Equipe pode gravar apenas os campos comuns do tutor; CPF só pela Edge Function.
grant insert (nome, telefone, email, endereco), update (nome, telefone, email, endereco) on public.tutores to authenticated;
grant select, insert, update, delete on public.pets, public.agendamentos to authenticated;
grant select on public.profiles to authenticated;

-- Dados fictícios (CPF não incluído; cadastrar pela Edge Function).
-- Registros totalmente fictícios. Os CPFs não são fornecidos nem persistidos.
-- Para testar CPF, cadastre cada tutor pela interface/Edge Function após configurar as chaves.
insert into public.tutores (id,nome,telefone,email,endereco) values
('10000000-0000-4000-8000-000000000001','Ana Exemplo','(11) 90000-0001','ana.exemplo@example.invalid','Rua das Flores, 10'),
('10000000-0000-4000-8000-000000000002','Bruno Modelo','(11) 90000-0002','bruno.modelo@example.invalid','Av. Central, 20'),
('10000000-0000-4000-8000-000000000003','Carla Demonstração','(11) 90000-0003','carla.demo@example.invalid','Rua do Parque, 30') on conflict (id) do nothing;
insert into public.pets (id,tutor_id,nome,especie,raca,sexo,data_nascimento,peso) values
('20000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000001','Pipoca','Cão','SRD','Fêmea','2021-04-12',8.5),
('20000000-0000-4000-8000-000000000002','10000000-0000-4000-8000-000000000002','Nino','Gato','SRD','Macho','2020-09-03',4.2),
('20000000-0000-4000-8000-000000000003','10000000-0000-4000-8000-000000000003','Mel','Cão','Beagle','Fêmea','2019-02-15',12.0) on conflict (id) do nothing;
insert into public.agendamentos (id,tutor_id,pet_id,data_agendamento,horario,tipo_atendimento,status) values
('30000000-0000-4000-8000-000000000001','10000000-0000-4000-8000-000000000001','20000000-0000-4000-8000-000000000001',current_date + 1,'09:00','Consulta de rotina','agendado'),
('30000000-0000-4000-8000-000000000002','10000000-0000-4000-8000-000000000002','20000000-0000-4000-8000-000000000002',current_date + 2,'10:30','Vacinação','confirmado'),
('30000000-0000-4000-8000-000000000003','10000000-0000-4000-8000-000000000003','20000000-0000-4000-8000-000000000003',current_date + 3,'14:00','Retorno','agendado') on conflict (id) do nothing;
