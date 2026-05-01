import React from 'react';
import './Dashboard.css';

function Dashboard({ user, onLogout }) {
  return (
    <div className="dashboard-container">
      <div className="dashboard-card">
        <div className="dashboard-header">
          <h1 className="brand">rentpi</h1>
          <button onClick={onLogout} className="logout-btn">Logout</button>
        </div>

        <div className="user-info">
          <h2>Welcome, {user?.name}!</h2>
          <div className="info-box">
            <p><strong>Name:</strong> {user?.name}</p>
            <p><strong>Email:</strong> {user?.email}</p>
            <p><strong>ID:</strong> {user?.id}</p>
          </div>
        </div>

        <div className="dashboard-content">
          <p>You are now logged in to rentpi.</p>
          <p>More features coming soon...</p>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
