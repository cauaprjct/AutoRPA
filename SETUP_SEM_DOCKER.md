# 🚀 Guia de Instalação SEM Docker - AutoRPA Studio

**Para sistemas Windows sem Docker**  
**Tempo estimado:** 30-40 minutos  
**Dificuldade:** Média

---

## ✅ O Que Você Já Tem

- ✅ **Python 3.14.3** instalado
- ✅ **Node.js 24.13.1** instalado
- ✅ **Git** instalado

---

## 📋 O Que Precisa Instalar

1. **pnpm** (gerenciador de pacotes Node.js)
2. **Poetry** (gerenciador de dependências Python)
3. **PostgreSQL** (banco de dados)
4. **Redis** (opcional — apenas para cache e fila de execução)

---

## 🔧 Passo a Passo

### 1️⃣ Instalar pnpm

```bash
# Abrir PowerShell ou CMD e executar:
npm install -g pnpm

# Verificar instalação:
pnpm --version
```

**Esperado:** Deve mostrar a versão (ex: 9.x.x)

---

### 2️⃣ Instalar Poetry

```powershell
# Abrir PowerShell como Administrador e executar:
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
```

**Adicionar Poetry ao PATH:**

1. Pressione `Win + R`
2. Digite `sysdm.cpl` e pressione Enter
3. Vá em "Avançado" → "Variáveis de Ambiente"
4. Em "Variáveis do usuário", selecione "Path" e clique em "Editar"
5. Clique em "Novo" e adicione: `%APPDATA%\Python\Scripts`
6. Clique em "OK" em todas as janelas
7. **Feche e abra um novo terminal**

**Verificar instalação:**
```bash
poetry --version
```

**Esperado:** Deve mostrar a versão (ex: Poetry 1.x.x)

---

### 3️⃣ Instalar PostgreSQL

#### Opção A: PostgreSQL Portable (Recomendado - Não precisa instalar)

1. **Download:** https://github.com/garethflowers/postgresql-portable/releases
2. Baixe a versão mais recente (ex: `postgresql-16.x-windows-x64.zip`)
3. Extraia para uma pasta (ex: `C:\PostgreSQL`)
4. Execute `C:\PostgreSQL\bin\pg_ctl.exe` para iniciar

#### Opção B: Instalação Completa

1. **Download:** https://www.enterprisedb.com/downloads/postgres-postgresql-downloads
2. Baixe PostgreSQL 16 para Windows
3. Execute o instalador
4. Durante a instalação:
   - Senha do superusuário: `postgres` (anote isso!)
   - Porta: `5432` (padrão)
   - Locale: `Portuguese, Brazil`
5. Marque "Stack Builder" (opcional)

**Criar Database:**

```bash
# Abrir SQL Shell (psql) ou pgAdmin
# Conectar com usuário postgres

# Executar os comandos:
CREATE DATABASE autorpa_db;
CREATE USER autorpa WITH PASSWORD 'autorpa_password';
GRANT ALL PRIVILEGES ON DATABASE autorpa_db TO autorpa;
```

**Verificar:**
```bash
# Testar conexão
psql -U autorpa -d autorpa_db -h localhost
# Senha: autorpa_password
```

---

### 4️⃣ Instalar Redis (OPCIONAL)

> **Nota:** Redis é opcional para desenvolvimento local. O backend funciona normalmente sem Redis.  
> Só é necessário se quiser usar cache, fila de execução ou WebSocket em tempo real.
> Para desabilitar, mantenha `REDIS_ENABLED=false` no arquivo `.env`.

#### Opção A: Redis para Windows (Memurai - Recomendado)

1. **Download:** https://www.memurai.com/get-memurai
2. Baixe a versão gratuita (Developer Edition)
3. Instale normalmente
4. O serviço inicia automaticamente

#### Opção B: Redis via WSL (Se tiver WSL instalado)

```bash
# No WSL (Ubuntu)
sudo apt update
sudo apt install redis-server
sudo service redis-server start
```

#### Opção C: Redis Portable (Mais simples)

1. **Download:** https://github.com/tporadowski/redis/releases
2. Baixe `Redis-x64-5.0.14.1.zip`
3. Extraia para uma pasta (ex: `C:\Redis`)
4. Execute `redis-server.exe`

**Verificar:**
```bash
# Abrir outro terminal
redis-cli ping
# Deve retornar: PONG
```

---

### 5️⃣ Configurar Backend

```bash
# 1. Navegar para o backend
cd backend

# 2. Instalar dependências
poetry install

# 3. Ativar ambiente virtual
poetry shell

# 4. Instalar navegadores Playwright
playwright install chromium

# 5. Configurar variáveis de ambiente
cp .env.example .env
```

**Editar `backend/.env`:**

Abra o arquivo `backend/.env` em um editor de texto e configure:

