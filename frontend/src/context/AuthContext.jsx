import React, { createContext, useState, useContext, useEffect } from 'react';
import { authAPI } from '../api/auth';

// Create the context
const AuthContext = createContext(null);

// Custom hook to use auth context
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Auth Provider component
export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Load user from localStorage on initial render
// Load user from localStorage on initial render
useEffect(() => {
  const loadUser = async () => {
    const token = localStorage.getItem('access_token');
    const storedUser = localStorage.getItem('user');

    console.log('Loading user - token exists:', !!token);
    console.log('Loading user - storedUser exists:', !!storedUser);

    if (token && storedUser) {
      try {
        // Try to parse stored user
        const parsedUser = JSON.parse(storedUser);
        console.log('Stored user parsed:', parsedUser);

        // Verify token is still valid by making a request
        const response = await authAPI.getUser();
        console.log('User verification response:', response.data);

        setUser(response.data);
        // Update stored user with latest data
        localStorage.setItem('user', JSON.stringify(response.data));
      } catch (error) {
        console.error('Token validation failed:', error);
        // Clear invalid data
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        setUser(null);
      }
    } else {
      console.log('No token or stored user found');
      setUser(null);
    }
    setLoading(false);
  };

  loadUser();
}, []);


const login = async (credentials) => {
  try {
    console.log('AuthContext login called with:', credentials);

    const loginData = {
      email: credentials.email,
      password: credentials.password,
    };

    const response = await authAPI.login(loginData);
    console.log('Login response:', response.data);

    // Handle different token formats
    let accessToken = null;
    let refreshToken = null;

    // Your Django returns 'access' and 'refresh' (not 'access_token')
    if (response.data.access) {
      accessToken = response.data.access;
      refreshToken = response.data.refresh;
      console.log('✅ Using access token (from "access" field)');
    } else if (response.data.access_token) {
      accessToken = response.data.access_token;
      refreshToken = response.data.refresh_token;
      console.log('✅ Using access_token');
    } else if (response.data.key) {
      accessToken = response.data.key;
      console.log('✅ Using key');
    }

    if (accessToken) {
      localStorage.setItem('access_token', accessToken);
      if (refreshToken) {
        localStorage.setItem('refresh_token', refreshToken);
      }

      // Store user data
      const userData = response.data.user;
      setUser(userData);
      localStorage.setItem('user', JSON.stringify(userData));

      console.log('✅ Login successful');
      return { success: true };
    } else {
      console.error('No token found in response');
      console.error('Response keys:', Object.keys(response.data));
      return { success: false, error: 'Invalid response from server' };
    }
  } catch (error) {
    console.error('Login error:', error);
    let errorMessage = 'Invalid credentials';
    if (error.response?.data) {
      const errorData = error.response.data;
      if (errorData.non_field_errors) {
        errorMessage = errorData.non_field_errors[0];
      } else if (errorData.email) {
        errorMessage = errorData.email[0];
      } else if (errorData.password) {
        errorMessage = errorData.password[0];
      }
    }
    return { success: false, error: errorMessage };
  }
};


const register = async (userData) => {
  try {
    console.log('AuthContext register called with:', userData);

    const registerData = {
      username: userData.username,
      email: userData.email,
      password1: userData.password1,
      password2: userData.password2,
      first_name: userData.first_name || '',
      last_name: userData.last_name || '',
    };

    const response = await authAPI.register(registerData);
    console.log('Registration response:', response.data);

    // Handle token format (same as login)
    let accessToken = null;
    let refreshToken = null;

    if (response.data.access) {
      accessToken = response.data.access;
      refreshToken = response.data.refresh;
    } else if (response.data.access_token) {
      accessToken = response.data.access_token;
      refreshToken = response.data.refresh_token;
    } else if (response.data.key) {
      accessToken = response.data.key;
    }

    if (accessToken) {
      localStorage.setItem('access_token', accessToken);
      if (refreshToken) {
        localStorage.setItem('refresh_token', refreshToken);
      }
    }

    const userDataResponse = response.data.user || response.data;
    setUser(userDataResponse);
    localStorage.setItem('user', JSON.stringify(userDataResponse));

    return { success: true };
  } catch (error) {
    console.error('Registration error:', error);
    let errorMessage = 'Registration failed';
    if (error.response?.data) {
      const errorData = error.response.data;
      if (errorData.username) {
        errorMessage = Array.isArray(errorData.username) ? errorData.username[0] : errorData.username;
      } else if (errorData.email) {
        errorMessage = Array.isArray(errorData.email) ? errorData.email[0] : errorData.email;
      } else if (errorData.password1) {
        errorMessage = Array.isArray(errorData.password1) ? errorData.password1[0] : errorData.password1;
      }
    }
    return { success: false, error: errorMessage };
  }
};

  const logout = async () => {
    try {
      await authAPI.logout();
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('user');
      setUser(null);
    }
  };

  const updateProfile = async (userData) => {
    try {
      const response = await authAPI.updateProfile(userData);
      setUser(response.data);
      localStorage.setItem('user', JSON.stringify(response.data));
      return { success: true };
    } catch (error) {
      console.error('Update profile error:', error);
      return { success: false, error: error.response?.data };
    }
  };

  const changePassword = async (passwordData) => {
    try {
      await authAPI.changePassword(passwordData);
      return { success: true };
    } catch (error) {
      console.error('Change password error:', error);
      return { success: false, error: error.response?.data };
    }
  };

  const value = {
    user,
    loading,
    login,
    register,
    logout,
    updateProfile,
    changePassword,
    isAuthenticated: !!user,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};