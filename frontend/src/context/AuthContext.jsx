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
    console.log('Login response FULL:', response);
    console.log('Login response data:', response.data);

    // Check different possible response formats
    let accessToken = null;
    let refreshToken = null;
    let userData = null;

    // Django REST Auth with JWT returns access_token and refresh_token
    if (response.data.access_token) {
      accessToken = response.data.access_token;
      refreshToken = response.data.refresh_token;
      userData = response.data.user;
    }
    // Alternative: if tokens are in different fields
    else if (response.data.access) {
      accessToken = response.data.access;
      refreshToken = response.data.refresh;
      userData = response.data.user;
    }
    // If user data is directly in response
    else if (response.data.key) {
      // Token auth (not JWT)
      accessToken = response.data.key;
      userData = response.data.user;
    }

    if (accessToken) {
      localStorage.setItem('access_token', accessToken);
      console.log('✅ Access token stored:', accessToken.substring(0, 20) + '...');
    } else {
      console.error('❌ No access token in response:', response.data);
    }

    if (refreshToken) {
      localStorage.setItem('refresh_token', refreshToken);
      console.log('✅ Refresh token stored');
    }

    if (userData) {
      setUser(userData);
      localStorage.setItem('user', JSON.stringify(userData));
      console.log('✅ User data stored:', userData);
    } else {
      console.error('❌ No user data in response');
    }

    // Verify storage worked
    console.log('Verification - access_token in localStorage:', !!localStorage.getItem('access_token'));
    console.log('Verification - user in localStorage:', !!localStorage.getItem('user'));

    return { success: true };
  } catch (error) {
    console.error('Login error:', error);
    console.error('Error response:', error.response);

    let errorMessage = 'Invalid credentials';
    if (error.response?.data) {
      const errorData = error.response.data;

      if (typeof errorData === 'object') {
        if (errorData.non_field_errors) {
          errorMessage = Array.isArray(errorData.non_field_errors)
            ? errorData.non_field_errors[0]
            : errorData.non_field_errors;
        } else if (errorData.email) {
          errorMessage = Array.isArray(errorData.email) ? errorData.email[0] : errorData.email;
        } else if (errorData.password) {
          errorMessage = Array.isArray(errorData.password) ? errorData.password[0] : errorData.password;
        } else if (errorData.detail) {
          errorMessage = errorData.detail;
        }
      } else if (typeof errorData === 'string') {
        errorMessage = errorData;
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

      if (response.data.access_token) {
        localStorage.setItem('access_token', response.data.access_token);
      }
      if (response.data.refresh_token) {
        localStorage.setItem('refresh_token', response.data.refresh_token);
      }

      const userDataResponse = response.data.user || response.data;
      setUser(userDataResponse);
      localStorage.setItem('user', JSON.stringify(userDataResponse));

      return { success: true };
    } catch (error) {
      console.error('Registration error:', error);
      console.error('Error response:', error.response);

      let errorMessage = 'Registration failed';
      if (error.response?.data) {
        const errorData = error.response.data;

        if (typeof errorData === 'object') {
          if (errorData.username) {
            errorMessage = Array.isArray(errorData.username) ? errorData.username[0] : errorData.username;
          } else if (errorData.email) {
            errorMessage = Array.isArray(errorData.email) ? errorData.email[0] : errorData.email;
          } else if (errorData.password1) {
            errorMessage = Array.isArray(errorData.password1) ? errorData.password1[0] : errorData.password1;
          } else if (errorData.non_field_errors) {
            errorMessage = Array.isArray(errorData.non_field_errors) ? errorData.non_field_errors[0] : errorData.non_field_errors;
          } else {
            errorMessage = JSON.stringify(errorData);
          }
        } else if (typeof errorData === 'string') {
          errorMessage = errorData;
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