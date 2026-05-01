import React, { useState, useEffect } from 'react';
import './App.css';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';

function App() {
  const [currentPage, setCurrentPage] = useState('login');
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));

  useEffect(() => {
    if (token) {
      setCurrentPage('dashboard');
    }
  }, [token]);

  const handleLoginSuccess = (data) => {
    localStorage.setItem('token', data.token);
    setToken(data.token);
    setUser(data.user);
    setCurrentPage('dashboard');
  };

  const handleRegisterSuccess = (data) => {
    localStorage.setItem('token', data.token);
    setToken(data.token);
    setUser(data.user);
    setCurrentPage('dashboard');
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
    setCurrentPage('login');
  };

  const togglePage = () => {
    setCurrentPage(currentPage === 'login' ? 'register' : 'login');
  };

  return (
    <div className="app">
      {!token ? (
        <>
          {currentPage === 'login' ? (
            <Login onLoginSuccess={handleLoginSuccess} onTogglePage={togglePage} />
          ) : (
            <Register onRegisterSuccess={handleRegisterSuccess} onTogglePage={togglePage} />
          )}
        </>
      ) : (
        <Dashboard user={user} onLogout={handleLogout} />
      )}
    </div>
  );
}

export default App;
