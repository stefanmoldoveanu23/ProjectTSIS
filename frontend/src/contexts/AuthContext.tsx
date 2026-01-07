import React, { createContext, useContext, useState, useEffect } from 'react';

// User types enum matching backend
export const UserType = {
  ADMIN: 0,
  COURIER: 1,
  MANAGER: 2,
} as const;

export type UserType = typeof UserType[keyof typeof UserType];

interface User {
  id: string;
  name: string;
  email: string;
  user_type: number;
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<User | null>;
  logout: () => void;
  register: (data: RegisterData) => Promise<void>;
  isAuthenticated: boolean;
  isLoading: boolean;
}

interface RegisterData {
  name: string;
  email: string;
  password: string;
  userType?: 'manager' | 'courier';
  vehicle_type?: string;
  max_capacity?: number;
  home_warehouse_id?: string;
  cross_warehouse_enabled?: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

const API_BASE_URL = 'http://localhost:8000';

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Load token from localStorage on mount
  useEffect(() => {
    const storedToken = localStorage.getItem('auth_token');
    if (storedToken) {
      fetchUserData(storedToken);
    } else {
      setIsLoading(false);
    }
  }, []);

  const fetchUserData = async (authToken: string) => {
    try {
      const response = await fetch(`${API_BASE_URL}/users/authorized`, {
        headers: {
          'Authorization': `Bearer ${authToken}`
        }
      });

      if (response.ok) {
        const userData = await response.json();
        setUser(userData);
        setToken(authToken);
      } else {
        // Token invalid or expired
        localStorage.removeItem('auth_token');
        setToken(null);
        setUser(null);
      }
    } catch (error) {
      console.error('Failed to fetch user data:', error);
      localStorage.removeItem('auth_token');
    } finally {
      setIsLoading(false);
    }
  };

  const login = async (email: string, password: string): Promise<User | null> => {
    try {
      const response = await fetch(`${API_BASE_URL}/users/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Login failed');
      }

      const data = await response.json();
      const authToken = data.access_token;

      localStorage.setItem('auth_token', authToken);
      await fetchUserData(authToken);
      
      // Fetch and return the user
      const userResponse = await fetch(`${API_BASE_URL}/users/authorized`, {
        headers: {
          'Authorization': `Bearer ${authToken}`
        }
      });
      
      if (userResponse.ok) {
        const userData = await userResponse.json();
        return userData;
      }
      
      return null;
    } catch (error: any) {
      // Clear any stale data
      localStorage.removeItem('auth_token');
      setToken(null);
      setUser(null);
      throw error;
    }
  };

  const logout = () => {
    localStorage.removeItem('auth_token');
    setToken(null);
    setUser(null);
  };

  const register = async (data: RegisterData) => {
    const endpoint = data.userType === 'courier' 
      ? '/users/courier' 
      : '/users/manager';

    const payload = data.userType === 'courier'
      ? {
          name: data.name,
          email: data.email,
          password: data.password,
          vehicle_type: data.vehicle_type,
          max_capacity: data.max_capacity,
          home_warehouse_id: data.home_warehouse_id,
          cross_warehouse_enabled: data.cross_warehouse_enabled || false,
        }
      : {
          name: data.name,
          email: data.email,
          password: data.password,
        };

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Registration failed');
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        login,
        logout,
        register,
        isAuthenticated: !!user,
        isLoading,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

