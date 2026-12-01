"""Gera os PDFs do projeto sem dependências externas."""
from pathlib import Path
from textwrap import wrap

ROOT = Path(__file__).resolve().parent.parent

def pdf_file(path, pages):
    objects = [None, b"<< /Type /Catalog /Pages 2 0 R >>", None]
    page_ids = []
    for stream in pages:
        page_id = len(objects)
        content_id = page_id + 1
        page_ids.append(page_id)
        objects.extend([None, b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream"])
    objects[2] = ("<< /Type /Pages /Kids [" + " ".join(f"{i} 0 R" for i in page_ids) + f"] /Count {len(page_ids)} >>").encode()
    for index, page_id in enumerate(page_ids):
        content_id = page_id + 1
        objects[page_id] = f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 {len(objects)} 0 R /F2 {len(objects)+1} 0 R >> >> /Contents {content_id} 0 R >>".encode()
    objects.extend([b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"])
    # Font refs were calculated before these objects were appended.
    output = bytearray(b"%PDF-1.4\n% VetCare\n")
    offsets = [0]
    for n, obj in enumerate(objects[1:], 1):
        offsets.append(len(output)); output.extend(f"{n} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref = len(output); output.extend(f"xref\n0 {len(objects)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]: output.extend(f"{offset:010d} 00000 n \n".encode())
    output.extend(f"trailer\n<< /Size {len(objects)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode())
    path.write_bytes(output)

def txt(x, y, text, size=10, bold=False, color=(.18,.24,.21)):
    encoded = text.encode('cp1252', errors='replace').hex().upper()
    r,g,b = color
    return f"{r:.3f} {g:.3f} {b:.3f} rg BT /{'F2' if bold else 'F1'} {size} Tf {x} {y} Td <{encoded}> Tj ET\n".encode()

def doc_page(title, sections, page_no):
    parts = [b"0.965 0.976 0.969 rg 0 0 612 792 re f\n", b"0.141 0.420 0.314 rg 0 680 612 112 re f\n", txt(48,746,"VETCARE  /  GESTÃO VETERINÁRIA",11,True,(1,1,1)), txt(48,708,title,23,True,(1,1,1))]
    y=650
    for heading, body in sections:
        parts.append(txt(48,y,heading,13,True,(.141,.420,.314))); y-=21
        for paragraph in body:
            for line in wrap(paragraph, 91):
                parts.append(txt(48,y,line,9.5)); y-=14
            y-=5
        y-=9
    parts += [b"0.141 0.420 0.314 RG 48 44 m 564 44 l S\n",txt(48,27,"Projeto acadêmico · Documentação técnica",8,False,(.4,.47,.43)),txt(544,27,str(page_no),8,True,(.4,.47,.43))]
    return b''.join(parts)

pages = [
 doc_page("Documentação do sistema", [
  ("Introdução e problema", ["Clínicas que controlam cadastros e consultas manualmente podem perder informações, duplicar registros e ter dificuldade para acompanhar retornos. O VetCare reúne tutores, pets e consultas numa aplicação web." ]),
  ("Objetivo e solução", ["Disponibilizar autenticação, painel com indicadores e operações de consulta, cadastro, edição, pesquisa e exclusão, mantendo relações no PostgreSQL. A interface se adapta a computadores, tablets e celulares."]),
  ("Tecnologias e arquitetura", ["Frontend: HTML5, React, TypeScript, Vite, Tailwind CSS e React Router. Serviços: Supabase Auth, PostgreSQL, RLS e Edge Functions em Deno. Hospedagem SPA preparada para Vercel." ]),
  ("Requisitos funcionais", ["RF01 autenticar e encerrar sessão; RF02 proteger rotas e recuperar sessão; RF03 apresentar totais e próximos atendimentos; RF04 gerenciar tutores; RF05 gerenciar pets associados a tutores; RF06 gerenciar consultas com busca e filtros; RF07 mostrar tutor e pet relacionados; RF08 cifrar CPF no servidor e impedir duplicidade."]),
  ("Requisitos não funcionais", ["Interface responsiva; integridade por chaves e restrições; segredos fora do cliente; políticas RLS nas tabelas privadas; sem dados simulados na aplicação quando o Supabase não está conectado."]),
 ],1),
 doc_page("Funcionalidades e dados", [
  ("Regras de negócio", ["Todo pet deve ter tutor. Cada agendamento vincula tutor e pet correspondentes. Status aceitos: agendado, confirmado, concluido e cancelado. CPF é validado, cifrado com AES-GCM e não armazenado em claro. Um HMAC separado permite deduplicação e busca exata."]),
  ("Funcionalidades", ["O login usa Supabase Auth. O painel agrega os totais reais e lista atendimentos futuros. As páginas de gestão oferecem tabela, pesquisa e formulários de inclusão/edição. A agenda tem filtros de data e status, ordenação cronológica e visualização dos relacionamentos."]),
  ("Estrutura do banco", ["profiles associa funcionário a auth.users. tutores armazena dados de contato e CPF cifrado. pets referencia tutores. agendamentos referencia tutor e pet. Índices dão suporte às consultas por relacionamento, status e data. Consulte o DER em der.pdf e o script em script_db.sql."]),
  ("Segurança e autenticação", ["RLS protege as quatro tabelas. Um administrador autoriza funcionários inserindo seus perfis. A Edge Function verifica JWT e perfil antes de operar CPF. AES-GCM usa IV aleatório; HMAC-SHA-256 usa chave distinta. Recuperação do valor ocorre por ação protegida. A service role permanece exclusivamente no servidor. Não registre CPFs em logs."]),
 ],2),
 doc_page("Instalação e publicação", [
  ("Instalação e execução", ["Requer Node.js 20.19+ ou 22.12+. Execute npm install, copie .env.example para .env.local e informe VITE_SUPABASE_URL e VITE_SUPABASE_ANON_KEY. Configure script_db.sql no SQL Editor, publique a função CPF e rode npm run dev. Use npm run build para gerar dist." ]),
  ("Configuração do Supabase", ["Crie um projeto Supabase e execute script_db.sql. Crie usuário no Auth com cadastro público desativado. Insira seu UUID em profiles com nome e e-mail. Publique supabase/functions/cpf-operations. Configure CPF_ENCRYPTION_KEY e CPF_LOOKUP_KEY como base64 de 32 bytes aleatórios, distintos e guardados nos secrets do Supabase."]),
  ("Dados de demonstração", ["O seed cadastra três tutores, três pets e três agendamentos fictícios. CPFs não foram inventados: os tutores seed possuem CPF nulo até atualização pela função. IDs de usuários Auth também não são inventados; a associação do perfil ocorre após criar a conta." ]),
  ("Publicação na Vercel", ["Importe o repositório GitHub. Use npm run build e diretório dist. Configure VITE_SUPABASE_URL e VITE_SUPABASE_ANON_KEY nas variáveis da Vercel. vercel.json encaminha URLs da SPA para index.html. Funções e secrets permanecem no Supabase." ]),
 ],3),
]
pdf_file(ROOT/'documentacao.pdf', pages)

def box(x,y,w,h,title,lines):
    out=[f"0.141 0.420 0.314 RG 1.2 w {x} {y} {w} {h} re S\n".encode(),f"0.141 0.420 0.314 rg {x} {y+h-25} {w} 25 re f\n".encode(),txt(x+10,y+h-17,title,11,True,(1,1,1))]
    yy=y+h-44
    for line in lines:
        out.append(txt(x+10,yy,line,8.5)); yy-=15
    return b''.join(out)

der=[b"0.965 0.976 0.969 rg 0 0 612 792 re f\n",b"0.141 0.420 0.314 rg 0 680 612 112 re f\n",txt(48,746,"VETCARE  /  MODELO RELACIONAL",11,True,(1,1,1)),txt(48,708,"Diagrama entidade-relacionamento",22,True,(1,1,1))]
# Relationship connectors behind entity boxes.
der += [b"0.30 0.46 0.38 RG 1.3 w 285 522 m 337 522 l S\n",txt(296,532,"1       N",8,True,(.141,.420,.314)),b"0.30 0.46 0.38 RG 1.3 w 414 478 m 414 398 l S\n",txt(420,435,"1 : N",8,True,(.141,.420,.314)),b"0.30 0.46 0.38 RG 1.3 w 413 268 m 413 213 l S\n",txt(420,235,"1 : N",8,True,(.141,.420,.314)),b"0.30 0.46 0.38 RG 1.3 w 154 478 m 154 399 l S\n",txt(160,435,"1 : 1",8,True,(.141,.420,.314))]
der += [box(48,478,237,112,"PROFILES",["id UUID PK / FK → auth.users", "nome TEXT · email TEXT", "created_at TIMESTAMPTZ"]),box(337,478,230,112,"TUTORES",["id UUID PK", "cpf_encrypted · cpf_lookup_hash", "nome · telefone · email · endereço"]),box(300,268,267,130,"PETS",["id UUID PK · tutor_id UUID FK", "nome · espécie · raça · sexo", "nascimento · peso · observações"]),box(300,83,267,130,"AGENDAMENTOS",["id UUID PK · tutor_id UUID FK", "pet_id UUID FK · data · horário", "tipo · status · observações"])]
der += [txt(48,390,"Um tutor pode possuir vários pets e agendamentos.",10),txt(48,372,"Cada pet pertence a um tutor; cada atendimento referencia tutor e pet.",10),txt(48,354,"Profiles autoriza funcionários da clínica e referencia auth.users.",10),b"0.141 0.420 0.314 RG 48 44 m 564 44 l S\n",txt(48,27,"PK = chave primária · FK = chave estrangeira · UK = único",8,False,(.4,.47,.43))]
pdf_file(ROOT/'der.pdf',[b''.join(der)])
