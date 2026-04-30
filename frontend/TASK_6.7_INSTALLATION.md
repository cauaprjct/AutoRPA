# Task 6.7 Installation Guide

## Required Dependencies

The API client and auth context implementation requires the `axios` package. Install it with:

```bash
cd frontend
npm install axios
```

## Verification

After installing axios, verify the installation:

```bash
npm list axios
```

You should see:
```
frontend@0.1.0
└── axios@^1.6.0
```

## Integration Steps

### 1. Install axios

```bash
npm install axios
```

### 2. Wrap your app with AuthProvider

Update `src/app/layout.tsx`:

```tsx
import { AuthProvider } from '@/features/auth';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}
```

### 3. Update environment variables

Ensure your `.env.local` file has:

```env
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

### 4. Test the implementation

Create a simple test page at `src/app/test-auth/page.tsx`:

```tsx
'use client';

import { useAuth } from '@/features/auth';

export default function TestAuthPage() {
  const { user, isAuthenticated, isLoading, login, logout } = useAuth();

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (!isAuthenticated) {
    return (
      <div>
        <h1>Not authenticated</h1>
        <button
          onClick={() => login('test@example.com', 'password', 'tenant-id')}
        >
          Test Login
        </button>
      </div>
    );
  }

  return (
    <div>
      <h1>Authenticated!</h1>
      <p>User: {user?.full_name}</p>
      <p>Email: {user?.email}</p>
      <p>Role: {user?.role}</p>
      <button onClick={logout}>Logout</button>
    </div>
  );
}
```

### 5. Start the development server

```bash
npm run dev
```

Navigate to `http://localhost:3000/test-auth` to test the authentication flow.

## Files Created

- ✅ `src/lib/api/client.ts` - Axios client with interceptors
- ✅ `src/features/auth/types/auth.types.ts` - TypeScript types
- ✅ `src/features/auth/services/auth.service.ts` - Auth API service
- ✅ `src/features/auth/context/AuthContext.tsx` - Auth state management
- ✅ `src/features/auth/hooks/useAuth.ts` - useAuth hook
- ✅ `src/features/auth/index.ts` - Public exports
- ✅ `src/features/auth/README.md` - Documentation

## Next Steps

1. Install axios: `npm install axios`
2. Integrate AuthProvider in your app layout
3. Update existing login/register pages to use the new auth context
4. Test the authentication flow
5. Proceed to task 6.8: Create protected route wrapper

## Troubleshooting

### "Cannot find module 'axios'"

Install axios:
```bash
npm install axios
```

### "useAuth must be used within an AuthProvider"

Make sure you've wrapped your app with `<AuthProvider>` in the root layout.

### Token refresh not working

Check that:
1. Backend is running at `NEXT_PUBLIC_BACKEND_URL`
2. Backend `/auth/refresh` endpoint is working
3. Refresh token is valid and not expired

### CORS errors

Ensure backend CORS is configured to allow requests from `http://localhost:3000`.
