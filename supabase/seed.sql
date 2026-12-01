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
