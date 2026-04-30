'use client';

/**
 * Settings Page
 *
 * User profile + workspace settings. Profile fed by /auth/me.
 */

import { ProtectedRoute } from '@/components/auth';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { useAuth } from '@/features/auth';
import { User as UserIcon, Mail, Shield, Building2, LogOut, KeyRound } from 'lucide-react';

export default function SettingsPage() {
  const { user, logout } = useAuth();

  return (
    <ProtectedRoute>
      <div className="space-y-6 max-w-3xl">
        <div>
          <h1 className="text-2xl font-bold">Settings</h1>
          <p className="text-muted-foreground mt-1">
            Manage your profile and workspace preferences
          </p>
        </div>

        {/* Profile */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <UserIcon className="h-5 w-5" />
              Profile
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-4">
              <div className="h-16 w-16 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white font-bold text-xl">
                {user?.full_name?.charAt(0).toUpperCase() ?? '?'}
              </div>
              <div>
                <p className="font-semibold text-lg">{user?.full_name ?? 'Unknown'}</p>
                <p className="text-sm text-muted-foreground">{user?.email}</p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-4">
              <div>
                <label className="text-sm font-medium mb-1 flex items-center gap-1">
                  <Mail className="h-3 w-3" /> Email
                </label>
                <Input value={user?.email ?? ''} disabled />
              </div>
              <div>
                <label className="text-sm font-medium mb-1 flex items-center gap-1">
                  <UserIcon className="h-3 w-3" /> Full name
                </label>
                <Input value={user?.full_name ?? ''} disabled />
              </div>
              <div>
                <label className="text-sm font-medium mb-1 flex items-center gap-1">
                  <Shield className="h-3 w-3" /> Role
                </label>
                <Input value={user?.role ?? ''} disabled />
              </div>
              <div>
                <label className="text-sm font-medium mb-1 flex items-center gap-1">
                  <Building2 className="h-3 w-3" /> Tenant ID
                </label>
                <Input value={user?.tenant_id ?? ''} disabled className="font-mono text-xs" />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Security */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <KeyRound className="h-5 w-5" />
              Security
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-sm">Password</p>
                <p className="text-xs text-muted-foreground">
                  Change your account password
                </p>
              </div>
              <Button variant="outline" size="sm" disabled>
                Change password
              </Button>
            </div>
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-sm">Two-factor authentication</p>
                <p className="text-xs text-muted-foreground">
                  Add an extra layer of security
                </p>
              </div>
              <Button variant="outline" size="sm" disabled>
                Enable 2FA
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Session */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-red-600">
              <LogOut className="h-5 w-5" />
              Session
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-sm">Sign out</p>
                <p className="text-xs text-muted-foreground">
                  End your session on this device
                </p>
              </div>
              <Button
                variant="outline"
                size="sm"
                className="text-red-600 hover:text-red-700"
                onClick={() => logout()}
              >
                <LogOut className="h-4 w-4 mr-2" />
                Sign out
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </ProtectedRoute>
  );
}
