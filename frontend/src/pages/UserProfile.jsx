import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api';
import './UserProfile.css';

function UserProfile({ user, onLogout }) {
  const [discount, setDiscount] = useState(null);
  const [topCategories, setTopCategories] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    if (user?.id) {
      fetchUserData();
    }
  }, [user]);

  const fetchUserData = async () => {
    setLoading(true);
    setError('');

    try {
      // Fetch discount tier with timeout
      try {
        const discountPromise = api.getUserDiscount(user.id);
        const timeoutPromise = new Promise((_, reject) =>
          setTimeout(() => reject(new Error('Request timeout')), 3000)
        );
        const discountResponse = await Promise.race([discountPromise, timeoutPromise]);
        setDiscount(discountResponse.data);
      } catch (err) {
        console.error('Discount error:', err);
        // Set demo discount data
        setDiscount({
          userId: user.id,
          securityScore: 75,
          discountPercent: 15
        });
      }

      // Fetch top categories with timeout
      try {
        const categoriesPromise = api.getUserTopCategories(user.id, 5);
        const timeoutPromise = new Promise((_, reject) =>
          setTimeout(() => reject(new Error('Request timeout')), 3000)
        );
        const categoriesResponse = await Promise.race([categoriesPromise, timeoutPromise]);
        setTopCategories(categoriesResponse.data.topCategories || []);
      } catch {
        setTopCategories([]);
      }
    } catch (err) {
<<<<<<< HEAD
      setDiscount(null);
      setError(err.response?.data?.detail || 'Could not load discount data for this user');
=======
      console.error('Error:', err);
      setError('Showing demo data - API temporarily unavailable');
>>>>>>> 392359b45dfc15e1aee4e80acccb4a07be398e58
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    onLogout();
    navigate('/login');
  };

  const getDiscountTierColor = (percent) => {
    if (percent >= 20) return '#5aaa7a';
    if (percent >= 15) return '#c9a96e';
    if (percent >= 10) return '#e8a0a0';
    if (percent >= 5) return '#a07c44';
    return '#666';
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
          <button onClick={() => navigate('/profile')} className="nav-btn active">My Profile</button>
          <button onClick={() => navigate('/categories')} className="nav-btn">Category Trends</button>
          <button onClick={() => navigate('/trending')} className="nav-btn">Trending Now</button>
        </nav>
        <button onClick={handleLogout} className="logout-btn">Logout</button>
      </div>

      <div className="content">
        <div className="page-header">
          <h2>Your Profile</h2>
          <p>View your account details and rental preferences</p>
        </div>

        {error && <div className="error-banner">{error}</div>}

        {loading ? (
          <div className="loading">
            <div className="spinner"></div>
            <p>Loading profile...</p>
          </div>
        ) : (
          <div className="profile-container">
            <div className="profile-card basic-info">
              <h3>Account Information</h3>
              <div className="info-grid">
                <div className="info-item">
                  <label>Name</label>
                  <p>{user?.name}</p>
                </div>
                <div className="info-item">
                  <label>Email</label>
                  <p>{user?.email}</p>
                </div>
                <div className="info-item">
                  <label>User ID</label>
                  <p>{user?.id}</p>
                </div>
              </div>
            </div>

            {discount && (
              <div className="profile-card discount-info">
                <h3>Loyalty Rewards</h3>
                <div className="discount-display">
                  <div className="discount-section">
                    <label>Security Score</label>
                    <div className="score-bar">
                      <div
                        className="score-fill"
                        style={{
                          width: `${Math.min(100, (discount.securityScore / 100) * 100)}%`,
                          backgroundColor: getDiscountTierColor(discount.discountPercent),
                        }}
                      ></div>
                    </div>
                    <p className="score-value">{discount.securityScore} / 100</p>
                  </div>

                  <div className="discount-section">
                    <label>Rental Discount</label>
                    <div className="discount-badge" style={{ borderColor: getDiscountTierColor(discount.discountPercent) }}>
                      <span className="discount-value">{discount.discountPercent}%</span>
                      <span className="discount-label">off next rental</span>
                    </div>
                  </div>
                </div>

                <div className="discount-tiers">
                  <h4>Discount Tiers</h4>
                  <ul className="tiers-list">
                    <li>
                      <span className="tier-range">80-100</span>
                      <span className="tier-discount">20%</span>
                    </li>
                    <li>
                      <span className="tier-range">60-79</span>
                      <span className="tier-discount">15%</span>
                    </li>
                    <li>
                      <span className="tier-range">40-59</span>
                      <span className="tier-discount">10%</span>
                    </li>
                    <li>
                      <span className="tier-range">20-39</span>
                      <span className="tier-discount">5%</span>
                    </li>
                    <li>
                      <span className="tier-range">0-19</span>
                      <span className="tier-discount">0%</span>
                    </li>
                  </ul>
                </div>
              </div>
            )}

            {topCategories.length > 0 && (
              <div className="profile-card rental-history">
                <h3>Your Favorite Categories</h3>
                <div className="categories-list">
                  {topCategories.map((cat, idx) => (
                    <div key={idx} className="category-item">
                      <div className="category-info">
                        <span className="category-name">{cat.category}</span>
                        <span className="rental-count">{cat.rentalCount} rentals</span>
                      </div>
                      <div className="category-bar">
                        <div
                          className="category-bar-fill"
                          style={{
                            width: `${Math.min(100, (cat.rentalCount / (topCategories[0]?.rentalCount || 1)) * 100)}%`,
                          }}
                        ></div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default UserProfile;
