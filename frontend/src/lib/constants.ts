// Application Constants for LifeCore-AI

// App configuration
export const APP_CONFIG = {
  name: 'LifeCore-AI',
  version: '1.0.0',
  description: 'SaaS Gerenciado por Agentes Autônomos',
  author: 'LifeCore Team',
};

// API configuration
export const API_CONFIG = {
  baseUrl: process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000',
  timeout: 10000, // 10 seconds
  maxRetries: 3,
};

// Theme configuration
export const THEME_CONFIG = {
  defaultTheme: 'light' as const,
  storageKey: 'lifecore-theme',
};

// Pagination configuration
export const PAGINATION_CONFIG = {
  defaultPage: 1,
  defaultLimit: 10,
  maxLimit: 100,
};

// Local storage keys
export const STORAGE_KEYS = {
  theme: 'lifecore-theme',
  authToken: 'lifecore-auth-token',
  user: 'lifecore-user',
};