```env
# Database Configuration
DATABASE_URL=postgresql+asyncpg://autorpa:autorpa_password@localhost:5432/autorpa_db

# Redis Configuration (Opcional - deixe false se não tiver Redis)
REDIS_ENABLED=false
REDIS_URL=redis://localhost:6379/0

# JWT Configuration (IMPORTANTE: Gere uma chave secreta forte)
JWT_SECRET=sua-chave-secreta-muito-forte-com-pelo-menos-32-caracteres-aqui
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# Application URLs
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Environment
ENVIRONMENT=development

# Logging
LOG_LEVEL=DEBUG

# Password Hashing
BCRYPT_SALT_ROUNDS=12
```

**Gerar JWT_SECRET forte:**
```bash
# No Python (dentro do poetry shell):
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**6. Executar migrations:**
```bash
# Ainda dentro do poetry shell
alembic upgrade head
```

**7. Popular banco de dados:**
```bash
python scripts/seed_data.py
```

**Esperado:** Deve criar um tenant padrão e um usuário admin.

---

### 6️⃣ Configurar Frontend

```bash
# 1. Navegar para o frontend (em outro terminal)
cd frontend

# 2. Instalar dependências
pnpm install

# 3. Configurar variáveis de ambiente
cp .env.example .env.local
```

**Editar `frontend/.env.local`:**

```env
# Backend API Configuration
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# Frontend URL
NEXT_PUBLIC_FRONTEND_URL=http://localhost:3000

# Environment
NEXT_PUBLIC_ENVIRONMENT=development
```

---

### 7️⃣ Iniciar Aplicação

Você precisará de **3 terminais abertos** (4 se usar Redis):

#### Terminal 1: PostgreSQL (se usando portable)
```bash
cd C:\PostgreSQL\bin
.\pg_ctl.exe start -D ..\data
```

#### Terminal 2 (OPCIONAL): Redis
> Apenas se `REDIS_ENABLED=true` no `.env`

```bash
cd C:\Redis
.\redis-server.exe
```

#### Terminal 3: Backend
```bash
cd backend
poetry shell
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

**Esperado:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

#### Terminal 4: Frontend
```bash
cd frontend
pnpm dev
```

**Esperado:**
```
  ▲ Next.js 16.2.4
  - Local:        http://localhost:3000
  - Network:      http://192.168.x.x:3000

 ✓ Ready in 2.5s
```

---

## 🎉 Testar Instalação

### 1. Verificar Backend

Abra o navegador em: http://localhost:8000/docs

Você deve ver a documentação Swagger da API.

**Testar Health Check:**
```bash
curl http://localhost:8000/health
```

**Esperado:**
```json
{
  "status": "healthy",
  "database": "connected",
  "redis": "connected",
  "timestamp": "2026-04-29T..."
}
```

### 2. Verificar Frontend

Abra o navegador em: http://localhost:3000

Você deve ver a página de login com design moderno (glassmorphism).

### 3. Fazer Login

**Credenciais padrão:**
```
Email: admin@autorpa.local
Senha: admin123
```

Após login, você deve ser redirecionado para o dashboard.

---

## 🐛 Solução de Problemas

### Problema: Poetry não encontrado após instalação

**Solução:**
1. Verifique se adicionou ao PATH: `%APPDATA%\Python\Scripts`
2. Feche TODOS os terminais e abra um novo
3. Tente novamente: `poetry --version`

### Problema: PostgreSQL não conecta

**Erro:** `could not connect to server`

**Solução:**
1. Verifique se PostgreSQL está rodando:
   ```bash
   # Windows Services
   services.msc
   # Procure por "postgresql" e veja se está "Running"
   ```
2. Verifique a senha no `.env`
3. Teste conexão manual:
   ```bash
   psql -U autorpa -d autorpa_db -h localhost
   ```

### Problema: Redis não conecta (OPCIONAL)

> O Redis é opcional. Se não estiver usando, defina `REDIS_ENABLED=false` no `.env` e ignore este erro.

**Erro:** `Error connecting to Redis`

**Solução:**
1. Se não precisa de Redis, defina `REDIS_ENABLED=false` no arquivo `backend/.env`
2. Se precisa de Redis, verifique se está rodando:
   ```bash
   redis-cli ping
   # Deve retornar: PONG
   ```
2. Se não estiver rodando, inicie:
   ```bash
   # Se instalou como serviço
   net start Redis
   
   # Se usando portable
   cd C:\Redis
   .\redis-server.exe
   ```

### Problema: Alembic migration falha

**Erro:** `Target database is not up to date`

**Solução:**
```bash
# Verificar status
alembic current

# Executar migrations
alembic upgrade head

# Se der erro, resetar (CUIDADO: apaga dados)
alembic downgrade base
alembic upgrade head
```

### Problema: Frontend não compila

**Erro:** `Module not found` ou `Cannot find module`

**Solução:**
```bash
# Limpar cache e reinstalar
cd frontend
rm -rf node_modules
rm -rf .next
pnpm install
pnpm dev
```

### Problema: Porta já em uso

**Erro:** `Port 8000 is already in use`

