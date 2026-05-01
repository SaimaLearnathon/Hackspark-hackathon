import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import './App.css';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import Products from './pages/Products';
import Availability from './pages/Availability';
import Chat from './pages/Chat';
import UserProfile from './pages/UserProfile';
import CategoryExplorer from './pages/CategoryExplorer';

function App() {
  // Development: Skip login by setting default token and user
  const defaultToken = localStorage.getItem('token') || 'dev-token-12345';
  const [token, setToken] = useState(defaultToken);
  const [user, setUser] = useState(null);

  // Debug logging
  console.log('App rendered - Token:', token, 'Token is falsy:', !token);

  useEffect(() => {
    // Set default dev user if not exists
    let storedUser = localStorage.getItem('user');
    if (!storedUser) {
      const devUser = { id: 1, name: 'Dev User', email: 'dev@test.com' };
      localStorage.setItem('user', JSON.stringify(devUser));
      storedUser = JSON.stringify(devUser);
      console.log('Created default dev user:', devUser);
    }
    
    if (storedUser) {
      try {
        const parsedUser = JSON.parse(storedUser);
        setUser(parsedUser);
        console.log('Set user:', parsedUser);
      } catch (e) {
        console.error('Failed to parse stored user', e);
      }
    }
  }, []);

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
            <Route path="/login" element={<Login onLoginSuccess={handleLoginSuccess} />} />
            <Route path="/register" element={<Register onRegisterSuccess={handleRegisterSuccess} />} />
            
            <Route path="/dashboard" element={<Dashboard user={user} onLogout={handleLogout} />} />
          <Route path="/products" element={<Products user={user} onLogout={handleLogout} />} />
          <Route path="/availability" element={<Availability user={user} onLogout={handleLogout} />} />
          <Route path="/chat" element={<Chat user={user} onLogout={handleLogout} />} />
          <Route path="/profile" element={<UserProfile user={user} onLogout={handleLogout} />} />
          <Route path="/categories" element={<CategoryExplorer user={user} onLogout={handleLogout} />} />
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </div>
      </Router>
    );
  

  // return (
  //   <Router>
  //     <div className="app">
  //       <Routes>
  //         <Route path="/dashboard" element={<Dashboard user={user} onLogout={handleLogout} />} />
  //         <Route path="/products" element={<Products user={user} onLogout={handleLogout} />} />
  //         <Route path="/availability" element={<Availability user={user} onLogout={handleLogout} />} />
  //         <Route path="/chat" element={<Chat user={user} onLogout={handleLogout} />} />
  //         <Route path="/profile" element={<UserProfile user={user} onLogout={handleLogout} />} />
  //         <Route path="/categories" element={<CategoryExplorer user={user} onLogout={handleLogout} />} />
  //         <Route path="/" element={<Navigate to="/dashboard" replace />} />
  //       </Routes>
  //     </div>
  //   </Router>
  // );
}

export default App;
