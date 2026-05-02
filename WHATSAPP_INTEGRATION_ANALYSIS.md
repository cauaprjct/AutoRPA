# 💬 WhatsApp Integration - Análise de Status

**Data:** 2 de Maio de 2026  
**Status:** ❌ **NÃO IMPLEMENTADO**

---

## 🔍 Resumo da Análise

A **Opção 2 - WhatsApp Integration** está **0% implementada**. Apenas a estrutura de diretórios e configurações básicas foram preparadas, mas nenhuma funcionalidade foi desenvolvida.

---

## ✅ O que existe (Preparação)

### **1. Configurações no Settings**
**Arquivo:** `backend/src/infrastructure/config/settings.py`

```python
# WhatsApp Configuration (Optional)
whatsapp_api_url: Optional[str] = Field(
    default=None,
    description="WhatsApp Business API URL"
)
whatsapp_api_token: Optional[str] = Field(
    default=None,
    description="WhatsApp Business API token"
)
```

✅ Variáveis de ambiente definidas  
✅ Documentação em `.env.example`  
✅ Validação em `test_settings.py`

### **2. Estrutura de Diretórios**
```
backend/src/infrastructure/
├── external/          # Preparado para integrações externas
│   └── __init__.py    # Comentário: "WhatsApp, LLM APIs"
└── messaging/         # Preparado para messaging
    └── __init__.py    # Comentário: "WebSocket Adapter"
```

✅ Diretórios criados  
❌ Nenhum arquivo de implementação

### **3. Documentação Planejada**
- ✅ Mencionado em `PLANO_DE_ACAO.md`
- ✅ Mencionado em `README.md`
- ✅ Mencionado em `ARCHITECTURE.md`
- ✅ Variáveis em `ENV_VARIABLES.md`

---

## ❌ O que NÃO existe (Implementação)

### **Backend - API**
- ❌ Nenhum endpoint de WhatsApp
- ❌ Nenhum webhook handler
- ❌ Nenhum client Twilio
- ❌ Nenhum serviço de mensagens
- ❌ Nenhum router registrado

### **Backend - Lógica de Negócio**
- ❌ Processamento de comandos (`/run`, `/status`, `/list`)
- ❌ Trigger de workflows via mensagem
- ❌ Envio de notificações
- ❌ Autenticação de usuários via WhatsApp
- ❌ Rate limiting específico

### **Backend - Infraestrutura**
- ❌ Cliente Twilio não implementado
- ❌ Webhook signature verification
- ❌ Message queue para processamento assíncrono
- ❌ Templates de mensagens
- ❌ Logging de mensagens

### **Frontend**
- ❌ Nenhuma página de configuração
- ❌ Nenhum componente de integração
- ❌ Nenhuma UI para gerenciar WhatsApp

### **Testes**
- ❌ Nenhum teste unitário
- ❌ Nenhum teste de integração
- ❌ Nenhum mock do Twilio

---

## 📋 O que precisa ser implementado

### **Fase 1: Setup Básico (2-3 horas)**

#### 1.1 Instalar Dependências
```bash
poetry add twilio
```

#### 1.2 Cliente Twilio
**Arquivo:** `backend/src/infrastructure/external/twilio_client.py`

```python
from twilio.rest import Client
from src.infrastructure.config.settings import settings

class TwilioWhatsAppClient:
    def __init__(self):
        self.client = Client(
            settings.twilio_account_sid,
            settings.twilio_auth_token
        )
        self.from_number = settings.twilio_whatsapp_number
    
    async def send_message(self, to: str, body: str):
        """Send WhatsApp message"""
        pass
    
    async def send_template(self, to: str, template_id: str, params: dict):
        """Send template message"""
        pass
```

#### 1.3 Webhook Handler
**Arquivo:** `backend/src/features/integrations/presentation/routers/whatsapp_router.py`

```python
from fastapi import APIRouter, Request, HTTPException

router = APIRouter(prefix="/webhooks/whatsapp", tags=["WhatsApp"])

@router.post("/incoming")
async def handle_incoming_message(request: Request):
    """Handle incoming WhatsApp messages"""
    # 1. Verify Twilio signature
    # 2. Parse message
    # 3. Process command
    # 4. Send response
    pass
```

---

### **Fase 2: Comandos Básicos (3-4 horas)**

#### 2.1 Command Parser
**Arquivo:** `backend/src/features/integrations/application/services/command_parser.py`

```python
class WhatsAppCommandParser:
    def parse(self, message: str) -> Command:
        """Parse WhatsApp message into command"""
        if message.startswith("/run"):
            return RunWorkflowCommand(...)
        elif message.startswith("/status"):
            return GetStatusCommand(...)
        elif message.startswith("/list"):
            return ListWorkflowsCommand(...)
        else:
            return HelpCommand()
```

