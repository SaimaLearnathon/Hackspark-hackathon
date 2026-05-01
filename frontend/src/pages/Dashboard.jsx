import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api';
import './Dashboard.css';

function Dashboard({ user, onLogout }) {
  const [status, setStatus] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [peakWindow, setPeakWindow] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    setLoading(true);
    setError('');

    try {
      const today = new Date().toISOString().slice(0, 10);
      const month = today.slice(0, 7);
      const [statusResponse, recommendationResponse, peakResponse] = await Promise.all([
        fetch(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/status`).then((res) => res.json()),
        api.getRecommendations(today, 6),
        api.getPeakWindow(month, month),
      ]);

      setStatus(statusResponse);
      setRecommendations(recommendationResponse.data.recommendations || []);
      setPeakWindow(peakResponse.data.peakWindow || null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not load dashboard analytics');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    onLogout();
    navigate('/login');
  };

  return (
    <div className="main-container">
      <div className="sidebar">
        <div className="sidebar-header">
          <h1 className="brand">rentpi</h1>
        </div>
        <nav className="sidebar-nav">
          <button onClick={() => navigate('/dashboard')} className="nav-btn active">Dashboard</button>
          <button onClick={() => navigate('/products')} className="nav-btn">Browse Products</button>
          <button onClick={() => navigate('/availability')} className="nav-btn">Check Availability</button>
          <button onClick={() => navigate('/chat')} className="nav-btn">Chat Assistant</button>
          <button onClick={() => navigate('/profile')} className="nav-btn">My Profile</button>
          <button onClick={() => navigate('/categories')} className="nav-btn">Category Trends</button>
          <button onClick={() => navigate('/trending')} className="nav-btn">Trending Now</button>
        </nav>
        <button onClick={handleLogout} className="logout-btn">Logout</button>
      </div>

      <div className="content dashboard-content">
        <section className="dashboard-hero">
          <div>
            <p className="eyebrow">RentPi Command Center</p>
            <h2>Welcome, {user?.name || 'renter'}.</h2>
            <p>Browse products, check availability, track trends, and ask the grounded RentPi assistant.</p>
          </div>
          <button onClick={() => navigate('/trending')}>Explore Today&apos;s Picks</button>
        </section>

        {error && <div className="error-banner">{typeof error === 'string' ? error : JSON.stringify(error)}</div>}

        <section className="dashboard-grid">
          <article className="dashboard-panel profile-panel">
            <h3>Your Profile</h3>
            <p><strong>Name:</strong> {user?.name || 'Unknown'}</p>
            <p><strong>Email:</strong> {user?.email || 'Unknown'}</p>
            <p><strong>ID:</strong> {user?.id || 'Unknown'}</p>
            <button onClick={() => navigate('/profile')}>View Rewards</button>
          </article>

          <article className="dashboard-panel">
            <h3>Platform Health</h3>
            {!status ? (
              <p className="muted">Checking services...</p>
            ) : (
              <div className="health-list">
                {Object.entries(status.downstream || {}).map(([service, value]) => (
                  <span key={service} className={value === 'OK' ? 'healthy' : 'unhealthy'}>
                    {service}: {value}
                  </span>
                ))}
              </div>
            )}
          </article>

          <article className="dashboard-panel">
            <h3>This Month&apos;s Peak</h3>
            {peakWindow ? (
              <p>{peakWindow.from} to {peakWindow.to} generated <strong>{peakWindow.totalRentals}</strong> rentals.</p>
            ) : (
              <p className="muted">No peak data yet.</p>
            )}
          </article>
        </section>

        <section className="dashboard-panel">
          <div className="panel-heading">
            <h3>Today&apos;s Seasonal Recommendations</h3>
            <button onClick={() => navigate('/trending')}>Open Trends</button>
          </div>

          {loading ? (
            <div className="mini-grid">
              {[1, 2, 3].map((item) => <div className="mini-card skeleton-card" key={item} />)}
            </div>
          ) : (
            <div className="mini-grid">
              {recommendations.length === 0 ? (
                <p className="muted">No recommendations available.</p>
              ) : (
                recommendations.map((item) => (
                  <div className="mini-card" key={item.productId}>
                    <span>{item.category || 'UNKNOWN'}</span>
                    <h4>{item.name || `Product #${item.productId}`}</h4>
                    <p>Score {item.score}</p>
                  </div>
                ))
              )}
            </div>
          )}
        </section>

        <section className="quick-links">
          <button onClick={() => navigate('/products')}>Browse Products</button>
          <button onClick={() => navigate('/availability')}>Check Availability</button>
          <button onClick={() => navigate('/chat')}>Ask Assistant</button>
          <button onClick={() => navigate('/categories')}>Category Trends</button>
        </section>
      </div>
    </div>
  );
}

export default Dashboard;
