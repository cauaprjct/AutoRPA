/**
 * WhatsApp Integration API Client
 */

import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface WhatsAppStatus {
  is_linked: boolean;
  phone_number?: string;
  notifications_enabled: boolean;
}

export interface GenerateCodeRequest {
  phone_number: string;
}

export interface VerifyCodeRequest {
  phone_number: string;
  code: string;
}

export interface UpdateNotificationsRequest {
  enabled: boolean;
}

/**
 * WhatsApp Integration API
 */
export const whatsappApi = {
  /**
   * Get WhatsApp integration status
   */
  async getStatus(): Promise<WhatsAppStatus> {
    const token = localStorage.getItem("access_token");
    const response = await axios.get(`${API_URL}/integrations/whatsapp/status`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
    return response.data;
  },

  /**
   * Generate verification code
   */
  async generateCode(phoneNumber: string): Promise<void> {
    const token = localStorage.getItem("access_token");
    await axios.post(
      `${API_URL}/integrations/whatsapp/generate-code`,
      { phone_number: phoneNumber },
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );
  },

  /**
   * Verify code and link account
   */
  async verifyCode(phoneNumber: string, code: string): Promise<void> {
    const token = localStorage.getItem("access_token");
    await axios.post(
      `${API_URL}/integrations/whatsapp/verify-code`,
      { phone_number: phoneNumber, code },
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );
  },

  /**
   * Update notification settings
   */
  async updateNotifications(enabled: boolean): Promise<void> {
    const token = localStorage.getItem("access_token");
    await axios.patch(
      `${API_URL}/integrations/whatsapp/notifications`,
      { enabled },
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );
  },

  /**
   * Unlink WhatsApp account
   */
  async unlinkAccount(): Promise<void> {
    const token = localStorage.getItem("access_token");
    await axios.delete(`${API_URL}/integrations/whatsapp/unlink`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  },
};
