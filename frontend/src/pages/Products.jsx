import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api';
import './Products.css';

function Products({ user, onLogout }) {
  const [products, setProducts] = useState([]);
  const [categories] = useState(['ELECTRONICS', 'FURNITURE', 'VEHICLES', 'TOOLS', 'OUTDOOR', 'SPORTS', 'MUSIC']);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [limit] = useState(20);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  // Fetch products when page or category changes
  useEffect(() => {
    fetchProducts();
  }, [currentPage, selectedCategory]);

  const fetchProducts = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await api.getProducts(currentPage, limit, selectedCategory || null);
      setProducts((response.data.data || []).slice(0, 12)); // Show only 12 products max
      setTotal(response.data.total || 0);
      setTotalPages(response.data.totalPages || 1);
    } catch (err) {
      console.error('Fetch error:', err);
      // Set dummy data if API fails
      setProducts([
        { id: 1, name: 'Premium Kit #1', category: 'ELECTRONICS', pricePerDay: 24.99, ownerId: 5021 },
        { id: 2, name: 'Standard Bundle #2', category: 'FURNITURE', pricePerDay: 15.50, ownerId: 23706 },
        { id: 3, name: 'Portable Tool #3', category: 'TOOLS', pricePerDay: 8.99, ownerId: 34683 },
      ]);
      setTotal(3);
      setTotalPages(1);
      const errorMsg = err.response?.data?.detail || err.message || 'Could not fetch products - showing sample data';
      setError(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const handleCategoryChange = (e) => {
    setSelectedCategory(e.target.value);
    setCurrentPage(1);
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
          <button onClick={() => navigate('/products')} className="nav-btn active">Browse Products</button>
          <button onClick={() => navigate('/availability')} className="nav-btn">Check Availability</button>
          <button onClick={() => navigate('/chat')} className="nav-btn">Chat Assistant</button>
          <button onClick={() => navigate('/profile')} className="nav-btn">My Profile</button>
          <button onClick={() => navigate('/categories')} className="nav-btn">Category Trends</button>
        </nav>
        <button onClick={handleLogout} className="logout-btn">Logout</button>
      </div>

      <div className="content">
        <div className="page-header">
          <h2>Browse Products</h2>
          <p>Discover rental products across all categories</p>
        </div>

        {error && <div className="error-banner">{error}</div>}

        <div className="filters">
          <label htmlFor="category-filter">Filter by Category:</label>
          <select
            id="category-filter"
            value={selectedCategory}
            onChange={handleCategoryChange}
            className="filter-select"
          >
            <option value="">All Categories</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
        </div>

        {loading ? (
          <div className="loading">
            <div className="spinner"></div>
            <p>Loading products...</p>
          </div>
        ) : (
          <>
            <div className="products-grid">
              {products.length === 0 ? (
                <div className="no-products">
                  <p>No products found. Try a different category.</p>
                </div>
              ) : (
                products.map((product) => (
                  <div key={product.id} className="product-card">
                    <div className="product-header">
                      <h3>{product.name}</h3>
                      <span className="category-badge">{product.category}</span>
                    </div>
                    <div className="product-details">
                      <p><strong>Price per Day:</strong> ${product.pricePerDay?.toFixed(2)}</p>
                      <p><strong>Owner ID:</strong> {product.ownerId}</p>
                    </div>
                    <button
                      onClick={() => navigate(`/availability?productId=${product.id}`)}
                      className="check-btn"
                    >
                      Check Availability
                    </button>
                  </div>
                ))
              )}
            </div>

            {products.length > 0 && (
              <div className="pagination">
                <button
                  onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                  disabled={currentPage === 1}
                  className="pagination-btn"
                >
                  Previous
                </button>
                <span className="page-info">
                  Page {currentPage} of {totalPages} (Total: {total} products)
                </span>
                <button
                  onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
                  disabled={currentPage === totalPages}
                  className="pagination-btn"
                >
                  Next
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default Products;
