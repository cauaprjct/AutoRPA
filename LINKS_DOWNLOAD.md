# 🔗 Links de Download - AutoRPA Studio

**Guia rápido com todos os links necessários para completar a instalação**

---

## 🔴 PRIORITÁRIO

### Python 3.12 (NECESSÁRIO)

**Por que:** Seu Python 3.14 é muito novo e asyncpg não suporta ainda.

**Download:**
- 🔗 **Python 3.12.x (Windows 64-bit):** https://www.python.org/downloads/
  - Procure por "Python 3.12.x" (versão mais recente da série 3.12)
  - Baixe o instalador "Windows installer (64-bit)"

**Instalação:**
1. Execute o instalador
2. ✅ Marque "Add Python 3.12 to PATH"
3. Clique em "Install Now"
4. Aguarde a instalação

**Após instalar:**
```bash
cd backend
poetry env use python3.12
poetry install
```

---

## 🟡 IMPORTANTE

### PostgreSQL (Banco de Dados)

#### Opção A: PostgreSQL Portable (Recomendado - Não precisa instalar)

**Vantagens:** Não precisa instalação, apenas extrair e usar

**Download:**
- 🔗 **PostgreSQL Portable 16.x:** https://github.com/garethflowers/postgresql-portable/releases
  - Baixe o arquivo `.zip` mais recente
  - Exemplo: `postgresql-16.x-windows-x64.zip`

**Uso:**
1. Extrair para `C:\PostgreSQL`
2. Executar `C:\PostgreSQL\bin\pg_ctl.exe start -D C:\PostgreSQL\data`

---

#### Opção B: PostgreSQL Completo

**Vantagens:** Instala como serviço do Windows, inicia automaticamente

**Download:**
- 🔗 **PostgreSQL 16 para Windows:** https://www.postgresql.org/download/windows/
  - Clique em "Download the installer"
  - Escolha PostgreSQL 16.x para Windows x86-64

**Instalação:**
1. Execute o instalador
2. Senha do superusuário: `postgres` (anote!)
3. Porta: `5432` (padrão)
4. Locale: `Portuguese, Brazil`
5. Aguarde a instalação

**Criar database:**
```sql
-- Abrir SQL Shell (psql)
CREATE DATABASE autorpa_db;
CREATE USER autorpa WITH PASSWORD 'autorpa_password';
GRANT ALL PRIVILEGES ON DATABASE autorpa_db TO autorpa;
```

---

### Redis (Cache e Fila)

#### Opção A: Memurai (Recomendado para Windows)

**Vantagens:** Versão otimizada para Windows, instala como serviço

**Download:**
- 🔗 **Memurai Developer Edition (Grátis):** https://www.memurai.com/get-memurai
  - Clique em "Download Memurai Developer"
  - Versão gratuita completa

**Instalação:**
1. Execute o instalador
2. Aceite os termos
3. O serviço inicia automaticamente

---

#### Opção B: Redis Portable

**Vantagens:** Não precisa instalação, apenas extrair e usar

**Download:**
- 🔗 **Redis para Windows (Portable):** https://github.com/tporadowski/redis/releases
  - Baixe `Redis-x64-5.0.14.1.zip` (ou versão mais recente)

**Uso:**
1. Extrair para `C:\Redis`
2. Executar `C:\Redis\redis-server.exe`

---

## 📚 Documentação e Guias

### Guias do Projeto

- 📄 **[RESUMO_INSTALACAO.md](./RESUMO_INSTALACAO.md)** - Resumo do que foi instalado
- 📄 **[INSTALACAO_STATUS.md](./INSTALACAO_STATUS.md)** - Status detalhado e soluções
- 📄 **[SETUP_SEM_DOCKER.md](./SETUP_SEM_DOCKER.md)** - Guia completo passo a passo
- 📄 **[PROJECT_STATUS.md](./PROJECT_STATUS.md)** - Status do projeto
- 📄 **[README.md](./README.md)** - Documentação principal

### Documentação Oficial

- 🔗 **Python:** https://docs.python.org/3.12/
- 🔗 **Poetry:** https://python-poetry.org/docs/
- 🔗 **pnpm:** https://pnpm.io/
- 🔗 **PostgreSQL:** https://www.postgresql.org/docs/
- 🔗 **Redis:** https://redis.io/docs/
- 🔗 **FastAPI:** https://fastapi.tiangolo.com/
- 🔗 **Next.js:** https://nextjs.org/docs

