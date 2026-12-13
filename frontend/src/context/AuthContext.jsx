
import { createContext, useContext, useState } from 'react';

const AuthContext = createContext(null);

// Read user information from JWT payload
function getUserFromToken(token) {
  try {
    if (!token) return null;

    const payload = token.split('.')[1];
    const base64 = payload.replace(/-/g, '+').replace(/_/g, '/');
    const decoded = atob(base64);
    
    return JSON.parse(decoded);
  } catch {
    return null;
  }
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(
    () => localStorage.getItem('access_token')
  );

  const user = getUserFromToken(token);
  const isAdmin = user?.role?.toLowerCase() === 'admin';

  const login = (accessToken) => {
    localStorage.setItem('access_token', accessToken);
    setToken(accessToken);
  };

  const logout = () => {
    localStorage.removeItem('access_token');
    setToken(null);
  };

  return (
    <AuthContext.Provider
      value={{ token, user, isAdmin, login, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
