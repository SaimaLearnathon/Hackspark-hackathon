import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import './App.css';
import { api } from './api';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import Products from './pages/Products';
import Availability from './pages/Availability';
import Chat from './pages/Chat';
import UserProfile from './pages/UserProfile';
import CategoryExplorer from './pages/CategoryExplorer';
import Trending from './pages/Trending';

function ProtectedRoute({ token, children }) {
  if (!token) {
    return <Navigate to="/login" replace />;
  }

  return children;
}

function App() {
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [user, setUser] = useState(() => {
    const storedUser = localStorage.getItem('user');
    if (!storedUser) return null;

    try {
      return JSON.parse(storedUser);
    } catch {
      return null;
    }
  });

  useEffect(() => {
    if (!token) return;

    async function refreshProfile() {
      try {
        const response = await api.getProfile();
        localStorage.setItem('user', JSON.stringify(response.data));
        setUser(response.data);
      } catch {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        setToken(null);
        setUser(null);
      }
    }

    refreshProfile();
  }, [token]);

  const handleLoginSuccess = (data) => {
    localStorage.setItem('token', data.token);
    localStorage.setItem('user', JSON.stringify(data.user || data));
    setToken(data.token);
    setUser(data.user || data);
  };

  const handleRegisterSuccess = (data) => {
    localStorage.setItem('token', data.token);
    localStorage.setItem('user', JSON.stringify(data.user || data));
    setToken(data.token);
    setUser(data.user || data);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setToken(null);
    setUser(null);
  };
  return (
    <Router>
      <div className="app">
        <Routes>
          <Route path="/login" element={token ? <Navigate to="/dashboard" replace /> : <Login onLoginSuccess={handleLoginSuccess} />} />
          <Route path="/register" element={token ? <Navigate to="/dashboard" replace /> : <Register onRegisterSuccess={handleRegisterSuccess} />} />
          <Route path="/dashboard" element={<ProtectedRoute token={token}><Dashboard user={user} onLogout={handleLogout} /></ProtectedRoute>} />
          <Route path="/products" element={<ProtectedRoute token={token}><Products user={user} onLogout={handleLogout} /></ProtectedRoute>} />
          <Route path="/availability" element={<ProtectedRoute token={token}><Availability user={user} onLogout={handleLogout} /></ProtectedRoute>} />
          <Route path="/chat" element={<ProtectedRoute token={token}><Chat user={user} onLogout={handleLogout} /></ProtectedRoute>} />
          <Route path="/profile" element={<ProtectedRoute token={token}><UserProfile user={user} onLogout={handleLogout} /></ProtectedRoute>} />
          <Route path="/categories" element={<ProtectedRoute token={token}><CategoryExplorer user={user} onLogout={handleLogout} /></ProtectedRoute>} />
          <Route path="/trending" element={<ProtectedRoute token={token}><Trending user={user} onLogout={handleLogout} /></ProtectedRoute>} />
          <Route path="/" element={<Navigate to={token ? "/dashboard" : "/login"} replace />} />
          <Route path="*" element={<Navigate to={token ? "/dashboard" : "/login"} replace />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
