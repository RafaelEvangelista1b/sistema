# Diagrama entidade-relacionamento

```mermaid
erDiagram
  AUTH_USERS ||--|| PROFILES : autoriza
  TUTORES ||--o{ PETS : responsavel
  TUTORES ||--o{ AGENDAMENTOS : agenda
  PETS ||--o{ AGENDAMENTOS : recebe
  AUTH_USERS { uuid id PK }
  PROFILES { uuid id PK_FK; text nome; text email; timestamptz created_at }
  TUTORES { uuid id PK; text nome; text cpf_encrypted; text cpf_lookup_hash UK; text telefone; text email; text endereco }
  PETS { uuid id PK; uuid tutor_id FK; text nome; text especie; text raca; text sexo; date data_nascimento; numeric peso }
  AGENDAMENTOS { uuid id PK; uuid tutor_id FK; uuid pet_id FK; date data_agendamento; time horario; text tipo_atendimento; text status }
```

`profiles.id` referencia `auth.users.id`. Cada tutor pode ter vários pets e consultas; cada pet e cada consulta pertence a um tutor. Cada consulta aponta para um pet.
