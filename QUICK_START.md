# 🚀 Guia Rápido de Instalação - AutoRPA Studio

**Tempo estimado:** 10-15 minutos  
**Dificuldade:** Fácil

---

## 📋 Pré-requisitos

Você precisa ter instalado:

- ✅ **Node.js 24.13.1** (já instalado)
- ✅ **Python 3.14.3** (já instalado)
- ❌ **Docker Desktop** (precisa instalar)
- ❌ **pnpm** (precisa instalar)
- ❌ **Poetry** (precisa instalar)

---

## 🎯 Opção 1: Início Rápido com Docker (RECOMENDADO)

### Passo 1: Instalar Docker Desktop

1. **Download:** https://www.docker.com/products/docker-desktop/
2. **Instalar** e reiniciar o computador se necessário
3. **Verificar instalação:**
   ```bash
   docker --version
   docker compose version
   ```

### Passo 2: Configurar Variáveis de Ambiente

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# O arquivo .env já vem com valores padrão funcionais
# Você pode editá-lo depois se necessário
```

### Passo 3: Iniciar Aplicação

```bash
# Iniciar todos os serviços (frontend, backend, postgres, redis)
docker compose up -d

# Ver logs em tempo real
docker compose logs -f
```

### Passo 4: Aguardar Inicialização

Aguarde 30-60 segundos para todos os serviços iniciarem.

### Passo 5: Acessar Aplicação

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

### Passo 6: Fazer Login

Use as credenciais padrão:
```
Email: admin@autorpa.local
Senha: admin123
```

⚠️ **IMPORTANTE:** Altere a senha após o primeiro login!

---

## 💻 Opção 2: Desenvolvimento Local

### Passo 1: Instalar Ferramentas

#### 1.1 Instalar pnpm
```bash
npm install -g pnpm
```

#### 1.2 Instalar Poetry
```powershell
# PowerShell (executar como Administrador)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
```

Adicionar Poetry ao PATH:
- Abrir "Variáveis de Ambiente"
- Adicionar `%APPDATA%\Python\Scripts` ao PATH
- Reiniciar terminal

#### 1.3 Instalar PostgreSQL
1. Download: https://www.postgresql.org/download/windows/
2. Instalar com configurações padrão
3. Criar database:
   ```sql
   CREATE DATABASE autorpa_db;
   CREATE USER autorpa WITH PASSWORD 'autorpa_password';
   GRANT ALL PRIVILEGES ON DATABASE autorpa_db TO autorpa;
   ```

#### 1.4 Instalar Redis
1. Download: https://github.com/microsoftarchive/redis/releases
2. Instalar e iniciar serviço

### Passo 2: Configurar Backend

```bash
# Navegar para backend
cd backend

# Instalar dependências
poetry install

# Ativar ambiente virtual
poetry shell

# Instalar navegadores Playwright
playwright install chromium

# Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com suas configurações

# Executar migrations
alembic upgrade head

# Popular banco de dados
python scripts/seed_data.py
```

### Passo 3: Configurar Frontend

```bash
# Navegar para frontend (em outro terminal)
cd frontend

# Instalar dependências
pnpm install

# Configurar variáveis de ambiente
cp .env.example .env.local
```

### Passo 4: Iniciar Servidores

**Terminal 1 - Backend:**
```bash
cd backend
poetry shell
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
pnpm dev
```

### Passo 5: Acessar Aplicação

- **Frontend:** http://localhost:3000
- **Backend:** http://localhost:8000/docs

---

## 🧪 Verificar Instalação

### 1. Verificar Backend

```bash
# Testar health check
curl http://localhost:8000/health

# Deve retornar:
# {"status":"healthy","database":"connected","redis":"connected"}
```

### 2. Verificar Frontend

Abra http://localhost:3000 no navegador. Você deve ver a página de login.

### 3. Testar Autenticação

1. Acesse http://localhost:3000/login
2. Entre com:
   - Email: `admin@autorpa.local`
   - Senha: `admin123`
3. Você deve ser redirecionado para o dashboard

---

## 🐛 Solução de Problemas

### Problema: Docker não inicia

**Erro:** `docker: command not found`

**Solução:**
1. Instalar Docker Desktop
2. Reiniciar computador
3. Verificar se Docker Desktop está rodando

### Problema: Porta já em uso

**Erro:** `Port 3000 is already in use`

**Solução:**
```bash
# Parar containers
docker compose down

# Ou alterar porta no .env
FRONTEND_PORT=3001
```

### Problema: Database connection error

**Erro:** `could not connect to server`

**Solução:**
```bash
# Verificar se PostgreSQL está rodando
docker compose ps

# Reiniciar serviços
docker compose restart postgres backend
```

### Problema: Poetry não encontrado

**Erro:** `poetry: command not found`

**Solução:**
1. Verificar se Poetry foi instalado
2. Adicionar ao PATH: `%APPDATA%\Python\Scripts`
3. Reiniciar terminal

### Problema: pnpm não encontrado

**Erro:** `pnpm: command not found`

**Solução:**
```bash
npm install -g pnpm
```

---

## 📝 Comandos Úteis

### Docker

```bash
# Iniciar serviços
docker compose up -d

