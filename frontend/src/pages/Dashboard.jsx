import React from 'react';
import { useNavigate } from 'react-router-dom';
import './Dashboard.css';

function Dashboard({ user, onLogout }) {
  const navigate = useNavigate();

  const handleLogout = () => {
    onLogout();
    navigate('/login');
  };

  return (
    <div className="dashboard-container">
      <div className="sidebar">
        <div className="sidebar-header">
          <h1 className="brand">rentpi</h1>
        </div>
        <nav className="sidebar-nav">
          <button onClick={() => navigate('/dashboard')} className="nav-btn active">
            Dashboard
          </button>
          <button onClick={() => navigate('/products')} className="nav-btn">
            Browse Products
          </button>
          <button onClick={() => navigate('/availability')} className="nav-btn">
            Check Availability
          </button>
          <button onClick={() => navigate('/chat')} className="nav-btn">
            Chat Assistant
          </button>
          <button onClick={() => navigate('/profile')} className="nav-btn">
            My Profile
          </button>
          <button onClick={() => navigate('/categories')} className="nav-btn">
            Category Trends
          </button>
        </nav>
        <button onClick={handleLogout} className="logout-btn">
          Logout
        </button>
      </div>

      <div className="content">
        <div className="page-header">
          <h2>Welcome, {user?.name || 'User'}!</h2>
          <p>Your rental hub - Browse, check availability, and chat with us</p>
        </div>

        <div className="dashboard-card">
          <div className="user-info">
            <h3>Your Profile</h3>
            <div className="info-box">
              <p><strong>Name:</strong> {user?.name}</p>
              <p><strong>Email:</strong> {user?.email}</p>
              <p><strong>ID:</strong> {user?.id}</p>
            </div>
          </div>

          <div className="quick-links">
            <h3>Quick Navigation</h3>
            <div className="links-grid">
              <div className="link-card" onClick={() => navigate('/products')}>
                <h4>📦 Browse Products</h4>
                <p>Explore our rental catalog</p>
              </div>
              <div className="link-card" onClick={() => navigate('/availability')}>
                <h4>📅 Check Availability</h4>
                <p>Find available rental dates</p>
              </div>
              <div className="link-card" onClick={() => navigate('/chat')}>
                <h4>🤖 Chat Assistant</h4>
                <p>Ask RentPi AI anything</p>
              </div>
              <div className="link-card" onClick={() => navigate('/categories')}>
                <h4>📊 Trending Categories</h4>
                <p>See what's in season</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;