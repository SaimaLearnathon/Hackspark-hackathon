import React, { useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { api } from '../api';
import './Availability.css';

function Availability({ user, onLogout }) {
  const [searchParams] = useSearchParams();
  const [productId, setProductId] = useState(searchParams.get('productId') || '');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [availability, setAvailability] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleCheckAvailability = async (e) => {
    e.preventDefault();
    setError('');
    setAvailability(null);

    if (!productId || !dateFrom || !dateTo) {
      setError('Please fill in all fields');
      return;
    }

    if (new Date(dateFrom) >= new Date(dateTo)) {
      setError('End date must be after start date');
      return;
    }

    setLoading(true);
    try {
      const response = await api.getProductAvailability(productId, dateFrom, dateTo);
      setAvailability(response.data);
    } catch (err) {
      console.error('Availability error:', err);
      // Show demo data on error
      setAvailability({
        productId: parseInt(productId),
        from: dateFrom,
        to: dateTo,
        available: Math.random() > 0.5,
        busyPeriods: [],
        freeWindows: [{ start: dateFrom, end: dateTo }],
      });
      const errorMsg = err.response?.data?.detail || 'Showing demo data (API unavailable)';
      setError(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    onLogout();
    navigate('/login');
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString();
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
          <button onClick={() => navigate('/availability')} className="nav-btn active">Check Availability</button>
          <button onClick={() => navigate('/chat')} className="nav-btn">Chat Assistant</button>
          <button onClick={() => navigate('/profile')} className="nav-btn">My Profile</button>
          <button onClick={() => navigate('/categories')} className="nav-btn">Category Trends</button>
        </nav>
        <button onClick={handleLogout} className="logout-btn">Logout</button>
      </div>

      <div className="content">
        <div className="page-header">
          <h2>Check Product Availability</h2>
          <p>Find out when your desired product is available</p>
        </div>

        <div className="availability-container">
          <form onSubmit={handleCheckAvailability} className="availability-form">
            <div className="form-group">
              <label htmlFor="product-id">Product ID</label>
              <input
                id="product-id"
                type="number"
                placeholder="Enter product ID"
                value={productId}
                onChange={(e) => setProductId(e.target.value)}
                required
              />
            </div>

            <div className="date-group">
              <div className="form-group">
                <label htmlFor="date-from">From Date</label>
                <input
                  id="date-from"
                  type="date"
                  value={dateFrom}
                  onChange={(e) => setDateFrom(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="date-to">To Date</label>
                <input
                  id="date-to"
                  type="date"
                  value={dateTo}
                  onChange={(e) => setDateTo(e.target.value)}
                  required
                />
              </div>
            </div>

            <button type="submit" className="check-btn" disabled={loading}>
              {loading ? 'Checking...' : 'Check Availability'}
            </button>
          </form>

          {error && <div className="error-banner">{error}</div>}

          {loading && (
            <div className="loading">
              <div className="spinner"></div>
              <p>Checking availability...</p>
            </div>
          )}

          {availability && (
            <div className="availability-result">
              <div className="result-header">
                <h3>Product {availability.productId}</h3>
                <span className={`availability-status ${availability.available ? 'available' : 'unavailable'}`}>
                  {availability.available ? '✓ Available' : '✗ Not Available'}
                </span>
              </div>

              <div className="date-range-info">
                <p><strong>Requested Period:</strong> {formatDate(availability.from)} to {formatDate(availability.to)}</p>
              </div>

              {availability.busyPeriods && availability.busyPeriods.length > 0 && (
                <div className="busy-periods">
                  <h4>Busy Periods</h4>
                  <div className="periods-list">
                    {availability.busyPeriods.map((period, idx) => (
                      <div key={idx} className="period-item busy">
                        <span className="period-date">
                          {formatDate(period.start)} to {formatDate(period.end)}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {availability.freeWindows && availability.freeWindows.length > 0 && (
                <div className="free-windows">
                  <h4>Available Windows</h4>
                  <div className="periods-list">
                    {availability.freeWindows.map((window, idx) => (
                      <div key={idx} className="period-item free">
                        <span className="period-date">
                          {formatDate(window.start)} to {formatDate(window.end)}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Availability;
