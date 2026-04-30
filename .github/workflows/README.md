# GitHub Actions Workflows

Este diretório contém os workflows de CI/CD do AutoRPA Studio.

## 📋 Workflows Disponíveis

### 1. Backend CI (`backend-ci.yml`)

Executa validações no código backend Python.

**Triggers:**
- Push para `main` ou `develop` (apenas se arquivos do backend mudarem)
- Pull Requests para `main` ou `develop`

**Jobs:**
- **Lint**: Verifica código com Ruff e Black
- **Type Check**: Valida tipos com MyPy
- **Tests**: Executa testes com pytest + cobertura
- **Security**: Escaneia vulnerabilidades com Safety

**Serviços:**
- PostgreSQL 16 (para testes)
- Redis 7 (para testes)

**Duração estimada:** ~5-8 minutos

---

### 2. Frontend CI (`frontend-ci.yml`)

Executa validações no código frontend Next.js.

**Triggers:**
- Push para `main` ou `develop` (apenas se arquivos do frontend mudarem)
- Pull Requests para `main` ou `develop`

**Jobs:**
- **Lint**: Verifica código com ESLint e Prettier
- **Type Check**: Valida tipos com TypeScript
- **Tests**: Executa testes com Vitest + cobertura
- **Build**: Valida que a aplicação compila

**Duração estimada:** ~4-6 minutos

---

### 3. Docker Build (`docker-build.yml`)

Valida que as imagens Docker buildão corretamente.

**Triggers:**
- Push para `main` ou `develop` (apenas se Dockerfiles mudarem)
- Pull Requests para `main` ou `develop`

**Jobs:**
- **Build Backend**: Testa build das imagens backend (prod + dev)
- **Build Frontend**: Testa build das imagens frontend (prod + dev)
- **Docker Compose Test**: Valida docker-compose.yml e health checks

**Duração estimada:** ~8-12 minutos

---

### 4. Dependabot (`dependabot.yml`)

Atualiza dependências automaticamente.

**Configuração:**
- **Frequência**: Semanal (segundas-feiras às 09:00)
- **Limite**: 5 PRs por ecosistema
- **Ecosistemas monitorados:**
  - Python (pip) - Backend
  - npm - Frontend
  - GitHub Actions
  - Docker

**Agrupamentos:**
- Next.js e React juntos
- Dependências de teste juntas
- Ferramentas de linting juntas

---

## 🚀 Como Usar

### Executar Localmente

Você pode testar os workflows localmente usando [act](https://github.com/nektos/act):

```bash
# Instalar act
# Windows (Chocolatey): choco install act-cli
# macOS: brew install act
# Linux: curl https://raw.githubusercontent.com/nektos/act/master/install.sh | sudo bash

# Executar workflow específico
act -W .github/workflows/backend-ci.yml

# Executar todos os workflows de push
act push

# Executar workflows de PR
act pull_request
```

### Verificar Status

1. Acesse a aba **Actions** no GitHub
2. Veja o status de cada workflow
3. Clique em um workflow para ver detalhes dos jobs

### Badges no README

Adicione badges de status ao README principal:

```markdown
![Backend CI](https://github.com/cauaprjct/AutoRPA/workflows/Backend%20CI/badge.svg)
![Frontend CI](https://github.com/cauaprjct/AutoRPA/workflows/Frontend%20CI/badge.svg)
![Docker Build](https://github.com/cauaprjct/AutoRPA/workflows/Docker%20Build/badge.svg)
```

---

## 🔒 Secrets Necessários

Configure os seguintes secrets no GitHub (Settings → Secrets and variables → Actions):

### Opcional
- `CODECOV_TOKEN`: Token do Codecov para relatórios de cobertura
  - Obtenha em: https://codecov.io/
  - Usado para visualizar cobertura de testes

---

## 📊 Cobertura de Código

### Codecov (Recomendado)

1. Crie conta em https://codecov.io/
2. Conecte seu repositório
3. Copie o token
4. Adicione como secret `CODECOV_TOKEN`
5. Os workflows automaticamente enviarão relatórios

### Visualizar Localmente

```bash
# Backend
cd backend
poetry run pytest --cov=src --cov-report=html
open htmlcov/index.html

# Frontend
cd frontend
pnpm test:coverage
open coverage/index.html
```

---

## 🛡️ Branch Protection Rules

Configure regras de proteção para `main`:

1. Vá em **Settings → Branches → Add rule**
2. Branch name pattern: `main`
3. Marque:
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging
   - ✅ Require linear history
4. Selecione os checks obrigatórios:
   - Backend CI / lint
   - Backend CI / type-check
   - Backend CI / test
   - Frontend CI / lint
   - Frontend CI / type-check
   - Frontend CI / test
   - Frontend CI / build

---

## 🐛 Troubleshooting

### Workflow falha com "Poetry not found"

**Solução:** O cache pode estar corrompido. Force rebuild:
```yaml
- name: Clear cache
  run: rm -rf ~/.cache/pypoetry
```

### Workflow falha com "pnpm not found"

**Solução:** Verifique a versão do pnpm em `pnpm/action-setup`:
```yaml
- uses: pnpm/action-setup@v3
  with:
    version: 8  # Ajuste conforme necessário
```

### Testes falham no CI mas passam localmente

**Possíveis causas:**
1. Variáveis de ambiente diferentes
2. Versões de dependências diferentes
3. Timezone/locale diferentes
4. Banco de dados não inicializado

**Solução:** Adicione logs detalhados:
```yaml
- name: Run tests
  run: pytest -vv --log-cli-level=DEBUG
```

### Docker build muito lento

**Solução:** Os workflows já usam cache. Para melhorar:
1. Use multi-stage builds
2. Ordene comandos do mais estável ao mais volátil
3. Use `.dockerignore` para excluir arquivos desnecessários

---

## 📚 Referências

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Poetry in GitHub Actions](https://github.com/snok/install-poetry)
- [pnpm in GitHub Actions](https://pnpm.io/continuous-integration#github-actions)
- [Docker Build Push Action](https://github.com/docker/build-push-action)
- [Dependabot Configuration](https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/configuration-options-for-the-dependabot.yml-file)

---

## 🎯 Próximos Passos

- [ ] Adicionar workflow de deploy automático
- [ ] Configurar testes E2E com Playwright
- [ ] Adicionar análise de código com SonarQube
- [ ] Configurar notificações no Slack/Discord
- [ ] Adicionar workflow de release automático