#### 2.2 Command Handlers
```python
# /run <workflow_name>
async def handle_run_command(user_id, workflow_name):
    # 1. Find workflow by name
    # 2. Create execution
    # 3. Queue execution
    # 4. Send confirmation message
    pass

# /status <execution_id>
async def handle_status_command(user_id, execution_id):
    # 1. Get execution status
    # 2. Format status message
    # 3. Send status message
    pass

# /list
async def handle_list_command(user_id):
    # 1. List user's workflows
    # 2. Format list message
    # 3. Send list message
    pass
```

---

### **Fase 3: Autenticação (2-3 horas)**

#### 3.1 User Linking
```python
# Link WhatsApp number to user account
class WhatsAppUserService:
    async def link_phone_number(self, user_id: UUID, phone: str, code: str):
        """Link WhatsApp number to user account"""
        # 1. Verify code
        # 2. Store phone number
        # 3. Send confirmation
        pass
    
    async def get_user_by_phone(self, phone: str) -> Optional[User]:
        """Get user by WhatsApp phone number"""
        pass
```

#### 3.2 Verification Flow
```
1. User requests link in web app
2. System generates 6-digit code
3. User sends code via WhatsApp
4. System verifies and links account
```

---

### **Fase 4: Notificações (2-3 horas)**

#### 4.1 Notification Service
```python
class WhatsAppNotificationService:
    async def notify_execution_completed(self, execution_id: UUID):
        """Notify user when execution completes"""
        pass
    
    async def notify_execution_failed(self, execution_id: UUID, error: str):
        """Notify user when execution fails"""
        pass
    
    async def notify_scheduled_job(self, job_id: UUID):
        """Notify user about scheduled job"""
        pass
```

#### 4.2 Integration com Executions
```python
# Em ExecutionWorker, após completar execução:
if user.whatsapp_notifications_enabled:
    await whatsapp_service.notify_execution_completed(execution.id)
```

---

### **Fase 5: Frontend (2-3 horas)**

#### 5.1 Página de Configuração
**Arquivo:** `frontend/app/(dashboard)/integrations/whatsapp/page.tsx`

```tsx
function WhatsAppIntegrationPage() {
  return (
    <div>
      <h1>WhatsApp Integration</h1>
      
      {/* Link Account Section */}
      <section>
        <h2>Link Your WhatsApp</h2>
        <button onClick={generateCode}>Generate Code</button>
        {code && <p>Send this code to WhatsApp: {code}</p>}
      </section>
      
      {/* Notification Settings */}
      <section>
        <h2>Notification Settings</h2>
        <Checkbox label="Execution completed" />
        <Checkbox label="Execution failed" />
        <Checkbox label="Scheduled jobs" />
      </section>
      
      {/* Available Commands */}
      <section>
        <h2>Available Commands</h2>
        <ul>
          <li>/run &lt;workflow&gt; - Run a workflow</li>
          <li>/status &lt;id&gt; - Check execution status</li>
          <li>/list - List your workflows</li>
          <li>/help - Show help</li>
        </ul>
      </section>
    </div>
  );
}
```

---

## 🏗️ Arquitetura Proposta

```
┌─────────────────────────────────────────────────────────────┐
│                        WhatsApp User                         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      Twilio WhatsApp API                     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼ (Webhook)
┌─────────────────────────────────────────────────────────────┐
│              POST /webhooks/whatsapp/incoming                │
│                                                               │
│  1. Verify Twilio Signature                                  │
│  2. Parse Message                                            │
│  3. Authenticate User (by phone number)                      │
│  4. Parse Command                                            │
│  5. Execute Command Handler                                  │
│  6. Send Response via Twilio                                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     Command Handlers                         │
│                                                               │
│  • RunWorkflowHandler                                        │
│  • GetStatusHandler                                          │
│  • ListWorkflowsHandler                                      │
│  • HelpHandler                                               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Existing Services                          │
│                                                               │
│  • WorkflowService                                           │
│  • ExecutionService                                          │
│  • ExecutionQueue                                            │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Estimativa de Esforço

| Fase | Descrição | Tempo | Complexidade |
|------|-----------|-------|--------------|
| 1 | Setup Básico | 2-3h | Baixa |
| 2 | Comandos Básicos | 3-4h | Média |
| 3 | Autenticação | 2-3h | Média |
| 4 | Notificações | 2-3h | Baixa |
| 5 | Frontend | 2-3h | Baixa |
| 6 | Testes | 2-3h | Média |
| 7 | Documentação | 1-2h | Baixa |

**Total:** 14-21 horas (~2-3 dias)

---

## 🔒 Considerações de Segurança

### **1. Webhook Verification**
```python
from twilio.request_validator import RequestValidator

