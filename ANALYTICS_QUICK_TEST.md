# 🧪 Analytics Dashboard - Quick Test Guide

## 🚀 Como Testar

### **1. Backend**

#### Iniciar o servidor:
```bash
cd backend
poetry run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

#### Verificar se o router foi registrado:
```bash
# Acessar a documentação interativa
http://localhost:8000/docs
```

Você deve ver uma nova seção **"Analytics"** com 6 endpoints:
- `GET /analytics/executions-by-day`
- `GET /analytics/success-rate`
- `GET /analytics/average-duration`
- `GET /analytics/top-workflows`
- `GET /analytics/failures-by-node-type`
- `GET /analytics/quick-stats`

#### Testar endpoint via curl:
```bash
# 1. Fazer login para obter token
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"admin123"}'

# 2. Copiar o access_token da resposta

# 3. Testar quick-stats
curl -X GET "http://localhost:8000/analytics/quick-stats?period=7d" \
  -H "Authorization: Bearer <SEU_TOKEN_AQUI>"

# 4. Testar executions-by-day
curl -X GET "http://localhost:8000/analytics/executions-by-day?start_date=2026-04-25&end_date=2026-05-02" \
  -H "Authorization: Bearer <SEU_TOKEN_AQUI>"
```

**Resposta esperada (quick-stats):**
```json
{
  "period": "7d",
  "start_date": "2026-04-25",
  "end_date": "2026-05-02",
  "success_rate": {
    "total_executions": 10,
    "completed": 8,
    "failed": 2,
    "success_rate": 80.0
  },
  "top_workflows": [
    {
      "workflow_id": "...",
      "workflow_name": "Login Automation",
      "execution_count": 5,
      "success_rate": 100.0
    }
  ]
}
```

---

### **2. Frontend**

#### Iniciar o dev server:
```bash
cd frontend
npm run dev
```

#### Acessar a página:
```
http://localhost:3000/analytics
```

#### Checklist visual:

**Header:**
- [ ] Título "Analytics" visível
- [ ] Subtítulo com descrição
- [ ] Seletor de período (7d, 30d, 90d)
- [ ] Botão "Export"

**Stat Cards (4 cards):**
- [ ] Total Executions
- [ ] Success Rate (com %)
- [ ] Failed (com contador)
- [ ] Avg Duration (formatado)

**Gráficos (4 charts):**
- [ ] **Line Chart** - "Executions by Day"
  - Linhas: completed (verde), failed (vermelho), total (roxo)
  - Eixo X: datas
  - Eixo Y: contadores
  
- [ ] **Pie Chart** - "Status Distribution"
  - Fatias: Completed, Failed, Cancelled
  - Cores: verde, vermelho, cinza
  - Labels com percentuais
  
- [ ] **Bar Chart (Horizontal)** - "Top Workflows"
  - Top 5 workflows
  - Barras roxas
  - Nomes dos workflows no eixo Y
  
- [ ] **Bar Chart (Vertical)** - "Failures by Node Type"
  - Tipos de nós no eixo X
  - Barras vermelhas
  - Contadores de falhas

**Tabela:**
- [ ] "Average Duration by Workflow"
- [ ] Colunas: Workflow, Avg, Min, Max, Executions
- [ ] Valores formatados (s, m, h)
- [ ] Hover effect nas linhas

**Interatividade:**
- [ ] Trocar período (7d → 30d → 90d)
- [ ] Loading spinner ao carregar
- [ ] Tooltips nos gráficos ao hover
- [ ] Mensagem de erro se API falhar

---

### **3. Navegação**

#### Verificar menu lateral:
- [ ] Link "Analytics" visível no sidebar
- [ ] Ícone de gráfico (BarChart3)
- [ ] Shortcut "G A" visível ao hover
- [ ] Link ativo quando na página /analytics
- [ ] Barra de acento roxa quando ativo

---

### **4. Testes de Integração**

#### Cenário 1: Sem dados
1. Criar um tenant novo sem execuções
2. Acessar /analytics
3. **Esperado:** Gráficos vazios ou mensagem "No data"

#### Cenário 2: Com dados
1. Criar alguns workflows
2. Executar workflows (alguns com sucesso, alguns com falha)
3. Acessar /analytics
4. **Esperado:** Gráficos populados com dados reais

#### Cenário 3: Filtro por período
1. Acessar /analytics
2. Trocar de "7 days" para "30 days"
3. **Esperado:** Gráficos atualizados com novo período

#### Cenário 4: Multi-tenancy
1. Login como tenant A
2. Ver analytics do tenant A
3. Logout e login como tenant B
4. **Esperado:** Ver apenas analytics do tenant B

---

### **5. Testes de Performance**

#### Verificar queries SQL:
```bash
# Ativar log de queries no PostgreSQL
# Verificar tempo de execução das queries de analytics
```

**Queries esperadas:**
- Executions by day: `GROUP BY date(created_at)`
- Success rate: `COUNT(*) ... SUM(CASE ...)`
- Average duration: `AVG(EXTRACT(EPOCH ...))`
- Top workflows: `COUNT(*) ... ORDER BY ... LIMIT`

**Tempo esperado:** < 500ms por query

---

### **6. Testes de Segurança**

#### Autenticação:
```bash
# Tentar acessar sem token
curl -X GET "http://localhost:8000/analytics/quick-stats?period=7d"
# Esperado: 401 Unauthorized
```

#### Tenant Isolation:
```bash
# Verificar que tenant A não vê dados do tenant B
# (requer setup manual com 2 tenants)
```

---

### **7. Testes de UI/UX**

#### Responsividade:
- [ ] Desktop (1920x1080): 4 colunas de stat cards
- [ ] Tablet (768x1024): 2 colunas de stat cards
- [ ] Mobile (375x667): 1 coluna de stat cards
- [ ] Gráficos responsivos em todos os tamanhos

#### Acessibilidade:
- [ ] Navegação por teclado funciona
- [ ] Cores com contraste adequado
- [ ] Tooltips legíveis
- [ ] Loading states claros

#### Performance:
- [ ] Página carrega em < 2s
- [ ] Gráficos renderizam suavemente
- [ ] Sem lag ao trocar período
- [ ] Animações fluidas

---

## ✅ Checklist Final

### Backend
- [ ] Servidor iniciado sem erros
- [ ] 6 endpoints visíveis no /docs
- [ ] Queries SQL executando corretamente
- [ ] Autenticação funcionando
- [ ] Tenant isolation funcionando

### Frontend
- [ ] Página /analytics acessível
- [ ] 4 stat cards renderizando
- [ ] 4 gráficos renderizando
- [ ] Tabela renderizando
- [ ] Seletor de período funcionando
- [ ] Link no menu funcionando

### Integração
- [ ] API retornando dados corretos
- [ ] Frontend consumindo API corretamente
- [ ] Loading states funcionando
- [ ] Error handling funcionando
- [ ] Multi-tenancy funcionando

---

## 🐛 Troubleshooting

### Erro: "Module 'recharts' not found"
```bash
cd frontend
npm install recharts
```

### Erro: "Cannot import analytics_router"
```bash
# Verificar se todos os __init__.py foram criados
cd backend/src/features/analytics
find . -name "__init__.py"
```

### Erro: "Table 'execution_runs' doesn't exist"
```bash
# Rodar migrations
cd backend
poetry run alembic upgrade head
```

### Gráficos não aparecem
- Verificar console do navegador (F12)
- Verificar se API está retornando dados
- Verificar se Recharts foi instalado corretamente

### Dados não aparecem
- Verificar se há execuções no banco
- Verificar período selecionado
- Verificar tenant_id do usuário logado

---

## 📊 Dados de Teste

### Criar dados de teste via Python:
```python
# backend/scripts/seed_analytics_data.py
import asyncio
from datetime import datetime, timedelta
from uuid import uuid4
from src.infrastructure.database.connection import get_db_session
from src.infrastructure.database.models import ExecutionRun, ExecutionStep

async def seed_analytics():
    async for session in get_db_session():
        # Criar 20 execuções nos últimos 7 dias
        for i in range(20):
            days_ago = i % 7
            created_at = datetime.now() - timedelta(days=days_ago)
            
            status = "completed" if i % 3 != 0 else "failed"
            
            execution = ExecutionRun(
                id=uuid4(),
                workflow_id=uuid4(),  # Usar workflow existente
                tenant_id=uuid4(),    # Usar tenant existente
                status=status,
                created_at=created_at,
                started_at=created_at,
                completed_at=created_at + timedelta(seconds=30),
            )
            session.add(execution)
        
        await session.commit()

if __name__ == "__main__":
    asyncio.run(seed_analytics())
```

---

**Última atualização:** 2 de Maio de 2026
