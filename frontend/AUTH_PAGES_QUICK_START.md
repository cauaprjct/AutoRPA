# Authentication Pages - Quick Start Guide

## 🚀 Getting Started

### Prerequisites
- Backend API running at `http://localhost:8000`
- Frontend development server running at `http://localhost:3000`

### Start the Frontend
```bash
cd frontend
npm run dev
```

---

## 📍 Available Routes

### Login Page
**URL:** http://localhost:3000/login

**Features:**
- Email and password authentication
- Form validation with real-time error messages
- Loading state with spinner
- Success animation with checkmark
- Toast notifications for errors
- Redirect to /dashboard on success

**Test Credentials:**
Use the credentials from your seeded database or register a new account.

---

### Register Page
**URL:** http://localhost:3000/register

**Features:**
- Full name, organization name, email, password fields
- Strong password validation (uppercase, lowercase, number)
- Password confirmation
- Form validation with real-time error messages
- Loading state with spinner
- Success animation with checkmark
- Toast notifications for errors
- Redirect to /login on success

---

## 🎨 Visual Features

### Glassmorphism Effects
- **Backdrop blur:** Creates frosted glass effect
- **Semi-transparent backgrounds:** Adapts to light/dark mode
- **Subtle borders:** Enhances depth perception
- **Shadow effects:** Adds elevation

### Animations
- **Page load:** Smooth fade-in entrance
- **Form fields:** Staggered slide-in from left
- **Success state:** Checkmark animation with spring effect
- **Background:** Pulsing gradient orbs
- **Buttons:** Hover and active states with scale

### Dark Mode
Toggle dark mode using the system preference or theme switcher (if available).
All components automatically adapt to the selected theme.

---

## 🧪 Testing the Pages

### Test Login Flow
1. Navigate to http://localhost:3000/login
2. Enter email: `admin@example.com`
3. Enter password: `Admin123!`
4. Click "Entrar"
5. Observe loading state
6. See success animation
7. Redirect to /dashboard

### Test Login Validation
1. Try submitting with empty fields → See validation errors
2. Enter invalid email → See "Email inválido" error
3. Enter short password (< 8 chars) → See password length error
4. Enter wrong credentials → See toast notification with error

### Test Register Flow
1. Navigate to http://localhost:3000/register
2. Fill in all fields:
   - Full name: "João Silva"
   - Organization: "Minha Empresa"
   - Email: "joao@example.com"
   - Password: "Senha123!"
   - Confirm password: "Senha123!"
3. Click "Criar conta"
4. Observe loading state
5. See success animation
6. Redirect to /login

### Test Register Validation
1. Try submitting with empty fields → See validation errors
2. Enter weak password → See specific password requirements
3. Enter mismatched passwords → See "As senhas não coincidem" error
4. Enter duplicate email → See toast notification with error

---

## 🎯 Form Validation Rules

### Login
- **Email:** Must be valid email format
- **Password:** Minimum 8 characters

### Register
- **Full Name:** Minimum 3 characters
- **Organization Name:** Minimum 3 characters
- **Email:** Must be valid email format
- **Password:**
  - Minimum 8 characters
  - At least one uppercase letter (A-Z)
  - At least one lowercase letter (a-z)
  - At least one number (0-9)
- **Confirm Password:** Must match password field

---

## 🔧 API Integration

### Login Endpoint
```
POST http://localhost:8000/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer"
}
```

### Register Endpoint
```
POST http://localhost:8000/auth/register
Content-Type: application/json

{
  "full_name": "João Silva",
  "email": "joao@example.com",
  "password": "Senha123!",
  "tenant_name": "Minha Empresa"
}
```

**Response:**
```json
{
  "id": "uuid",
  "email": "joao@example.com",
  "full_name": "João Silva",
  "tenant_id": "uuid",
  "role": "admin",
  "is_active": true
}
```

---

## 🎨 Customization

### Modify Colors
Edit `frontend/tailwind.config.ts`:
```typescript
colors: {
  primary: { ... },
  secondary: { ... },
  accent: { ... },
}
```

### Adjust Animations
Edit `frontend/src/lib/animations/variants.ts`:
```typescript
export const fadeIn: Variants = {
  initial: { opacity: 0, y: 20 },
  animate: { 
    opacity: 1, 
    y: 0,
    transition: { duration: 0.4 }
  },
};
```

### Change Glassmorphism Intensity
In the page components, adjust:
- `backdrop-blur-xl` → `backdrop-blur-sm` (lighter) or `backdrop-blur-2xl` (stronger)
- `bg-white/70` → `bg-white/50` (more transparent) or `bg-white/90` (less transparent)

---

## 🐛 Troubleshooting

### Issue: "Failed to fetch" error
**Solution:** Ensure backend is running at http://localhost:8000

### Issue: CORS error
**Solution:** Check backend CORS configuration allows http://localhost:3000

### Issue: Animations not working
**Solution:** Verify Framer Motion is installed: `npm list framer-motion`

### Issue: Toast notifications not appearing
**Solution:** Check that Toaster component is in root layout

### Issue: Dark mode not working
**Solution:** Verify ThemeProvider is wrapping the app in root layout

### Issue: Form validation not working
**Solution:** Check that @hookform/resolvers is installed: `npm list @hookform/resolvers`

---

## 📱 Responsive Design

### Mobile (375px)
- Single column layout
- Reduced padding
- Touch-friendly button sizes
- Optimized form field spacing

### Tablet (768px)
- Increased padding
- Better use of screen space
- Enhanced visual hierarchy

### Desktop (1920px)
- Centered layout with max-width
- Decorative background elements
- Optimal reading width

---

## ♿ Accessibility

### Keyboard Navigation
- Tab through form fields
- Enter to submit form
- Escape to close modals (if any)

### Screen Readers
- Proper label associations
- ARIA attributes
- Semantic HTML structure

### Focus States
- Visible focus indicators
- Keyboard-friendly navigation
- Skip links (if needed)

---

## 🚀 Next Steps

1. **Test the pages:** Follow the testing guide above
2. **Customize styling:** Adjust colors and animations to match your brand
3. **Implement Task 6.7:** Create API client and auth context
4. **Implement Task 6.8:** Create protected route wrapper
5. **Add forgot password:** Implement password reset flow
6. **Add social login:** Integrate OAuth providers (optional)

---

## 📚 Related Documentation

- [Framer Motion Quick Start](./FRAMER_MOTION_QUICK_START.md)
- [Tailwind Glassmorphism Guide](./TAILWIND_GLASSMORPHISM_GUIDE.md)
- [Task 6.6 Completion Summary](./TASK_6.6_COMPLETION_SUMMARY.md)
- [Backend Auth Endpoints](../backend/AUTH_ENDPOINTS_QUICK_START.md)

---

## 💡 Tips

1. **Use browser DevTools:** Inspect network requests to debug API calls
2. **Check localStorage:** Verify tokens are stored after login
3. **Test dark mode:** Toggle system theme to see automatic adaptation
4. **Monitor console:** Look for any React or animation warnings
5. **Test on real devices:** Mobile experience may differ from browser DevTools

---

## ✅ Checklist

- [ ] Backend API is running
- [ ] Frontend dev server is running
- [ ] Can access login page
- [ ] Can access register page
- [ ] Form validation works
- [ ] Can submit login form
- [ ] Can submit register form
- [ ] Animations play smoothly
- [ ] Toast notifications appear
- [ ] Dark mode works
- [ ] Responsive on mobile
- [ ] Tokens stored in localStorage
- [ ] Redirects work correctly

---

**Happy coding! 🎉**
