import React, { createContext, useContext, useEffect, useState } from 'react';

export type Theme = 'light' | 'dark';
/** What the user chose; "system" follows the device. */
export type ThemePreference = Theme | 'system';

interface ThemeContextType {
  /** The look in use now. */
  theme: Theme;
  preference: ThemePreference;
  setTheme: (preference: ThemePreference) => void;
}

const DARK_DEVICE = '(prefers-color-scheme: dark)';
const deviceTheme = (): Theme => (typeof window !== 'undefined' && window.matchMedia?.(DARK_DEVICE).matches ? 'dark' : 'light');

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

export const ThemeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [preference, setPreference] = useState<ThemePreference>(() => {
    if (typeof window === 'undefined') return 'light';
    const saved = localStorage.getItem('cruiser_theme');
    if (saved === 'dark' || saved === 'light' || saved === 'system') return saved;
    // Fall back to system preference if no saved preference
    return deviceTheme();
  });
  const [device, setDevice] = useState<Theme>(deviceTheme);
  const theme = preference === 'system' ? device : preference;

  useEffect(() => {
    const query = window.matchMedia?.(DARK_DEVICE);
    if (!query) return;
    const follow = () => setDevice(query.matches ? 'dark' : 'light');
    follow();
    query.addEventListener('change', follow);
    return () => query.removeEventListener('change', follow);
  }, []);

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    localStorage.setItem('cruiser_theme', preference);
  }, [theme, preference]);

  const setTheme = (next: ThemePreference) => {
    setPreference(next);
  };

  return (
    <ThemeContext.Provider value={{ theme, preference, setTheme }}>
      {children}
    </ThemeContext.Provider>
  );
};

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) throw new Error('useTheme must be used within ThemeProvider');
  return context;
};
