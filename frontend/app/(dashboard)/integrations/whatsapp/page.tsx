"use client";

/**
 * WhatsApp Integration Page
 * 
 * Features:
 * - Link WhatsApp account with phone number
 * - Generate and verify 6-digit code
 * - Enable/disable notifications
 * - View available commands
 * - Unlink account
 */

import * as React from "react";
import { useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { toast } from "sonner";
import { 
  MessageCircle, 
  Phone, 
  CheckCircle2, 
  XCircle, 
  Send, 
  Loader2,
  AlertCircle,
  Info,
  Unlink
} from "lucide-react";
import { whatsappApi } from "@/lib/api/whatsapp";

interface WhatsAppStatus {
  is_linked: boolean;
  phone_number?: string;
  notifications_enabled: boolean;
}

export default function WhatsAppIntegrationPage() {
  const [status, setStatus] = useState<WhatsAppStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [phoneNumber, setPhoneNumber] = useState("");
  const [verificationCode, setVerificationCode] = useState("");
  const [isGeneratingCode, setIsGeneratingCode] = useState(false);
  const [isVerifying, setIsVerifying] = useState(false);
  const [isUnlinking, setIsUnlinking] = useState(false);
  const [isTogglingNotifications, setIsTogglingNotifications] = useState(false);
  const [codeGenerated, setCodeGenerated] = useState(false);

  // Load status on mount
  React.useEffect(() => {
    loadStatus();
  }, []);

  const loadStatus = async () => {
    try {
      setLoading(true);
      const data = await whatsappApi.getStatus();
      setStatus(data);
      if (data.is_linked && data.phone_number) {
        setPhoneNumber(data.phone_number);
      }
    } catch (error: any) {
      toast.error("Failed to load WhatsApp status", {
        description: error.response?.data?.detail || error.message,
      });
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateCode = async () => {
    if (!phoneNumber.trim()) {
      toast.error("Please enter a phone number");
      return;
    }

    try {
      setIsGeneratingCode(true);
      await whatsappApi.generateCode(phoneNumber);
      setCodeGenerated(true);
      toast.success("Verification code sent!", {
        description: "Check your WhatsApp for a 6-digit code",
      });
    } catch (error: any) {
      toast.error("Failed to generate code", {
        description: error.response?.data?.detail || error.message,
      });
    } finally {
      setIsGeneratingCode(false);
    }
  };

  const handleVerifyCode = async () => {
    if (!verificationCode.trim()) {
      toast.error("Please enter the verification code");
      return;
    }

    if (verificationCode.length !== 6) {
      toast.error("Code must be 6 digits");
      return;
    }

    try {
      setIsVerifying(true);
      await whatsappApi.verifyCode(phoneNumber, verificationCode);
      toast.success("Account linked successfully!", {
        description: "You can now receive notifications via WhatsApp",
      });
      setCodeGenerated(false);
      setVerificationCode("");
      await loadStatus();
    } catch (error: any) {
      toast.error("Failed to verify code", {
        description: error.response?.data?.detail || error.message,
      });
    } finally {
      setIsVerifying(false);
    }
  };

  const handleToggleNotifications = async () => {
    if (!status) return;

    try {
      setIsTogglingNotifications(true);
      await whatsappApi.updateNotifications(!status.notifications_enabled);
      toast.success(
        status.notifications_enabled
          ? "Notifications disabled"
          : "Notifications enabled"
      );
      await loadStatus();
    } catch (error: any) {
      toast.error("Failed to update notifications", {
        description: error.response?.data?.detail || error.message,
      });
    } finally {
      setIsTogglingNotifications(false);
    }
  };

  const handleUnlink = async () => {
    if (!confirm("Are you sure you want to unlink your WhatsApp account?")) {
      return;
    }

    try {
      setIsUnlinking(true);
      await whatsappApi.unlinkAccount();
      toast.success("Account unlinked successfully");
      setPhoneNumber("");
      setVerificationCode("");
      setCodeGenerated(false);
      await loadStatus();
    } catch (error: any) {
      toast.error("Failed to unlink account", {
        description: error.response?.data?.detail || error.message,
      });
    } finally {
      setIsUnlinking(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loader2 className="h-8 w-8 animate-spin text-brand" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-heading-lg font-semibold text-text-primary tracking-tight">
          WhatsApp Integration
        </h1>
        <p className="text-body-sm text-text-secondary mt-1">
          Connect your WhatsApp account to receive notifications and control workflows via chat
        </p>
      </div>

      {/* Status Card */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-brand-soft">
                <MessageCircle className="h-5 w-5 text-brand" strokeWidth={2} />
              </div>
              <div>
                <CardTitle>Connection Status</CardTitle>
                <CardDescription>
                  {status?.is_linked
                    ? "Your WhatsApp account is connected"
                    : "No WhatsApp account connected"}
                </CardDescription>
              </div>
            </div>
            {status?.is_linked ? (
              <Badge variant="default" className="bg-success text-white">
                <CheckCircle2 className="h-3 w-3 mr-1" />
                Connected
              </Badge>
            ) : (
              <Badge variant="secondary">
                <XCircle className="h-3 w-3 mr-1" />
                Not Connected
              </Badge>
            )}
          </div>
        </CardHeader>

        {status?.is_linked && status.phone_number && (
          <CardContent>
            <div className="flex items-center gap-2 text-body-sm text-text-secondary">
              <Phone className="h-4 w-4" />
              <span>{status.phone_number}</span>
            </div>
          </CardContent>
        )}
      </Card>

      {/* Link Account Card */}
      {!status?.is_linked && (
        <Card>
          <CardHeader>
            <CardTitle>Link Your Account</CardTitle>
            <CardDescription>
              Enter your phone number to receive a verification code via WhatsApp
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="phone">Phone Number</Label>
              <div className="flex gap-2">
                <Input
                  id="phone"
                  type="tel"
                  placeholder="+1234567890"
                  value={phoneNumber}
                  onChange={(e) => setPhoneNumber(e.target.value)}
                  disabled={codeGenerated}
                  className="flex-1"
                />
                <Button
                  onClick={handleGenerateCode}
                  disabled={isGeneratingCode || codeGenerated}
                >
                  {isGeneratingCode ? (
                    <>
                      <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                      Sending...
                    </>
                  ) : (
                    <>
                      <Send className="h-4 w-4 mr-2" />
                      Generate Code
                    </>
                  )}
                </Button>
              </div>
              <p className="text-caption text-text-tertiary">
                Include country code (e.g., +1 for US, +55 for Brazil)
              </p>
            </div>

            {codeGenerated && (
              <div className="space-y-2 animate-in-fast">
                <Label htmlFor="code">Verification Code</Label>
                <div className="flex gap-2">
                  <Input
                    id="code"
                    type="text"
                    placeholder="123456"
                    value={verificationCode}
                    onChange={(e) => setVerificationCode(e.target.value.replace(/\D/g, "").slice(0, 6))}
                    maxLength={6}
                    className="flex-1"
                  />
                  <Button onClick={handleVerifyCode} disabled={isVerifying}>
                    {isVerifying ? (
                      <>
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                        Verifying...
                      </>
                    ) : (
                      <>
                        <CheckCircle2 className="h-4 w-4 mr-2" />
                        Verify
                      </>
                    )}
                  </Button>
                </div>
                <div className="flex items-start gap-2 p-3 rounded-md bg-brand-soft/50 border border-brand/20">
                  <Info className="h-4 w-4 text-brand shrink-0 mt-0.5" />
                  <p className="text-caption text-text-secondary">
                    Check your WhatsApp for a 6-digit verification code. The code expires in 5 minutes.
                  </p>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Notifications Card */}
      {status?.is_linked && (
        <Card>
          <CardHeader>
            <CardTitle>Notifications</CardTitle>
            <CardDescription>
              Receive automatic notifications when workflows complete or fail
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label htmlFor="notifications" className="text-body-sm font-medium">
                  Enable Notifications
                </Label>
                <p className="text-caption text-text-tertiary">
                  Get notified about execution results via WhatsApp
                </p>
              </div>
              <Switch
                id="notifications"
                checked={status.notifications_enabled}
                onCheckedChange={handleToggleNotifications}
                disabled={isTogglingNotifications}
              />
            </div>
          </CardContent>
        </Card>
      )}

      {/* Commands Card */}
      <Card>
        <CardHeader>
          <CardTitle>Available Commands</CardTitle>
          <CardDescription>
            Send these commands to the WhatsApp bot to control your workflows
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="space-y-2">
            <div className="flex items-start gap-3 p-3 rounded-md bg-surface-elevated">
              <code className="text-mono text-brand font-medium">/list</code>
              <p className="text-body-sm text-text-secondary flex-1">
                List all your active workflows
              </p>
            </div>
            <div className="flex items-start gap-3 p-3 rounded-md bg-surface-elevated">
              <code className="text-mono text-brand font-medium">/run &lt;workflow&gt;</code>
              <p className="text-body-sm text-text-secondary flex-1">
                Execute a specific workflow by name
              </p>
            </div>
            <div className="flex items-start gap-3 p-3 rounded-md bg-surface-elevated">
              <code className="text-mono text-brand font-medium">/status [id]</code>
              <p className="text-body-sm text-text-secondary flex-1">
                Check the status of an execution (optional execution ID)
              </p>
            </div>
            <div className="flex items-start gap-3 p-3 rounded-md bg-surface-elevated">
              <code className="text-mono text-brand font-medium">/help</code>
              <p className="text-body-sm text-text-secondary flex-1">
                Show help message with all available commands
              </p>
            </div>
          </div>

          <Separator />

          <div className="flex items-start gap-2 p-3 rounded-md bg-warning-soft/50 border border-warning/20">
            <AlertCircle className="h-4 w-4 text-warning shrink-0 mt-0.5" />
            <p className="text-caption text-text-secondary">
              Commands only work after linking your WhatsApp account. Make sure to use the exact workflow name.
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Unlink Card */}
      {status?.is_linked && (
        <Card className="border-danger/20">
          <CardHeader>
            <CardTitle className="text-danger">Danger Zone</CardTitle>
            <CardDescription>
              Permanently unlink your WhatsApp account from this application
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button
              variant="destructive"
              onClick={handleUnlink}
              disabled={isUnlinking}
            >
              {isUnlinking ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Unlinking...
                </>
              ) : (
                <>
                  <Unlink className="h-4 w-4 mr-2" />
                  Unlink Account
                </>
              )}
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
