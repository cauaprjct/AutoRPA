/**
 * Environment variable validation using Zod.
 * Ensures all required environment variables are present and valid at build time.
 */

import { z } from 'zod';

/**
 * Schema for environment variables validation.
 * All NEXT_PUBLIC_* variables are validated here.
 */
const envSchema = z.object({
  // Backend API Configuration
  NEXT_PUBLIC_BACKEND_URL: z
    .string()
    .url('NEXT_PUBLIC_BACKEND_URL must be a valid URL')
    .describe('Backend API base URL'),
  
  NEXT_PUBLIC_WS_URL: z
    .string()
    .regex(/^wss?:\/\//, 'NEXT_PUBLIC_WS_URL must be a valid WebSocket URL')
    .describe('WebSocket server URL'),
  
  // Frontend URL
  NEXT_PUBLIC_FRONTEND_URL: z
    .string()
    .url('NEXT_PUBLIC_FRONTEND_URL must be a valid URL')
    .describe('Frontend application URL'),
  
  // Environment
  NEXT_PUBLIC_ENVIRONMENT: z
    .enum(['development', 'staging', 'production'])
    .default('development')
    .describe('Application environment'),
  
  // Feature Flags
  NEXT_PUBLIC_ENABLE_AI_AGENT: z
    .string()
    .default('true')
    .transform((val) => val === 'true')
    .describe('Enable AI agent features'),
  
  NEXT_PUBLIC_ENABLE_RECORDING_MODE: z
    .string()
    .default('true')
    .transform((val) => val === 'true')
    .describe('Enable recording mode'),
  
  NEXT_PUBLIC_ENABLE_DOCUMENT_INTELLIGENCE: z
    .string()
    .default('true')
    .transform((val) => val === 'true')
    .describe('Enable document intelligence features'),
  
  // Upload Configuration
  NEXT_PUBLIC_MAX_FILE_SIZE_MB: z
    .string()
    .default('10')
    .transform((val) => parseInt(val, 10))
    .pipe(z.number().min(1).max(100))
    .describe('Maximum file upload size in MB'),
  
  // WebSocket Configuration
  NEXT_PUBLIC_WS_RECONNECT_INTERVAL_MS: z
    .string()
    .default('3000')
    .transform((val) => parseInt(val, 10))
    .pipe(z.number().min(1000).max(60000))
    .describe('WebSocket reconnection interval in milliseconds'),
  
  NEXT_PUBLIC_WS_MAX_RECONNECT_ATTEMPTS: z
    .string()
    .default('5')
    .transform((val) => parseInt(val, 10))
    .pipe(z.number().min(1).max(20))
    .describe('Maximum WebSocket reconnection attempts'),
  
  // Optional: Analytics
  NEXT_PUBLIC_ANALYTICS_ID: z
    .string()
    .optional()
    .describe('Analytics tracking ID'),
  
  // Optional: Sentry
  NEXT_PUBLIC_SENTRY_DSN: z
    .string()
    .optional()
    .describe('Sentry DSN for error tracking'),
});

/**
 * Type-safe environment variables.
 * Inferred from the Zod schema.
 */
export type Env = z.infer<typeof envSchema>;

/**
 * Validates and parses environment variables.
 * Throws an error if validation fails.
 */
function validateEnv(): Env {
  try {
    const parsed = envSchema.parse({
      NEXT_PUBLIC_BACKEND_URL: process.env.NEXT_PUBLIC_BACKEND_URL,
      NEXT_PUBLIC_WS_URL: process.env.NEXT_PUBLIC_WS_URL,
      NEXT_PUBLIC_FRONTEND_URL: process.env.NEXT_PUBLIC_FRONTEND_URL,
      NEXT_PUBLIC_ENVIRONMENT: process.env.NEXT_PUBLIC_ENVIRONMENT,
      NEXT_PUBLIC_ENABLE_AI_AGENT: process.env.NEXT_PUBLIC_ENABLE_AI_AGENT,
      NEXT_PUBLIC_ENABLE_RECORDING_MODE: process.env.NEXT_PUBLIC_ENABLE_RECORDING_MODE,
      NEXT_PUBLIC_ENABLE_DOCUMENT_INTELLIGENCE: process.env.NEXT_PUBLIC_ENABLE_DOCUMENT_INTELLIGENCE,
      NEXT_PUBLIC_MAX_FILE_SIZE_MB: process.env.NEXT_PUBLIC_MAX_FILE_SIZE_MB,
      NEXT_PUBLIC_WS_RECONNECT_INTERVAL_MS: process.env.NEXT_PUBLIC_WS_RECONNECT_INTERVAL_MS,
      NEXT_PUBLIC_WS_MAX_RECONNECT_ATTEMPTS: process.env.NEXT_PUBLIC_WS_MAX_RECONNECT_ATTEMPTS,
      NEXT_PUBLIC_ANALYTICS_ID: process.env.NEXT_PUBLIC_ANALYTICS_ID,
      NEXT_PUBLIC_SENTRY_DSN: process.env.NEXT_PUBLIC_SENTRY_DSN,
    });

    return parsed;
  } catch (error) {
    if (error instanceof z.ZodError) {
      const missingVars = error.issues
        .map((err) => `  - ${err.path.join('.')}: ${err.message}`)
        .join('\n');
      
      throw new Error(
        `❌ Invalid environment variables:\n${missingVars}\n\n` +
        `Please check your .env.local file and ensure all required variables are set.\n` +
        `See .env.example for reference.`
      );
    }
    throw error;
  }
}

/**
 * Validated environment variables.
 * Use this instead of process.env for type safety.
 */
export const env = validateEnv();

/**
 * Helper functions for environment checks.
 */
export const isDevelopment = env.NEXT_PUBLIC_ENVIRONMENT === 'development';
export const isStaging = env.NEXT_PUBLIC_ENVIRONMENT === 'staging';
export const isProduction = env.NEXT_PUBLIC_ENVIRONMENT === 'production';

/**
 * Feature flags.
 */
export const features = {
  aiAgent: env.NEXT_PUBLIC_ENABLE_AI_AGENT,
  recordingMode: env.NEXT_PUBLIC_ENABLE_RECORDING_MODE,
  documentIntelligence: env.NEXT_PUBLIC_ENABLE_DOCUMENT_INTELLIGENCE,
} as const;

/**
 * Configuration constants derived from environment variables.
 */
export const config = {
  api: {
    baseUrl: env.NEXT_PUBLIC_BACKEND_URL,
    wsUrl: env.NEXT_PUBLIC_WS_URL,
  },
  app: {
    url: env.NEXT_PUBLIC_FRONTEND_URL,
    environment: env.NEXT_PUBLIC_ENVIRONMENT,
  },
  upload: {
    maxSizeMB: env.NEXT_PUBLIC_MAX_FILE_SIZE_MB,
    maxSizeBytes: env.NEXT_PUBLIC_MAX_FILE_SIZE_MB * 1024 * 1024,
  },
  websocket: {
    reconnectIntervalMs: env.NEXT_PUBLIC_WS_RECONNECT_INTERVAL_MS,
    maxReconnectAttempts: env.NEXT_PUBLIC_WS_MAX_RECONNECT_ATTEMPTS,
  },
  analytics: {
    id: env.NEXT_PUBLIC_ANALYTICS_ID,
  },
  sentry: {
    dsn: env.NEXT_PUBLIC_SENTRY_DSN,
  },
} as const;
