
# 🎓 API de Gerenciamento de Estudantes e Cursos

API REST para gerenciar **estudantes** e **cursos**, com autenticação **JWT**, controle de acesso por **papéis** (usuário e administrador) e testes automatizados. Construída com **FastAPI**, **SQLAlchemy** e **Alembic**.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![Tests](https://img.shields.io/badge/tests-pytest-green)

## 📑 Sumário

- [Visão geral](#-visão-geral)
- [Funcionalidades](#-funcionalidades)
- [Como o sistema funciona](#-como-o-sistema-funciona)
- [Tecnologias](#-tecnologias)
- [Estrutura do projeto](#-estrutura-do-projeto)
- [Modelo de dados](#-modelo-de-dados)
- [Como rodar](#-como-rodar)
- [Autenticação](#-autenticação)
- [Endpoints](#-endpoints)
- [Testes](#-testes)
- [Migrations](#-migrations-alembic)
- [Segurança](#-segurança)
- [Fluxo de desenvolvimento](#-fluxo-de-desenvolvimento-git)
- [Autor](#-autor)

## 🔎 Visão geral

O sistema separa **quem acessa o site** de **quem é aluno da escola**:

- **Usuário**: conta de login. Consulta os cursos disponíveis.
- **Administrador**: gerencia cursos e estudantes.
- **Estudante**: registro de matrícula (nome, idade, e-mail e curso). Não faz login.

## ✨ Funcionalidades

- CRUD completo de **estudantes** e **cursos**
- Busca de estudantes (`/students/search`)
- Relacionamento **1:N**: um curso tem vários estudantes, e cada estudante pode estar vinculado a um curso
- Cadastro e login com **e-mail e senha** e também com **Google**
- **Papéis de acesso**: `user` e `admin`
- Senhas armazenadas com hash **Argon2** (nunca em texto puro)
- Rotas protegidas por **token JWT**
- Validação de dados com **Pydantic** (e-mail, tamanho de campos, idade mínima)
- Versionamento do banco com **migrations (Alembic)**
- **Testes automatizados** com pytest
- Documentação interativa automática (Swagger UI)

## 👥 Como o sistema funciona

### Usuários e papéis

Qualquer pessoa pode criar uma conta e entrar no site. Todo cadastro novo nasce como `user`. Não é possível virar administrador pelo cadastro.

| Papel | O que pode fazer |
|---|---|
| **Usuário** (`user`) | Ver o próprio perfil e consultar os cursos (somente leitura) |
| **Administrador** (`admin`) | Tudo que o usuário faz, mais criar, editar e remover cursos e gerenciar estudantes |

### Estudantes (matrículas)

O estudante **não é uma conta de login**. Quem cadastra e matricula os estudantes é o administrador.

### Fluxo de matrícula

1. A pessoa cria uma conta e vê os **cursos disponíveis** no site.
2. Ela informa ao administrador o **e-mail** e o **curso** que deseja fazer.
3. O administrador cadastra o estudante e o matricula no curso escolhido.

### Regras de acesso

| Ação | Sem login | Usuário | Admin |
|---|:---:|:---:|:---:|
| Criar conta / entrar | ✅ | ✅ | ✅ |
| Listar e ver cursos | ❌ | ✅ | ✅ |
| Criar, editar e remover cursos | ❌ | ❌ | ✅ |

## 🛠 Tecnologias

| Camada | Tecnologia |
|---|---|
| Framework web | FastAPI |
| ORM | SQLAlchemy 2.x |
| Migrations | Alembic |
| Banco de dados | SQLite |
| Validação | Pydantic v2 |
| Autenticação | PyJWT + OAuth2 (password flow) + Google |
| Hash de senha | pwdlib (Argon2) |
| Configuração | pydantic-settings |
| Servidor | Uvicorn |
| Testes | pytest |

## 📁 Estrutura do projeto

```
api-gerenciamento-aluno/
└── app/
    ├── alembic/            # migrations do banco
    │   └── versions/
    ├── crud/               # acesso ao banco (apenas lógica de dados)
    │   ├── courses.py
    │   ├── student.py
    │   └── users.py
    ├── models/             # tabelas (SQLAlchemy)
    │   ├── courses.py
    │   ├── students.py
    │   └── users.py
    ├── routers/            # rotas HTTP (decidem os códigos de erro)
    │   ├── auth.py
    │   ├── courses.py
    │   └── student.py
    ├── schemas/            # contratos de entrada e saída (Pydantic)
    │   ├── courses_schemas.py
    │   ├── student_schemas.py
    │   └── user_schemas.py
    ├── tests/              # testes automatizados
    │   ├── conftest.py     # fixtures (banco em memória, client, headers)
    │   ├── test_auth.py
    │   └── test_courses.py
    ├── utill/
    │   └── security.py     # hash de senha e criação/validação de JWT
    ├── config.py           # configurações lidas do .env
    ├── database.py         # engine, sessão e Base
    ├── dependencies.py     # get_current_user e require_admin
    ├── main.py             # criação do app e registro dos routers
    ├── pytest.ini
    ├── .env.example        # modelo das variáveis de ambiente
    └── requirements.txt
```

### Arquitetura em camadas

```
Rota (routers)  →  CRUD (crud)  →  Model (models)  →  Banco
     ↑
  Schema (entrada/saída)
```

- **Routers** recebem a requisição e decidem a resposta HTTP (404, 409, 401...).
- **CRUD** contém só a lógica de banco, sem conhecer o FastAPI.
- **Schemas** definem o que entra e o que sai da API (a senha nunca é devolvida).
- **Models** representam as tabelas.

## 🗄 Modelo de dados

```
┌─────────────┐          ┌───────────────┐
│   courses   │ 1      N │   students    │
├─────────────┤◄─────────├───────────────┤
│ id          │          │ id            │
│ title       │          │ nome          │
│ description │          │ idade         │
└─────────────┘          │ email (uniq)  │
                         │ course_id FK  │
                         └───────────────┘

┌─────────────────┐
│      users      │   (contas de acesso, separadas dos estudantes)
├─────────────────┤
│ id              │
│ email (uniq)    │
│ hashed_password │
│ role            │   user | admin
└─────────────────┘
```

> `users` é separada de `students` de propósito: estudante é dado do negócio, usuário é quem acessa a API. O e-mail do estudante **não está ligado** ao e-mail de login. Um estudante pertence a **no máximo um curso**.

## 🚀 Como rodar

### Pré-requisitos

- Python 3.10 ou superior
- Git

### 1. Clonar o repositório

```bash
git clone https://github.com/moisesvinicius0101/api-gerenciamento-aluno.git
cd api-gerenciamento-aluno/app
```

### 2. Criar e ativar o ambiente virtual

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python -m venv venv
source venv/bin/activate
```

> No PowerShell, se aparecer erro de execução de scripts:
> `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar as variáveis de ambiente

```bash
# Windows
copy .env.example .env

# Linux / macOS
cp .env.example .env
```

Gere uma chave segura:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Cole o resultado em `SECRET_KEY` dentro do `.env`:

```env
SECRET_KEY=sua_chave_gerada_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

| Variável | Descrição | Padrão |
|---|---|---|
| `SECRET_KEY` | Chave usada para assinar os tokens. **Obrigatória.** | — |
| `ALGORITHM` | Algoritmo de assinatura do JWT | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Tempo de validade do token | `30` |

> ⚠️ Nunca faça commit do `.env`. Ele já está no `.gitignore`.

### 5. Criar as tabelas (migrations)

```bash
alembic upgrade head
```

### 6. Iniciar a API

```bash
uvicorn main:app --reload
```

Execute sempre de dentro da pasta `app`, para que o `.env` seja encontrado.

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### 7. Criar o primeiro administrador

Todo cadastro nasce como `user`, então o primeiro administrador é promovido direto no banco:

1. Crie a conta normalmente em `POST /auth/register`.
2. Altere o papel dessa conta para `admin`:

```bash
sqlite3 school.db "UPDATE users SET role = 'admin' WHERE email = 'seu@email.com';"
```

3. Faça login de novo para gerar um token válido.

## 🔐 Autenticação

O fluxo usa **OAuth2 com senha + token JWT (Bearer)**:

```
register → salva e-mail + hash da senha (papel: user)
login    → confere a senha e devolve um JWT
request  → header "Authorization: Bearer <token>" → rota executa
```

### Passo a passo no Swagger (`/docs`)

1. `POST /auth/register` para criar um usuário.
2. Clique em **Authorize** (cadeado no topo).
3. Preencha `username` com o **e-mail** e `password` com a senha. Deixe `client_id` e `client_secret` em branco.
4. Teste `GET /auth/me` e as demais rotas protegidas.

### Exemplo com curl

```bash
# 1. Registrar
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "usuario@email.com", "password": "senha12345"}'

# 2. Login (form-data, não JSON)
curl -X POST http://127.0.0.1:8000/auth/login \
  -d "username=usuario@email.com&password=senha12345"

# 3. Usar o token
curl http://127.0.0.1:8000/courses/ \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

> A senha precisa ter **8 a 128 caracteres**, uma letra maiúscula, um número e um símbolo. Provedores temporários conhecidos são rejeitados no cadastro.

## 📡 Endpoints

Legenda: 🔒 exige token JWT · 👑 exige token de administrador

### Auth

| Método | Rota | Descrição |
|---|---|---|
| POST | `/auth/register` | Cria um usuário (papel `user`) |
| POST | `/auth/login` | Autentica com e-mail e senha e devolve o token |
| POST | `/auth/google` | Autentica com uma credencial do Google |
| GET | `/auth/me` 🔒 | Retorna o usuário logado |

### Courses

| Método | Rota | Descrição |
|---|---|---|
| GET | `/courses/` 🔒 | Lista os cursos |
| GET | `/courses/{id_course}` 🔒 | Busca por id |
| POST | `/courses/` 👑 | Cria um curso |
| PUT | `/courses/{id_course}` 👑 | Atualiza um curso |
| DELETE | `/courses/{id_course}` 👑 | Remove um curso |

### Students 🔒

| Método | Rota | Descrição |
|---|---|---|
| GET | `/students/` | Lista os estudantes |
| GET | `/students/search` | Busca estudantes |
| POST | `/students/` | Cria um estudante |
| GET | `/students/{id_student}` | Busca por id |
| PUT | `/students/{id_student}` | Atualiza um estudante |
| DELETE | `/students/{id_student}` | Remove um estudante |

### Exemplo de resposta de estudante (com curso aninhado)

```json
{
  "id": 1,
  "nome": "Maria",
  "idade": 20,
  "email": "maria@email.com",
  "course_id": 1,
  "course": {
    "id": 1,
    "title": "Introdução ao Python",
    "description": "Curso introdutório ao Python."
  }
}
```

### Códigos de resposta

| Código | Quando acontece |
|---|---|
| 200 / 201 / 204 | Sucesso / recurso criado / removido sem conteúdo |
| 400 | Curso já cadastrado |
| 401 | Token ausente, inválido ou expirado; login incorreto |
| 403 | Usuário logado, mas sem permissão de administrador |
| 404 | Estudante ou curso não encontrado |
| 409 | E-mail já cadastrado |
| 422 | Dados inválidos (e-mail mal formatado, senha curta, etc.) |

## 🧪 Testes

Os testes usam **pytest** com um **banco SQLite em memória**, recriado a cada teste. Nenhum teste toca no `school.db`.

```bash
# dentro da pasta app
pytest              # roda tudo
pytest -v           # mostra o nome de cada teste
pytest tests/test_courses.py -v   # só um arquivo
```

O que está coberto:

- **Autenticação**: registro, login, `/auth/me` e login com Google (com mock)
- **Cursos**: CRUD completo, incluindo permissões (401 sem token, 403 para usuário comum), duplicidade (400), não encontrado (404) e validação (422)

As fixtures `client`, `user_headers` e `admin_headers` ficam no `tests/conftest.py`.

## 🧱 Migrations (Alembic)

```bash
# Aplicar todas as migrations
alembic upgrade head

# Ver a versão atual do banco
alembic current

# Criar uma nova migration após alterar um model
alembic revision --autogenerate -m "descricao da mudanca"

# Desfazer a última migration
alembic downgrade -1
```

**Importante:**

- Todo model novo precisa ser **importado no `alembic/env.py`**. Senão o autogenerate gera uma migration vazia.
- No SQLite, adicionar uma foreign key exige que a constraint tenha **nome** (o Alembic usa o modo batch).
- Sempre confira o arquivo gerado antes de rodar o `upgrade`.

## 🛡 Segurança

- Senhas com **Argon2**, nunca salvas em texto puro.
- Respostas de usuário **não incluem** senha nem hash.
- O cadastro **não aceita** definir o papel: ninguém vira admin pela API pública.
- Mensagem de login idêntica para "e-mail inexistente" e "senha errada", para não revelar quais e-mails existem.
- Verificação de senha com tempo equalizado, evitando descobrir e-mails cadastrados pelo tempo de resposta.
- Cadastro exige senha forte (8-128 caracteres, maiúscula, número e símbolo) e rejeita domínios de e-mail temporário conhecidos.
- Estudantes devem ter nome e sobrenome com letras; e-mails temporários conhecidos são rejeitados na criação e atualização.
- Login por senha limitado a **15 requisições por IP a cada 15 minutos**. Ao exceder, a API responde `429` com `Retry-After`.
- O IP é obtido da conexão (`request.client.host`); não confie em `X-Forwarded-For` enviado pelo cliente. Em produção atrás de proxy, configure o servidor para confiar somente nos proxies conhecidos.
- O limitador usa armazenamento em memória por processo; para múltiplos workers ou instâncias, configure armazenamento compartilhado (por exemplo, Redis).
- Contas criadas pelo Google não aceitam login por senha.
- E-mails normalizados em minúsculas.
- `SECRET_KEY` obrigatória: a aplicação não inicia sem ela.
- O token usa o **id** do usuário (`sub`) e tem data de expiração.

## 🌿 Fluxo de desenvolvimento (Git)

Branches por funcionalidade e Pull Requests:

```
feature/...  →  Pull Request  →  main
```

Prefixos de branch: `feat/`, `fix/`, `test/`, `docs/`.
Padrão de commits: `feat:`, `fix:`, `test:`, `refactor:`, `chore:`, `docs:`.

## 👤 Autor

**Moisés Vinícius**
GitHub: [@moisesvinicius0101](https://github.com/moisesvinicius0101)
