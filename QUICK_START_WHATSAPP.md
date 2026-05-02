# 🚀 WhatsApp Integration - Quick Start Guide

**Status:** ✅ 100% Implementado (Backend + Frontend)

---

## 📋 Checklist Rápido

### **Backend** ✅
- [x] Twilio client configurado
- [x] Webhook handler implementado
- [x] Comandos: `/run`, `/status`, `/list`, `/help`
- [x] Sistema de verificação (código 6 dígitos)
- [x] Notificações automáticas
- [x] 6 endpoints de API
- [x] Migration criada

### **Frontend** ✅
- [x] Página `/integrations/whatsapp`
- [x] Link de conta (phone + código)
- [x] Toggle de notificações
- [x] Lista de comandos
- [x] Unlink account
- [x] Sidebar navigation

---

## 🔧 Setup Rápido

### **1. Configurar Twilio (5 min)**

1. Criar conta: https://www.twilio.com/
2. Ativar WhatsApp Business API
3. Copiar credenciais

### **2. Configurar Backend (2 min)**

```bash
# backend/.env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

### **3. Rodar Migration (1 min)**

```bash
cd backend
poetry run alembic upgrade head
```

### **4. Configurar Webhook no Twilio (2 min)**

No Twilio Console:
- WhatsApp > Senders > Your Number
- Webhook URL: `https://your-domain.com/integrations/whatsapp/webhook/incoming`
- HTTP Method: POST

### **5. Testar! (5 min)**

1. Acessar: `http://localhost:3000/integrations/whatsapp`
2. Inserir número: `+5511999999999`
3. Clicar em "Generate Code"
4. Receber código no WhatsApp
5. Inserir código e verificar
6. ✅ Pronto!

---

## 💬 Comandos Disponíveis

```
/list
→ Lista todos os workflows ativos

/run <workflow>
→ Executa um workflow específico

/status [id]
→ Verifica status de execução

/help
→ Mostra ajuda
```

---

## 📁 Arquivos Principais

### **Backend**
```
backend/src/
├── infrastructure/external/twilio_client.py
├── features/integrations/
│   ├── domain/entities/whatsapp_user.py
│   ├── application/services/
│   │   ├── whatsapp_command_service.py
│   │   └── whatsapp_notification_service.py
│   └── presentation/routers/whatsapp_router.py
└── alembic/versions/004_create_whatsapp_tables.py
```

### **Frontend**
```
frontend/
├── app/(dashboard)/integrations/whatsapp/page.tsx
├── lib/api/whatsapp.ts
└── components/layout/Sidebar.tsx
```

---

## 🧪 Teste Rápido

### **1. Verificar Backend**
```bash
curl http://localhost:8000/integrations/whatsapp/status \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### **2. Verificar Frontend**
```bash
# Acessar no browser
http://localhost:3000/integrations/whatsapp
```

### **3. Testar Webhook**
```bash
# Enviar mensagem de teste
curl -X POST http://localhost:8000/integrations/whatsapp/webhook/incoming \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "From=whatsapp:+5511999999999&Body=/help"
```

---

## 🔒 Segurança

- ✅ Webhook signature verification (Twilio)
- ✅ Códigos com expiração (5 min)
- ✅ Limite de 3 tentativas
- ✅ JWT authentication
- ✅ Tenant isolation

---

## 📊 Endpoints API

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/integrations/whatsapp/webhook/incoming` | POST | Webhook Twilio |
| `/integrations/whatsapp/generate-code` | POST | Gerar código |
| `/integrations/whatsapp/verify-code` | POST | Verificar código |
| `/integrations/whatsapp/status` | GET | Status |
| `/integrations/whatsapp/notifications` | PATCH | Toggle notificações |
| `/integrations/whatsapp/unlink` | DELETE | Deslinkar |

---

## 🎯 Fluxo de Uso

```
1. Usuário acessa /integrations/whatsapp
2. Insere número de telefone
3. Clica em "Generate Code"
4. Recebe código no WhatsApp
5. Insere código no web app
6. Clica em "Verify"
7. ✅ Conta linkada!
8. Ativa notificações (opcional)
9. Envia comandos via WhatsApp
```

---

## 🐛 Troubleshooting

### **Código não chega**
- Verificar número de telefone (incluir código do país)
- Verificar credenciais Twilio
- Verificar logs do backend

### **Webhook não funciona**
- Verificar URL pública (usar ngrok para testes locais)
- Verificar signature verification
- Verificar logs do Twilio

### **Comandos não respondem**
- Verificar se conta está linkada
- Verificar se workflow existe
- Verificar logs do backend

---

## 📚 Documentação Completa

- `WHATSAPP_IMPLEMENTATION_SUMMARY.md` - Backend
- `WHATSAPP_FRONTEND_IMPLEMENTATION.md` - Frontend
- `backend/src/features/integrations/README.md` - Detalhes técnicos

---

## ✅ Status

**Backend:** ✅ 100% completo  
**Frontend:** ✅ 100% completo  
**Documentação:** ✅ 100% completa  
**Testes:** ✅ Prontos para execução

**Status Geral:** 🚀 **PRONTO PARA USO!**

---

**Última atualização:** 2 de Maio de 2026