---

## 🛠 Ferramentas Opcionais (Recomendadas)

### Gerenciadores de Banco de Dados

#### pgAdmin (PostgreSQL)
- 🔗 **Download:** https://www.pgadmin.org/download/
- Interface gráfica para gerenciar PostgreSQL
- Já vem incluído na instalação completa do PostgreSQL

#### DBeaver (Universal)
- 🔗 **Download:** https://dbeaver.io/download/
- Suporta PostgreSQL, MySQL, SQLite, etc.
- Versão Community gratuita

### Redis GUI

#### RedisInsight
- 🔗 **Download:** https://redis.io/insight/
- Interface gráfica oficial do Redis
- Gratuito

#### Another Redis Desktop Manager
- 🔗 **Download:** https://github.com/qishibo/AnotherRedisDesktopManager/releases
- Alternativa leve e gratuita

### Editores de Código

#### VS Code (Recomendado)
- 🔗 **Download:** https://code.visualstudio.com/
- Editor mais popular para desenvolvimento web
- Extensões recomendadas:
  - Python
  - Pylance
  - ESLint
  - Prettier
  - Tailwind CSS IntelliSense

#### PyCharm Community
- 🔗 **Download:** https://www.jetbrains.com/pycharm/download/
- IDE especializada em Python
- Versão Community gratuita

---

## 📋 Checklist de Downloads

### Obrigatórios
- [ ] Python 3.12.x
- [ ] PostgreSQL (Portable ou Completo)
- [ ] Redis (Memurai ou Portable)

### Opcionais (Recomendados)
- [ ] pgAdmin ou DBeaver (gerenciar banco)
- [ ] RedisInsight (gerenciar Redis)
- [ ] VS Code (editor de código)

---

## 🚀 Ordem de Instalação Recomendada

1. **Python 3.12** (10 min)
   - Download e instalação
   - Configurar Poetry: `poetry env use python3.12`
   - Instalar dependências: `poetry install`

2. **PostgreSQL** (5 min)
   - Download e instalação/extração
   - Criar database
   - Testar conexão

3. **Redis** (5 min)
   - Download e instalação/extração
   - Iniciar serviço
   - Testar com `redis-cli ping`

4. **Configuração** (5 min)
   - Criar arquivos `.env`
   - Executar migrations
   - Popular banco de dados

5. **Teste** (5 min)
   - Iniciar backend
   - Iniciar frontend
   - Fazer login

**Tempo total estimado:** 30 minutos

---

## 💡 Dicas

### Escolha das Versões

**PostgreSQL:**
- ✅ **Portable** se você quer algo rápido e sem instalação
- ✅ **Completo** se você quer que inicie automaticamente com o Windows

**Redis:**
- ✅ **Memurai** se você quer algo profissional e otimizado
- ✅ **Portable** se você quer algo simples e rápido

### Verificar Downloads

Sempre baixe das fontes oficiais listadas acima. Evite sites de terceiros.

### Antivírus

Alguns antivírus podem bloquear o download ou execução. Se isso acontecer:
1. Adicione exceção para a pasta do projeto
2. Ou desabilite temporariamente durante a instalação

---

## 🆘 Precisa de Ajuda?

### Problemas Comuns

**Q: Qual versão do Python 3.12 baixar?**  
A: A mais recente da série 3.12 (ex: 3.12.7, 3.12.8, etc.)

**Q: PostgreSQL Portable ou Completo?**  
A: Portable é mais rápido para começar. Completo é melhor para uso contínuo.

**Q: Memurai ou Redis Portable?**  
A: Memurai é mais profissional. Redis Portable é mais simples.

**Q: Preciso de pgAdmin?**  
A: Não é obrigatório, mas facilita muito gerenciar o banco de dados.

### Suporte

- 📖 Consulte [SETUP_SEM_DOCKER.md](./SETUP_SEM_DOCKER.md) para guia completo
- 📖 Veja [INSTALACAO_STATUS.md](./INSTALACAO_STATUS.md) para solução de problemas
- 📖 Leia [PROJECT_STATUS.md](./PROJECT_STATUS.md) para entender o projeto

---

## ✅ Próximo Passo

Depois de baixar e instalar tudo:

👉 **Siga o guia:** [SETUP_SEM_DOCKER.md](./SETUP_SEM_DOCKER.md)

---

**Boa sorte com a instalação!** 🚀