**Solução:**
```bash
# Encontrar processo usando a porta
netstat -ano | findstr :8000

# Matar processo (substitua PID pelo número encontrado)
taskkill /PID <PID> /F

# Ou alterar porta no .env
BACKEND_PORT=8001
```

---

## 📝 Scripts Úteis

### Criar arquivo `start.bat` na raiz do projeto:

```batch
@echo off
echo ========================================
echo AutoRPA Studio - Iniciando Servicos
echo ========================================

echo.
echo [1/4] Iniciando PostgreSQL...
start "PostgreSQL" cmd /k "cd C:\PostgreSQL\bin && pg_ctl.exe start -D ..\data"
timeout /t 3

echo [2/4] Iniciando Redis (opcional)...
REM Redis é opcional - remova/comente as linhas abaixo se REDIS_ENABLED=false
start "Redis" cmd /k "cd C:\Redis && redis-server.exe"
timeout /t 3

echo [3/4] Iniciando Backend...
start "Backend" cmd /k "cd backend && poetry run uvicorn src.main:app --reload"
timeout /t 5

echo [4/4] Iniciando Frontend...
start "Frontend" cmd /k "cd frontend && pnpm dev"

echo.
echo ========================================
echo Todos os servicos foram iniciados!
echo ========================================
echo.
echo Frontend: http://localhost:3000
echo Backend:  http://localhost:8000/docs
echo.
echo Pressione qualquer tecla para sair...
pause > nul
```

**Uso:** Clique duas vezes em `start.bat` para iniciar tudo!

### Criar arquivo `stop.bat`:

```batch
@echo off
echo Parando todos os servicos...

taskkill /FI "WINDOWTITLE eq PostgreSQL*" /F
taskkill /FI "WINDOWTITLE eq Redis*" /F
taskkill /FI "WINDOWTITLE eq Backend*" /F
taskkill /FI "WINDOWTITLE eq Frontend*" /F

echo Todos os servicos foram parados!
pause
```

---

## 🎯 Checklist de Instalação

- [ ] pnpm instalado e funcionando
- [ ] Poetry instalado e no PATH
- [ ] PostgreSQL instalado e rodando
- [ ] Redis instalado e rodando (opcional)
- [ ] REDIS_ENABLED configurado no .env (false se não tiver Redis)
- [ ] Backend dependencies instaladas (`poetry install`)
- [ ] Frontend dependencies instaladas (`pnpm install`)
- [ ] Playwright browsers instalados
- [ ] `.env` configurado no backend
- [ ] `.env.local` configurado no frontend
- [ ] Migrations executadas (`alembic upgrade head`)
- [ ] Seed data executado (`python scripts/seed_data.py`)
- [ ] Backend rodando em http://localhost:8000
- [ ] Frontend rodando em http://localhost:3000
- [ ] Login funcionando com credenciais padrão

---

## 🚀 Próximos Passos

Após tudo funcionando:

1. ✅ **Explorar a aplicação**
   - Fazer login
   - Navegar pelo dashboard
   - Testar modo escuro/claro

2. ✅ **Testar API**
   - Acessar http://localhost:8000/docs
   - Testar endpoints
   - Ver documentação

3. ✅ **Começar desenvolvimento**
   - Ler [ARCHITECTURE.md](./ARCHITECTURE.md)
   - Ver [PROJECT_STATUS.md](./PROJECT_STATUS.md)
   - Implementar features pendentes

---

## 💡 Dicas

### Manter Serviços Rodando

Para não precisar abrir 4 terminais toda vez:

1. **PostgreSQL e Redis como Serviços:**
   - Instale as versões completas que rodam como serviço do Windows
   - Eles iniciarão automaticamente com o sistema

2. **Use o script `start.bat`:**
   - Crie o arquivo acima
   - Clique duas vezes para iniciar tudo

3. **Use VS Code:**
   - Abra o projeto no VS Code
   - Use o terminal integrado
   - Crie tasks para iniciar backend e frontend

### Desenvolvimento Eficiente

```bash
# Terminal 1: Backend com auto-reload
cd backend
poetry shell
uvicorn src.main:app --reload

# Terminal 2: Frontend com auto-reload
cd frontend
pnpm dev

# Qualquer mudança no código recarrega automaticamente!
```

---

## 📚 Recursos

- [README.md](./README.md) - Documentação completa
- [PROJECT_STATUS.md](./PROJECT_STATUS.md) - Status do projeto
- [ARCHITECTURE.md](./ARCHITECTURE.md) - Arquitetura detalhada
- [backend/README.md](./backend/README.md) - Backend docs
- [frontend/README.md](./frontend/README.md) - Frontend docs

---

## ✅ Conclusão

Você agora tem o AutoRPA Studio rodando **sem Docker**! 🎉

### Credenciais Padrão
```
Email: admin@autorpa.local
Senha: admin123
```

### URLs
- **Frontend:** http://localhost:3000
- **Backend:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

---

**Boa sorte com o desenvolvimento!** 🚀

Se tiver problemas, consulte a seção "Solução de Problemas" ou o [PROJECT_STATUS.md](./PROJECT_STATUS.md).
