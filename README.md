# AutoRPA Studio

<div align="center">

![AutoRPA Studio](https://img.shields.io/badge/AutoRPA-Studio-blue?style=for-the-badge)
![Version](https://img.shields.io/badge/version-0.1.0-green?style=for-the-badge)
![License](https://img.shields.io/badge/license-MIT-orange?style=for-the-badge)

**Plataforma Profissional de RPA com Integração de IA**

Uma solução moderna e escalável para automação de processos robóticos com interface visual low-code e agentes de IA inteligentes.

[Características](#-características) •
[Tecnologias](#-tecnologias) •
[Instalação](#-instalação) •
[Uso](#-uso) •
[Arquitetura](#-arquitetura) •
[Documentação](#-documentação)

</div>

---

## 📸 Screenshots

<div align="center">

### Login
![Login](docs/screenshots/login.png)

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Workflows
![Workflows](docs/screenshots/workflows.png)

</div>

---

> 📊 **Status atual da integração end-to-end:** veja [`INTEGRATION_REPORT.md`](./INTEGRATION_REPORT.md) — backend, frontend e DB validados via Playwright em 29/04/2026.

---

## 📋 Índice

- [Sobre o Projeto](#-sobre-o-projeto)
- [Características](#-características)
- [Tecnologias](#-tecnologias)
- [Arquitetura](#-arquitetura)
- [Pré-requisitos](#-pré-requisitos)
- [Instalação](#-instalação)
- [Uso](#-uso)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Desenvolvimento](#-desenvolvimento)
- [Testes](#-testes)
- [Docker](#-docker)
- [Documentação](#-documentação)
- [Contribuindo](#-contribuindo)
- [Licença](#-licença)

---

## 🎯 Sobre o Projeto

**AutoRPA Studio** é uma plataforma profissional de Automação de Processos Robóticos (RPA) com integração de Inteligência Artificial. O sistema permite que usuários criem, executem e monitorem robôs de automação através de uma interface visual moderna e intuitiva, combinada com agentes de IA que tomam decisões inteligentes durante a execução.

### Principais Diferenciais

- 🎨 **Interface Visual Low-Code**: Construtor de workflows drag-and-drop intuitivo
- 🤖 **IA Integrada**: Agentes multimodais LLM para decisões inteligentes
- 🏢 **Multi-Tenancy**: Isolamento completo de dados entre organizações
- 🌐 **Automação Web**: Automação confiável usando Playwright
- 📄 **Inteligência Documental**: Extração inteligente de dados de PDFs, Excel e imagens
- 📊 **Monitoramento em Tempo Real**: Acompanhamento de execuções via WebSocket
- 🔒 **Segurança Avançada**: JWT, RBAC e isolamento de dados por tenant
- 🎭 **Design Moderno**: Interface com glassmorphism e animações fluidas

---

## ✨ Características

### Funcionalidades Principais

#### 🔐 Autenticação e Autorização
- Sistema completo de registro e login
- Autenticação JWT com tokens de acesso (15 min) e refresh (7 dias)
- Controle de acesso baseado em funções (RBAC)
  - **Admin**: Acesso total ao sistema
  - **Developer**: Criar, editar e executar workflows
  - **Viewer**: Apenas visualização
- Multi-tenancy com isolamento completo de dados

#### 🎨 Interface do Usuário
- Design moderno com efeitos glassmorphism
- Modo escuro/claro com persistência
- Animações suaves com Framer Motion
- Componentes acessíveis com shadcn/ui
- Responsivo para mobile, tablet e desktop

#### 🔄 Workflows ✅ Funcional (~90%)
- ✅ Construtor visual drag-and-drop (React Flow)
- ✅ Tipos de nós: Start, Click, Type, Extract, Decision, End
- ✅ Palette de nós e properties panel
- ✅ Conexões entre nós
- ✅ Persistência de workflows (PostgreSQL + Redis cache)
- ✅ API CRUD completa
- 🚧 Validação visual em tempo real (melhorias)
- 🚧 Versionamento de workflows

#### ⚡ Execução (Em Desenvolvimento)
- Motor de execução assíncrono
- Fila de execução com Redis
- Monitoramento em tempo real via WebSocket
- Captura de screenshots em cada etapa
- Logs detalhados de execução

#### 🤖 Agentes de IA (Em Desenvolvimento)
- Geração de workflows a partir de linguagem natural
- Decisões inteligentes durante execução
- Análise de screenshots para ações contextuais
- Integração com LLMs multimodais (Claude, Gemini)

---

## 🛠 Tecnologias

### Backend

| Tecnologia | Versão | Propósito |
|-----------|--------|-----------|
| **Python** | 3.12 | Linguagem principal |
| **FastAPI** | 0.115+ | Framework web assíncrono |
| **SQLAlchemy** | 2.0+ | ORM com suporte async |
| **Alembic** | 1.14+ | Migrações de banco de dados |
| **PostgreSQL** | 16 | Banco de dados relacional |
| **Redis** | 7 | Cache e fila de mensagens |
| **Pydantic** | 2.10+ | Validação de dados |
| **pytest** | 8.3+ | Framework de testes |
| **Playwright** | 1.48+ | Automação de navegador |
| **LangChain** | 0.3+ | Orquestração de agentes IA |
| **python-jose** | 3.3+ | Tokens JWT |
| **bcrypt** | - | Hash de senhas |

### Frontend

| Tecnologia | Versão | Propósito |
|-----------|--------|-----------|
| **Next.js** | 16.2+ | Framework React |
| **React** | 19.2+ | Biblioteca UI |
| **TypeScript** | 5+ | Tipagem estática |
| **Tailwind CSS** | 4+ | Framework CSS |
| **shadcn/ui** | - | Biblioteca de componentes |
| **Framer Motion** | 12.38+ | Animações |
| **React Flow** | 12.10+ | Construtor de workflows |
| **React Hook Form** | 7.74+ | Gerenciamento de formulários |
| **Zod** | 4.3+ | Validação de schemas |
| **axios** | 1.15+ | Cliente HTTP |
| **next-themes** | 0.4+ | Suporte a tema escuro |
| **Vitest** | 4.1+ | Framework de testes |

### Infraestrutura

| Tecnologia | Propósito |
|-----------|-----------|
| **Docker** | Containerização |
| **Docker Compose** | Orquestração de containers |
| **pnpm** | Gerenciador de pacotes |
| **Poetry** | Gerenciador de dependências Python |
| **Husky** | Git hooks |
| **Prettier** | Formatação de código |
| **ESLint** | Linting JavaScript/TypeScript |
| **Black** | Formatação de código Python |
| **Ruff** | Linting Python |

---

## 🏗 Arquitetura

O projeto segue os princípios de **Clean Architecture** com organização **Feature-First**:

```
autorpa-studio/
├── backend/                 # API Backend (Python/FastAPI)
│   ├── src/
│   │   ├── domain/         # Entidades e regras de negócio
│   │   ├── application/    # Casos de uso
│   │   ├── infrastructure/ # Adaptadores externos
│   │   ├── presentation/   # Controllers e middleware
│   │   └── features/       # Módulos por funcionalidade
│   │       ├── auth/       # Autenticação e autorização
│   │       ├── workflows/  # Gerenciamento de workflows
│   │       └── executions/ # Motor de execução
│   ├── tests/              # Testes
│   └── alembic/            # Migrações de banco
│
├── frontend/               # Aplicação Frontend (Next.js)
│   ├── src/
│   │   ├── app/           # App Router do Next.js
│   │   ├── components/    # Componentes reutilizáveis
│   │   ├── features/      # Módulos por funcionalidade
│   │   │   ├── auth/      # Páginas e lógica de auth
│   │   │   ├── workflows/ # Construtor de workflows
│   │   │   └── executions/# Monitoramento de execuções
│   │   └── lib/           # Utilitários e configurações
│   └── public/            # Arquivos estáticos
│
└── docker-compose.yml     # Orquestração de serviços
```

### Camadas da Clean Architecture

1. **Domain Layer**: Entidades de negócio, value objects e interfaces de repositório
2. **Application Layer**: Casos de uso e lógica de aplicação
3. **Infrastructure Layer**: Implementações de repositórios, clientes externos
4. **Presentation Layer**: Controllers, routers e middleware

Para mais detalhes, consulte [ARCHITECTURE.md](./ARCHITECTURE.md).

---

## � Screenshots & Demo

> **Nota:** Para adicionar screenshots reais, execute o projeto localmente, capture as telas e substitua os placeholders abaixo.

### Dashboard
Interface principal com estatísticas em tempo real, atividades recentes e visão geral do tenant.

```
[Dashboard Screenshot — TODO: capture after running the app]
```

### Workflow Builder
Construtor visual drag-and-drop com nodes editáveis, palette de ações e propriedades contextuais.

```
[Workflow Builder Screenshot — TODO: capture after running the app]
```

### Executions
Monitoramento de execuções com status em tempo real, detalhes de steps, logs e screenshots por etapa.

```
[Executions Screenshot — TODO: capture after running the app]
```

### AI Agent
Chat com agente de IA para geração de workflows a partir de descrições em linguagem natural.

```
[AI Agent Screenshot — TODO: capture after running the app]
```

---

## �📦 Pré-requisitos

### Desenvolvimento Local

- **Node.js** 20+ e **pnpm** 8+
- **Python** 3.12+
- **Poetry** (gerenciador de dependências Python)
- **PostgreSQL** 16+
- **Redis** 7+ (opcional — apenas para cache e fila de execução)
- **Git**

### Docker (Recomendado)

- **Docker** 24+
- **Docker Compose** 2.20+

---

## 🚀 Instalação

### ⚡ Escolha Sua Opção de Instalação

| Opção | Tempo | Dificuldade | Recomendado Para |
|-------|-------|-------------|------------------|
| **🐳 Docker** | 10 min | Fácil | Quem tem Docker instalado |
| **💻 Local** | 30 min | Média | Desenvolvimento ativo, Windows sem Docker |

---

### Opção 1: Docker (Mais Rápido)

A forma mais rápida de começar é usando Docker:

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/autorpa-studio.git
cd autorpa-studio

# 2. Configure as variáveis de ambiente
cp .env.example .env
# Edite o arquivo .env com suas configurações

# 3. Inicie todos os serviços
docker-compose up -d

# 4. Aguarde os serviços iniciarem (30-60 segundos)
docker-compose logs -f

# 5. Acesse a aplicação
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

📖 **Guia completo:** [QUICK_START.md](./QUICK_START.md)

---

### Opção 2: Desenvolvimento Local (Sem Docker)

**Ideal para:** Windows sem Docker, desenvolvimento ativo com hot-reload

**Pré-requisitos:**
- ✅ Python 3.12+ (você já tem!)
- ✅ Node.js 20+ (você já tem!)
- ❌ pnpm (precisa instalar)
- ❌ Poetry (precisa instalar)
- ❌ PostgreSQL (precisa instalar)
- ⚠️ Redis (opcional — apenas para cache e fila)

📖 **Guia completo passo a passo:** [SETUP_SEM_DOCKER.md](./SETUP_SEM_DOCKER.md)

#### Resumo Rápido

**1. Instalar ferramentas:**
```bash
# pnpm
npm install -g pnpm

# Poetry (PowerShell como Admin)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
```

**2. Instalar PostgreSQL (Redis é opcional):**
- PostgreSQL: https://www.postgresql.org/download/
- Redis (opcional): https://www.memurai.com/ (Windows) ou https://github.com/tporadowski/redis/releases

**3. Configurar Backend:**
```bash
cd backend
poetry install
poetry shell
playwright install chromium
cp .env.example .env
# Editar .env com suas configurações
alembic upgrade head
python scripts/seed_data.py
uvicorn src.main:app --reload
```

**4. Configurar Frontend:**
```bash
cd frontend
pnpm install
cp .env.example .env.local
pnpm dev
```

📖 **Guia detalhado com solução de problemas:** [SETUP_SEM_DOCKER.md](./SETUP_SEM_DOCKER.md)

---

## 💻 Uso

### Credenciais Padrão

Após a inicialização, use as seguintes credenciais para fazer login:

```
Email: admin@autorpa.com
Senha: admin123
Tenant: Default Organization
```

⚠️ **IMPORTANTE**: Altere a senha padrão após o primeiro login!

### Acessando a Aplicação

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Documentação da API (Swagger)**: http://localhost:8000/docs
- **Documentação da API (ReDoc)**: http://localhost:8000/redoc

### Fluxo Básico

1. **Registro/Login**: Acesse a página de login e entre com suas credenciais
2. **Dashboard**: Visualize suas automações e estatísticas
3. **Criar Workflow**: Use o construtor visual para criar um novo workflow (em desenvolvimento)
4. **Executar**: Execute seu workflow e monitore em tempo real (em desenvolvimento)
5. **Histórico**: Visualize logs e resultados de execuções anteriores (em desenvolvimento)

---

## 📁 Estrutura do Projeto

```
autorpa-studio/
├── .github/                # GitHub Actions e templates
├── .husky/                 # Git hooks
├── backend/                # Backend Python/FastAPI
│   ├── alembic/           # Migrações de banco de dados
│   ├── scripts/           # Scripts utilitários
│   ├── src/               # Código fonte
│   │   ├── domain/        # Camada de domínio
│   │   ├── application/   # Camada de aplicação
│   │   ├── infrastructure/# Camada de infraestrutura
│   │   ├── presentation/  # Camada de apresentação
│   │   └── features/      # Módulos de funcionalidades
│   ├── tests/             # Testes
│   ├── Dockerfile         # Dockerfile de produção
│   ├── Dockerfile.dev     # Dockerfile de desenvolvimento
│   ├── pyproject.toml     # Configuração Poetry
│   └── README.md          # Documentação do backend
│
├── frontend/              # Frontend Next.js
│   ├── src/
│   │   ├── app/          # App Router
│   │   ├── components/   # Componentes UI
│   │   ├── features/     # Módulos de funcionalidades
│   │   └── lib/          # Utilitários
│   ├── public/           # Arquivos estáticos
│   ├── Dockerfile        # Dockerfile de produção
│   ├── Dockerfile.dev    # Dockerfile de desenvolvimento
│   ├── package.json      # Dependências npm
│   └── README.md         # Documentação do frontend
│
├── docs/                  # Documentação adicional
├── .env.example          # Exemplo de variáveis de ambiente
├── .gitignore            # Arquivos ignorados pelo Git
├── docker-compose.yml    # Orquestração Docker
├── docker-compose.dev.yml# Orquestração para desenvolvimento
├── package.json          # Configuração do monorepo
├── pnpm-workspace.yaml   # Configuração do workspace pnpm
├── ARCHITECTURE.md       # Documentação da arquitetura
└── README.md             # Este arquivo
```

---

## 🔧 Desenvolvimento

### Comandos Úteis

#### Monorepo (Raiz)

```bash
# Instalar todas as dependências
pnpm install

# Executar todos os serviços em modo dev
pnpm dev

# Build de todos os projetos
pnpm build

# Executar todos os testes
pnpm test

# Linting de todo o código
pnpm lint

# Formatação de código
pnpm format

# Verificar formatação
pnpm format:check

# Docker
pnpm docker:up      # Iniciar containers
pnpm docker:down    # Parar containers
pnpm docker:logs    # Ver logs
```

#### Backend

```bash
cd backend

# Ambiente virtual
poetry shell

# Servidor de desenvolvimento
uvicorn src.main:app --reload

# Testes
pytest
pytest --cov=src --cov-report=html

# Formatação
black src tests
ruff check src tests --fix

# Migrações
alembic revision --autogenerate -m "descrição"
alembic upgrade head
alembic downgrade -1

# Scripts
python scripts/init_db.py
python scripts/seed_data.py
```

#### Frontend

```bash
cd frontend

# Servidor de desenvolvimento
pnpm dev

# Build de produção
pnpm build
pnpm start

# Testes
pnpm test
pnpm test:ui
pnpm test:coverage

# Linting e formatação
pnpm lint
pnpm lint:fix
pnpm format
```

### Padrões de Código

#### Python (Backend)

- **Formatação**: Black (line-length: 100)
- **Linting**: Ruff
- **Type Hints**: Obrigatório em todas as funções
- **Docstrings**: Google style
- **Imports**: Organizados por isort

#### TypeScript (Frontend)

- **Formatação**: Prettier
- **Linting**: ESLint
- **Convenção**: camelCase para variáveis, PascalCase para componentes
- **Imports**: Absolute imports com alias `@/`

### Git Workflow

```bash
# 1. Criar branch para feature/fix
git checkout -b feature/nome-da-feature

# 2. Fazer commits (Husky executará hooks automaticamente)
git add .
git commit -m "feat: descrição da feature"

# 3. Push e criar Pull Request
git push origin feature/nome-da-feature
```

#### Convenção de Commits

Seguimos o padrão [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` Nova funcionalidade
- `fix:` Correção de bug
- `docs:` Documentação
- `style:` Formatação de código
- `refactor:` Refatoração
- `test:` Testes
- `chore:` Tarefas de manutenção

---

## 🧪 Testes

### Backend

```bash
cd backend

# Executar todos os testes
pytest

# Testes com cobertura
pytest --cov=src --cov-report=html

# Testes específicos
pytest tests/features/auth/

# Testes com output detalhado
pytest -v -s
```

**Cobertura Mínima**: 80%

### Frontend

```bash
cd frontend

# Executar todos os testes
pnpm test

# Testes com UI interativa
pnpm test:ui

# Testes com cobertura
pnpm test:coverage

# Executar uma vez (CI)
pnpm test:run
```

### Testes E2E (Em Desenvolvimento)

```bash
# Playwright E2E tests
cd frontend
pnpm test:e2e
```

---

## 🐳 Docker

### Serviços

O `docker-compose.yml` define os seguintes serviços:

| Serviço | Porta | Descrição |
|---------|-------|-----------|
| **frontend** | 3000 | Aplicação Next.js |
| **backend** | 8000 | API FastAPI |
| **postgres** | 5432 | Banco de dados PostgreSQL |
| **redis** | 6379 | Cache e fila Redis |

### Comandos Docker

```bash
# Iniciar todos os serviços
docker-compose up -d

# Ver logs
docker-compose logs -f
docker-compose logs -f backend  # Logs de um serviço específico

# Parar serviços
docker-compose stop

# Parar e remover containers
docker-compose down

# Parar e remover volumes (CUIDADO: apaga dados)
docker-compose down -v

# Rebuild de imagens
docker-compose build
docker-compose up -d --build

# Executar comandos em containers
docker-compose exec backend bash
docker-compose exec frontend sh
docker-compose exec postgres psql -U autorpa -d autorpa_db
```

### Desenvolvimento com Docker

Para desenvolvimento com hot-reload:

```bash
# Usar docker-compose.dev.yml
docker-compose -f docker-compose.dev.yml up -d

# Ou definir como padrão
export COMPOSE_FILE=docker-compose.dev.yml
docker-compose up -d
```

### Volumes Persistentes

- `postgres_data`: Dados do PostgreSQL
- `redis_data`: Dados do Redis
- `backend_uploads`: Arquivos enviados

---

## 📚 Documentação

### Documentação Principal

- [ARCHITECTURE.md](./ARCHITECTURE.md) - Arquitetura detalhada do sistema
- [backend/README.md](./backend/README.md) - Documentação do backend
- [frontend/README.md](./frontend/README.md) - Documentação do frontend
- [backend/SETUP.md](./backend/SETUP.md) - Guia de configuração do backend

### Documentação da API

Após iniciar o backend, acesse:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Guias Rápidos

- [backend/AUTH_ENDPOINTS_QUICK_START.md](./backend/AUTH_ENDPOINTS_QUICK_START.md) - Endpoints de autenticação
- [frontend/AUTH_PAGES_QUICK_START.md](./frontend/AUTH_PAGES_QUICK_START.md) - Páginas de autenticação
- [frontend/TAILWIND_GLASSMORPHISM_GUIDE.md](./frontend/TAILWIND_GLASSMORPHISM_GUIDE.md) - Guia de glassmorphism
- [frontend/FRAMER_MOTION_QUICK_START.md](./frontend/FRAMER_MOTION_QUICK_START.md) - Guia de animações

### Diagramas

A documentação inclui diagramas Mermaid para:
- Arquitetura do sistema
- Fluxo de dados
- Fluxo de autenticação
- Fluxo de execução de workflows
- Arquitetura de deployment

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor, siga estas diretrizes:

1. **Fork** o projeto
2. Crie uma **branch** para sua feature (`git checkout -b feature/MinhaFeature`)
3. **Commit** suas mudanças (`git commit -m 'feat: Adiciona MinhaFeature'`)
4. **Push** para a branch (`git push origin feature/MinhaFeature`)
5. Abra um **Pull Request**

### Diretrizes

- Siga os padrões de código estabelecidos
- Escreva testes para novas funcionalidades
- Mantenha a cobertura de testes acima de 80%
- Atualize a documentação quando necessário
- Use commits semânticos (Conventional Commits)

Para mais detalhes, consulte [CONTRIBUTING.md](./CONTRIBUTING.md).

---

## 📄 Licença

Este projeto está licenciado sob a licença MIT - veja o arquivo [LICENSE](./LICENSE) para detalhes.

---

## 👥 Equipe

**AutoRPA Studio Team**

- Desenvolvido com ❤️ usando Clean Architecture
- Powered by FastAPI, Next.js e IA

---

## 🗺 Roadmap

### Fase 1: Fundação e Infraestrutura ✅ (Concluída)
- [x] Estrutura do monorepo
- [x] Autenticação JWT com RBAC
- [x] Multi-tenancy
- [x] Docker Compose
- [x] Interface base com glassmorphism

### Fase 2: Construtor de Workflows ✅ (~90% Concluída)
- [x] Editor visual drag-and-drop (React Flow)
- [x] Tipos de nós: Start, Click, Type, Extract, Decision, End
- [x] Palette de nós e properties panel
- [x] Conexões entre nós
- [x] Validação de workflows (backend)
- [x] Persistência de workflows (PostgreSQL + Redis)
- [x] API CRUD completa
- [ ] Melhorias: undo/redo, drag-from-palette, validação visual

### Fase 3: Motor de Execução 📋 (Planejado)
- [ ] Execução assíncrona
- [ ] Fila com Redis
- [ ] Monitoramento em tempo real
- [ ] Logs e screenshots

### Fase 4: Agentes de IA 📋 (Planejado)
- [ ] Geração de workflows por IA
- [ ] Decisões inteligentes
- [ ] Análise de screenshots
- [ ] Integração com LLMs

### Fase 5: Recursos Avançados 📋 (Planejado)
- [ ] Inteligência documental
- [ ] Integração WhatsApp
- [ ] Agendamento de execuções
- [ ] Dashboard analytics

---

## 📞 Suporte

Para suporte, abra uma [issue](https://github.com/seu-usuario/autorpa-studio/issues) no GitHub.

---

## 🙏 Agradecimentos

- [FastAPI](https://fastapi.tiangolo.com/) - Framework web moderno
- [Next.js](https://nextjs.org/) - Framework React
- [shadcn/ui](https://ui.shadcn.com/) - Componentes UI
- [React Flow](https://reactflow.dev/) - Construtor de workflows
- [Framer Motion](https://www.framer.com/motion/) - Animações
- [Playwright](https://playwright.dev/) - Automação de navegador

---

<div align="center">

**[⬆ Voltar ao topo](#autorpa-studio)**

Feito com ❤️ pela equipe AutoRPA Studio

</div>
