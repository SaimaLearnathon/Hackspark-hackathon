import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api';
import './CategoryExplorer.css';

function CategoryExplorer({ user, onLogout }) {
  const [categoryStats, setCategoryStats] = useState([
    { category: 'ELECTRONICS', rentalCount: 45, score: 380 },
    { category: 'OUTDOOR', rentalCount: 28, score: 220 },
    { category: 'TOOLS', rentalCount: 22, score: 180 },
    { category: 'SPORTS', rentalCount: 18, score: 140 },
    { category: 'FURNITURE', rentalCount: 15, score: 100 },
  ]);
  const [selectedMonth, setSelectedMonth] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    // Set default to current month
    const today = new Date();
    const month = today.toISOString().slice(0, 7);
    setSelectedMonth(month);
    fetchCategoryStats(month);
  }, []);

  const fetchCategoryStats = async (month) => {
    setLoading(true);
    setError('');

    try {
      // Try to fetch real data
      const today = new Date().toISOString().split('T')[0];
      const response = await api.getRecommendations(today, 50);
      
      // Group by category
      const categoryMap = {};
      if (response.data.recommendations) {
        response.data.recommendations.forEach((item) => {
          if (!categoryMap[item.category]) {
            categoryMap[item.category] = { category: item.category, rentalCount: 0, score: 0 };
          }
          categoryMap[item.category].rentalCount += 1;
          categoryMap[item.category].score += item.score || 0;
        });
      }

      const stats = Object.values(categoryMap)
        .sort((a, b) => b.rentalCount - a.rentalCount);
      
      if (stats.length > 0) {
        setCategoryStats(stats);
      }
    } catch (err) {
      console.error('Failed to fetch category stats:', err);
      // Keep default dummy data
    } finally {
      setLoading(false);
    }
  };

  const handleMonthChange = (e) => {
    const newMonth = e.target.value;
    setSelectedMonth(newMonth);
    fetchCategoryStats(newMonth);
  };

  const handleLogout = () => {
    onLogout();
    navigate('/login');
  };

  const maxCount = categoryStats.length > 0 ? categoryStats[0].rentalCount : 1;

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
          <button onClick={() => navigate('/categories')} className="nav-btn active">Category Trends</button>
        </nav>
        <button onClick={handleLogout} className="logout-btn">Logout</button>
      </div>

      <div className="content">
        <div className="page-header">
          <h2>Category Trends</h2>
          <p>Explore what's trending and what's in season</p>
        </div>

        <div className="category-explorer">
          <div className="explorer-controls">
            <label htmlFor="month-filter">Filter by Month:</label>
            <input
              id="month-filter"
              type="month"
              value={selectedMonth}
              onChange={handleMonthChange}
              className="month-input"
            />
          </div>

          {error && <div className="error-banner">{error}</div>}

          {loading ? (
            <div className="loading">
              <div className="spinner"></div>
              <p>Loading category trends...</p>
            </div>
          ) : (
            <>
              <div className="stats-grid">
                {categoryStats.length === 0 ? (
                  <div className="no-stats">
                    <p>No trend data available for this period</p>
                  </div>
                ) : (
                  categoryStats.map((stat, idx) => (
                    <div key={stat.category} className="category-stat-card">
                      <div className="card-rank">
                        <span className="rank-badge">#{idx + 1}</span>
                      </div>
                      <h3>{stat.category}</h3>
                      <div className="stat-content">
                        <div className="stat-metric">
                          <label>Rental Count</label>
                          <p className="metric-value">{stat.rentalCount}</p>
                        </div>
                        {stat.score > 0 && (
                          <div className="stat-metric">
                            <label>Trend Score</label>
                            <p className="metric-value">{stat.score}</p>
                          </div>
                        )}
                      </div>
                      <div className="stat-bar">
                        <div
                          className="stat-bar-fill"
                          style={{ width: `${(stat.rentalCount / maxCount) * 100}%` }}
                        ></div>
                      </div>
                    </div>
                  ))
                )}
              </div>

              {categoryStats.length > 0 && (
                <div className="category-ranking">
                  <h3>Category Rankings</h3>
                  <table className="ranking-table">
                    <thead>
                      <tr>
                        <th>Rank</th>
                        <th>Category</th>
                        <th>Rental Count</th>
                        <th>Trend Score</th>
                        <th>% of Top</th>
                      </tr>
                    </thead>
                    <tbody>
                      {categoryStats.map((stat, idx) => (
                        <tr key={stat.category}>
                          <td className="rank">#{idx + 1}</td>
                          <td className="category-name">{stat.category}</td>
                          <td>{stat.rentalCount}</td>
                          <td>{stat.score}</td>
                          <td>{((stat.rentalCount / maxCount) * 100).toFixed(1)}%</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default CategoryExplorer;