# Ver logs
docker compose logs -f

# Ver logs de um serviço específico
docker compose logs -f backend

# Parar serviços
docker compose stop

# Parar e remover containers
docker compose down

# Parar e remover volumes (CUIDADO: apaga dados)
docker compose down -v

# Rebuild de imagens
docker compose build
docker compose up -d --build

# Executar comando em container
docker compose exec backend bash
docker compose exec frontend sh
```

### Backend

```bash
# Ativar ambiente virtual
poetry shell

# Instalar dependências
poetry install

# Executar servidor
uvicorn src.main:app --reload

# Executar testes
pytest

# Executar testes com cobertura
pytest --cov=src --cov-report=html

# Formatação de código
black src tests
ruff check src tests --fix

# Migrations
alembic revision --autogenerate -m "descrição"
alembic upgrade head
alembic downgrade -1

# Popular banco de dados
python scripts/seed_data.py
```

### Frontend

```bash
# Instalar dependências
pnpm install

# Executar servidor de desenvolvimento
pnpm dev

# Build de produção
pnpm build
pnpm start

# Executar testes
pnpm test

# Executar testes com UI
pnpm test:ui

# Executar testes com cobertura
pnpm test:coverage

# Linting
pnpm lint
pnpm lint:fix

# Formatação
pnpm format
```

---

## 🎯 Próximos Passos

Após a instalação bem-sucedida:

1. ✅ **Explorar a Interface**
   - Fazer login
   - Navegar pelo dashboard
   - Testar modo escuro/claro

2. ✅ **Ler Documentação**
   - [README.md](./README.md) - Visão geral
   - [ARCHITECTURE.md](./ARCHITECTURE.md) - Arquitetura
   - [PROJECT_STATUS.md](./PROJECT_STATUS.md) - Status do projeto

3. ✅ **Testar API**
   - Acessar http://localhost:8000/docs
   - Testar endpoints de autenticação
   - Explorar documentação OpenAPI

4. 🚧 **Começar Desenvolvimento**
   - Implementar workflow builder
   - Adicionar execution engine
   - Integrar AI agents

---

## 📚 Recursos Adicionais

### Documentação
- [README.md](./README.md) - Documentação principal
- [ARCHITECTURE.md](./ARCHITECTURE.md) - Arquitetura detalhada
- [PROJECT_STATUS.md](./PROJECT_STATUS.md) - Status atual
- [backend/README.md](./backend/README.md) - Backend docs
- [frontend/README.md](./frontend/README.md) - Frontend docs

### Guias Rápidos
- [backend/AUTH_ENDPOINTS_QUICK_START.md](./backend/AUTH_ENDPOINTS_QUICK_START.md)
- [frontend/AUTH_PAGES_QUICK_START.md](./frontend/AUTH_PAGES_QUICK_START.md)
- [frontend/TAILWIND_GLASSMORPHISM_GUIDE.md](./frontend/TAILWIND_GLASSMORPHISM_GUIDE.md)
- [frontend/FRAMER_MOTION_QUICK_START.md](./frontend/FRAMER_MOTION_QUICK_START.md)

### Links Úteis
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Next.js Docs](https://nextjs.org/docs)
- [Docker Docs](https://docs.docker.com/)
- [Poetry Docs](https://python-poetry.org/docs/)
- [pnpm Docs](https://pnpm.io/)

---

## ✅ Checklist de Instalação

### Opção Docker
- [ ] Docker Desktop instalado
- [ ] `.env` configurado
- [ ] `docker compose up -d` executado
- [ ] Frontend acessível em http://localhost:3000
- [ ] Backend acessível em http://localhost:8000
- [ ] Login funcionando

### Opção Local
- [ ] pnpm instalado
- [ ] Poetry instalado
- [ ] PostgreSQL instalado e rodando
- [ ] Redis instalado e rodando
- [ ] Backend dependencies instaladas
- [ ] Frontend dependencies instaladas
- [ ] Migrations executadas
- [ ] Seed data executado
- [ ] Backend rodando em http://localhost:8000
- [ ] Frontend rodando em http://localhost:3000
- [ ] Login funcionando

---

## 🎉 Pronto!

Se você chegou até aqui e tudo está funcionando, **parabéns!** 🎊

Você agora tem o AutoRPA Studio rodando localmente e está pronto para começar a desenvolver.

### Credenciais Padrão
```
Email: admin@autorpa.local
Senha: admin123
Tenant: Default Organization
```

### URLs Importantes
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## 💬 Precisa de Ajuda?

- 📖 Consulte [PROJECT_STATUS.md](./PROJECT_STATUS.md) para status detalhado
- 🐛 Veja a seção "Solução de Problemas" acima
- 📚 Leia a documentação completa no [README.md](./README.md)
- 🔍 Verifique os logs: `docker compose logs -f`

---

**Boa sorte com o desenvolvimento!** 🚀
