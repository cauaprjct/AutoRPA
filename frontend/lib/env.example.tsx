/**
 * Example usage of environment variables in the application.
 * This file demonstrates how to use the validated env configuration.
 */

import { env, config, features, isDevelopment, isProduction } from './env';

// ✅ CORRECT: Use the validated env object
export function createApiClient() {
  const baseURL = config.api.baseUrl; // Type-safe and validated
  
  console.log(`API Base URL: ${baseURL}`);
  console.log(`Environment: ${config.app.environment}`);
  
  return {
    baseURL,
    timeout: 10000,
  };
}

// ✅ CORRECT: Use feature flags
export function shouldShowAIFeatures() {
  return features.aiAgent;
}

// ✅ CORRECT: Use environment checks
export function getLogLevel() {
  if (isDevelopment) {
    return 'debug';
  }
  if (isProduction) {
    return 'error';
  }
  return 'info';
}

// ✅ CORRECT: Use config constants
export function validateFileSize(fileSizeBytes: number): boolean {
  return fileSizeBytes <= config.upload.maxSizeBytes;
}

// ✅ CORRECT: Use WebSocket configuration
export function createWebSocketClient() {
  return {
    url: config.api.wsUrl,
    reconnectInterval: config.websocket.reconnectIntervalMs,
    maxReconnectAttempts: config.websocket.maxReconnectAttempts,
  };
}

// ❌ INCORRECT: Don't use process.env directly
// const apiUrl = process.env.NEXT_PUBLIC_BACKEND_URL; // No type safety, no validation

// ❌ INCORRECT: Don't access env variables that don't exist
// const nonExistent = env.NEXT_PUBLIC_NON_EXISTENT; // TypeScript error

// ✅ CORRECT: Optional variables are typed as string | undefined
export function initializeAnalytics() {
  if (config.analytics.id) {
    console.log(`Initializing analytics with ID: ${config.analytics.id}`);
    // Initialize analytics...
  } else {
    console.log('Analytics not configured');
  }
}

// ✅ CORRECT: Use type-safe environment variables in API calls
export async function fetchWorkflows() {
  const response = await fetch(`${config.api.baseUrl}/workflows`, {
    headers: {
      'Content-Type': 'application/json',
    },
  });
  
  return response.json();
}

// ✅ CORRECT: Conditional rendering based on features
export function WorkflowBuilder() {
  if (!features.aiAgent) {
    return <div>AI Agent feature is disabled</div>;
  }
  
  return <div>AI Agent feature is enabled</div>;
}

// ✅ CORRECT: Environment-specific behavior
export function getApiTimeout() {
  // Longer timeout in development for debugging
  return isDevelopment ? 60000 : 10000;
}

/**
 * Summary of best practices:
 * 
 * 1. Always import from './env' instead of using process.env
 * 2. Use the config object for structured access to settings
 * 3. Use feature flags for conditional features
 * 4. Use isDevelopment/isProduction for environment checks
 * 5. TypeScript will catch typos and invalid accesses at compile time
 * 6. All values are validated at build time, so runtime errors are prevented
 */