def verify_twilio_signature(request: Request) -> bool:
    validator = RequestValidator(settings.twilio_auth_token)
    signature = request.headers.get("X-Twilio-Signature")
    url = str(request.url)
    params = await request.form()
    return validator.validate(url, params, signature)
```

### **2. Rate Limiting**
- Limitar comandos por usuário (ex: 10/min)
- Limitar mensagens por número (anti-spam)
- Queue para processamento assíncrono

### **3. Autenticação**
- Verificação de código de 6 dígitos
- Expiração de códigos (5 minutos)
- Limite de tentativas (3 tentativas)

### **4. Autorização**
- Verificar que usuário tem acesso ao workflow
- Verificar tenant_id
- Verificar permissões (RBAC)

---

## 📝 Configurações Necessárias

### **Twilio Account**
1. Criar conta no Twilio
2. Ativar WhatsApp Business API
3. Obter credenciais:
   - Account SID
   - Auth Token
   - WhatsApp Number

### **Variáveis de Ambiente**
```bash
# .env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
WHATSAPP_WEBHOOK_URL=https://your-domain.com/webhooks/whatsapp/incoming
```

### **Webhook Configuration**
No Twilio Console:
1. WhatsApp > Senders > Your Number
2. Webhook URL: `https://your-domain.com/webhooks/whatsapp/incoming`
3. HTTP Method: POST
4. Status Callback: (opcional)

---

## 🧪 Testes Necessários

### **Unit Tests**
```python
# test_command_parser.py
def test_parse_run_command():
    parser = WhatsAppCommandParser()
    cmd = parser.parse("/run Login Automation")
    assert isinstance(cmd, RunWorkflowCommand)
    assert cmd.workflow_name == "Login Automation"

# test_twilio_client.py
@pytest.mark.asyncio
async def test_send_message(mock_twilio):
    client = TwilioWhatsAppClient()
    await client.send_message("+1234567890", "Hello")
    mock_twilio.messages.create.assert_called_once()
```

### **Integration Tests**
```python
# test_whatsapp_webhook.py
@pytest.mark.asyncio
async def test_incoming_message_webhook(client, auth_headers):
    response = await client.post(
        "/webhooks/whatsapp/incoming",
        data={
            "From": "whatsapp:+1234567890",
            "Body": "/list",
        },
        headers={"X-Twilio-Signature": "valid_signature"},
    )
    assert response.status_code == 200
```

---

## 📚 Recursos e Referências

### **Documentação Oficial**
- [Twilio WhatsApp API](https://www.twilio.com/docs/whatsapp)
- [Twilio Python SDK](https://www.twilio.com/docs/libraries/python)
- [WhatsApp Business API](https://developers.facebook.com/docs/whatsapp)

### **Exemplos de Código**
- [Twilio WhatsApp Quickstart](https://www.twilio.com/docs/whatsapp/quickstart/python)
- [Webhook Validation](https://www.twilio.com/docs/usage/webhooks/webhooks-security)

### **Custos**
- Twilio WhatsApp: ~$0.005 por mensagem (varia por país)
- Mensagens de template: grátis (primeiras 1000/mês)
- Mensagens de sessão: cobradas

---

## ✅ Checklist de Implementação

### **Backend**
- [ ] Instalar twilio SDK
- [ ] Criar TwilioWhatsAppClient
- [ ] Criar webhook handler
- [ ] Implementar command parser
- [ ] Implementar command handlers (/run, /status, /list)
- [ ] Implementar autenticação por código
- [ ] Implementar notification service
- [ ] Adicionar rate limiting
- [ ] Adicionar logging
- [ ] Escrever testes

### **Frontend**
- [ ] Criar página de integração
- [ ] Implementar link de conta
- [ ] Implementar configurações de notificação
- [ ] Mostrar comandos disponíveis
- [ ] Adicionar status de conexão

### **DevOps**
- [ ] Configurar webhook URL
- [ ] Configurar variáveis de ambiente
- [ ] Testar em staging
- [ ] Documentar processo de setup

---

## 🎯 Conclusão

**Status Atual:** ❌ **0% IMPLEMENTADO**

**O que existe:**
- ✅ Estrutura de diretórios preparada
- ✅ Configurações definidas
- ✅ Documentação planejada

**O que falta:**
- ❌ 100% da implementação
- ❌ Cliente Twilio
- ❌ Webhook handler
- ❌ Command handlers
- ❌ Autenticação
- ❌ Notificações
- ❌ Frontend
- ❌ Testes

**Esforço estimado:** 2-3 dias de desenvolvimento

**Prioridade:** Baixa (feature opcional, não crítica para MVP)

**Recomendação:** Implementar após lançamento inicial, quando houver demanda real dos usuários.

---

**Última atualização:** 2 de Maio de 2026 - 15:00
