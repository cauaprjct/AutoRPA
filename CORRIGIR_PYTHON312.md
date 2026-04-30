# 🔧 Corrigir Instalação do Python 3.12

**Problema Detectado:** Python 3.12.7 está instalado mas com bibliotecas faltando

---

## 🔍 Problema

Seu Python 3.12 está em `C:\Python312\` mas está com erro:
```
Could not find platform independent libraries <prefix>
No module named pip
```

Isso significa que a instalação está incompleta ou corrompida.

---

## ✅ Solução: Reinstalar Python 3.12

### Passo 1: Desinstalar Python 3.12 Atual

1. Pressione `Win + R`
2. Digite `appwiz.cpl` e pressione Enter
3. Procure por "Python 3.12.7" na lista
4. Clique com botão direito → "Desinstalar"
5. Siga o assistente de desinstalação

**OU**

1. Abra "Configurações" do Windows
2. Vá em "Aplicativos" → "Aplicativos e recursos"
3. Procure "Python 3.12.7"
4. Clique em "Desinstalar"

### Passo 2: Baixar Python 3.12 Novamente

🔗 **Download:** https://www.python.org/downloads/

1. Clique em "Download Python 3.12.x" (versão mais recente)
2. Ou vá em "Downloads" → "Windows" → Escolha Python 3.12.x
3. Baixe o **"Windows installer (64-bit)"**

### Passo 3: Instalar Corretamente

**IMPORTANTE:** Siga estes passos exatamente:

1. **Execute o instalador** como Administrador (botão direito → "Executar como administrador")

2. **Na primeira tela:**
   - ✅ **MARQUE** "Add python.exe to PATH"
   - ✅ **MARQUE** "Install launcher for all users"
   - Clique em **"Customize installation"** (NÃO clique em "Install Now")

3. **Optional Features:**
   - ✅ Documentation
   - ✅ pip
   - ✅ tcl/tk and IDLE
   - ✅ Python test suite
   - ✅ py launcher
   - ✅ for all users
   - Clique em **"Next"**

4. **Advanced Options:**
   - ✅ Install for all users
   - ✅ Associate files with Python
   - ✅ Create shortcuts for installed applications
   - ✅ Add Python to environment variables
   - ✅ Precompile standard library
   - ✅ Download debugging symbols
   - ✅ Download debug binaries
   - **Customize install location:** `C:\Python312` (ou deixe o padrão)
   - Clique em **"Install"**

5. **Aguarde a instalação** (pode demorar alguns minutos)

6. **Clique em "Close"** quando terminar

### Passo 4: Verificar Instalação

Abra um **NOVO** PowerShell (feche o antigo) e execute:

```powershell
# Verificar versão
python --version
# Deve mostrar: Python 3.12.x

# Verificar pip
python -m pip --version
# Deve mostrar: pip 24.x.x

# Verificar py launcher
py -3.12 --version
# Deve mostrar: Python 3.12.x
```

**Se todos os comandos funcionarem, a instalação está correta!**

---

## 🔄 Depois de Reinstalar

### 1. Configurar Poetry

```powershell
cd backend

# Remover ambiente virtual antigo
poetry env remove --all

# Criar novo ambiente com Python 3.12
poetry env use python

# Verificar qual Python está sendo usado
poetry env info

# Deve mostrar Python 3.12.x
```

### 2. Instalar Dependências

```powershell
# Instalar todas as dependências
poetry install

# Isso deve funcionar agora, incluindo asyncpg!
```

### 3. Instalar Playwright

```powershell
# Ativar ambiente virtual
poetry shell

# Instalar navegadores
playwright install chromium
```

### 4. Verificar

```powershell
# Verificar se asyncpg foi instalado
poetry show asyncpg

# Deve mostrar: asyncpg 0.30.0
```

---

## 🎯 Alternativa: Usar Python 3.14 com psycopg3

Se você não quiser reinstalar Python 3.12, pode usar seu Python 3.14 com um driver diferente:

### Modificar pyproject.toml

Edite `backend/pyproject.toml` e substitua:

```toml
# ANTES
asyncpg = "^0.30.0"

# DEPOIS
psycopg = {extras = ["binary"], version = "^3.1.0"}
```

### Instalar

```powershell
cd backend
poetry install
```

**Porém, isso requer mudanças no código do projeto**, então **não é recomendado**.

---

## ✅ Recomendação

**Reinstale Python 3.12 corretamente** seguindo os passos acima. É a solução mais simples e confiável!

---

## 🐛 Problemas Comuns

### Problema: "python não é reconhecido"

**Solução:** 
1. Feche TODOS os terminais
2. Abra um NOVO PowerShell
3. Tente novamente

Se ainda não funcionar:
1. Verifique se marcou "Add to PATH" durante instalação
2. Ou adicione manualmente:
   - Pressione `Win + R`
   - Digite `sysdm.cpl`
   - Vá em "Avançado" → "Variáveis de Ambiente"
   - Em "Path" do sistema, adicione: `C:\Python312` e `C:\Python312\Scripts`

### Problema: "pip não encontrado"

**Solução:**
```powershell
# Reinstalar pip
python -m ensurepip --upgrade
```

### Problema: Poetry não encontra Python 3.12

**Solução:**
```powershell
# Usar caminho completo
poetry env use C:\Python312\python.exe

# Ou usar py launcher
poetry env use py -3.12
```

---

## 📊 Checklist

- [ ] Desinstalar Python 3.12 antigo
- [ ] Baixar instalador novo
- [ ] Instalar marcando "Add to PATH"
- [ ] Verificar `python --version`
- [ ] Verificar `python -m pip --version`
- [ ] Configurar Poetry: `poetry env use python`
- [ ] Instalar dependências: `poetry install`
- [ ] Verificar asyncpg: `poetry show asyncpg`

---

## 🎉 Sucesso!

Quando tudo funcionar, você verá:

```powershell
PS C:\Users\ngb\Desktop\AutoRPA\backend> poetry install
Installing dependencies from lock file

Package operations: 91 installs, 0 updates, 0 removals

  - Installing asyncpg (0.30.0)
  ...
  - Installing uvicorn (0.32.1)

Installing the current project: autorpa-studio-backend (0.1.0)
```

**Sem erros!** ✅

---

**Boa sorte!** Se precisar de ajuda, me avise.
