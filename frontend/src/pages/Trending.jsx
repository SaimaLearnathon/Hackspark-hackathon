import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api';
import './Trending.css';

function todayIso() {
  return new Date().toISOString().slice(0, 10);
}

function Trending({ onLogout }) {
  const [date, setDate] = useState(todayIso());
  const [recommendations, setRecommendations] = useState([]);
  const [peakWindow, setPeakWindow] = useState(null);
  const [surgeDays, setSurgeDays] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchTrending(date);
  }, []);

  const fetchTrending = async (targetDate) => {
    setLoading(true);
    setError('');

    try {
      const month = targetDate.slice(0, 7);
      const [recommendationResponse, peakResponse, surgeResponse] = await Promise.all([
        api.getRecommendations(targetDate, 6),
        api.getPeakWindow(month, month),
        api.getSurgeDays(month),
      ]);

      setRecommendations(recommendationResponse.data.recommendations || []);
      setPeakWindow(peakResponse.data.peakWindow || null);
      setSurgeDays((surgeResponse.data.data || []).filter((day) => day.nextSurgeDate).slice(0, 5));
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not load trending data');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    fetchTrending(date);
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
          <button onClick={() => navigate('/dashboard')} className="nav-btn">Dashboard</button>
          <button onClick={() => navigate('/products')} className="nav-btn">Browse Products</button>
          <button onClick={() => navigate('/availability')} className="nav-btn">Check Availability</button>
          <button onClick={() => navigate('/chat')} className="nav-btn">Chat Assistant</button>
          <button onClick={() => navigate('/profile')} className="nav-btn">My Profile</button>
          <button onClick={() => navigate('/categories')} className="nav-btn">Category Trends</button>
          <button onClick={() => navigate('/trending')} className="nav-btn active">Trending Now</button>
        </nav>
        <button onClick={handleLogout} className="logout-btn">Logout</button>
      </div>

      <div className="content">
        <div className="page-header trend-hero">
          <p className="eyebrow">Seasonal Intelligence</p>
          <h2>What should renters book right now?</h2>
          <p>Recommendations, peak demand, and upcoming surge days from live RentPi analytics.</p>
        </div>

        <form className="trend-controls" onSubmit={handleSubmit}>
          <label htmlFor="trend-date">Recommendation date</label>
          <input id="trend-date" type="date" value={date} onChange={(e) => setDate(e.target.value)} />
          <button type="submit" disabled={loading}>{loading ? 'Loading...' : 'Refresh Trends'}</button>
        </form>

        {error && <div className="error-banner">{typeof error === 'string' ? error : JSON.stringify(error)}</div>}

        {loading ? (
          <div className="trend-grid">
            {[1, 2, 3, 4, 5, 6].map((item) => <div key={item} className="trend-card skeleton-card" />)}
          </div>
        ) : (
          <>
            <section className="trend-section">
              <h3>Recommended Products</h3>
              <div className="trend-grid">
                {recommendations.length === 0 ? (
                  <div className="empty-state">No recommendations found for this date.</div>
                ) : (
                  recommendations.map((item) => (
                    <article key={item.productId} className="trend-card">
                      <span className="category-pill">{item.category || 'UNKNOWN'}</span>
                      <h4>{item.name || `Product #${item.productId}`}</h4>
                      <p>Product ID: {item.productId}</p>
                      <strong>Score {item.score}</strong>
                    </article>
                  ))
                )}
              </div>
            </section>

            <section className="insight-grid">
              <div className="insight-card">
                <h3>Peak Window</h3>
                {peakWindow ? (
                  <p>{peakWindow.from} to {peakWindow.to} with <strong>{peakWindow.totalRentals}</strong> rentals.</p>
                ) : (
                  <p>No peak window available.</p>
                )}
              </div>

              <div className="insight-card">
                <h3>Upcoming Surge Signals</h3>
                {surgeDays.length === 0 ? (
                  <p>No future surge days found for this month.</p>
                ) : (
                  <ul>
                    {surgeDays.map((day) => (
                      <li key={day.date}>{day.date}: next higher day is {day.nextSurgeDate} in {day.daysUntil} days.</li>
                    ))}
                  </ul>
                )}
              </div>
            </section>
          </>
        )}
      </div>
    </div>
  );
}

export default Trending;
