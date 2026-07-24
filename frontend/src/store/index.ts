// Zustand Store
// Centralized state management for LifeCore-AI

import { create } from 'zustand';

// Define the global app state type
interface AppState {
  // Example state
  theme: 'light' | 'dark';
  user: { name: string; email: string } | null;
  isAuthenticated: boolean;
  // Add more global state as needed
}

// Define actions
interface AppActions {
  setTheme: (theme: 'light' | 'dark') => void;
  setUser: (user: { name: string; email: string } | null) => void;
  setAuth: (isAuthenticated: boolean) => void;
  reset: () => void;
}

// Create the store
const useAppStore = create<AppState & AppActions>((set) => ({
  // Initial state
  theme: 'light',
  user: null,
  isAuthenticated: false,

  // Actions
  setTheme: (theme) => set({ theme }),
  setUser: (user) => set({ user }),
  setAuth: (isAuthenticated) => set({ isAuthenticated }),
  reset: () => set({
    theme: 'light',
    user: null,
    isAuthenticated: false,
  }),
}));

export default useAppStore;
