import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { v4 as uuidv4 } from 'uuid';
import { api } from '../api';
import './Chat.css';

function Chat({ user, onLogout }) {
  const [sessions, setSessions] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [messageInput, setMessageInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionsLoading, setSessionsLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();
  const messagesEndRef = useRef(null);

  // Fetch sessions on mount
  useEffect(() => {
    fetchSessions();
  }, []);

  // Auto scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const fetchSessions = async () => {
    setSessionsLoading(true);
    try {
      const response = await api.getChatSessions();
      setSessions(response.data.sessions || []);
    } catch (err) {
      console.error('Failed to fetch sessions:', err);
      // Silently fail - sessions can be empty initially
      setSessions([]);
    } finally {
      setSessionsLoading(false);
    }
  };

  const loadSession = async (sessionId) => {
    setCurrentSessionId(sessionId);
    setMessages([]);
    setError('');

    try {
      const response = await api.getChatHistory(sessionId);
      setMessages(response.data.messages || []);
    } catch (err) {
      console.error('Failed to load history:', err);
      // Just start empty
      setMessages([]);
    }
  };

  const startNewChat = () => {
    const newSessionId = uuidv4();
    setCurrentSessionId(newSessionId);
    setMessages([]);
    setMessageInput('');
    setError('');
  };

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!messageInput.trim() || !currentSessionId) return;

    setLoading(true);
    setError('');

    try {
      const userMsg = messageInput;
      setMessageInput('');

      // Add user message immediately
      setMessages((prev) => [
        ...prev,
        { role: 'user', content: userMsg, timestamp: new Date().toISOString() },
      ]);

      // Try to send to API
      try {
        const response = await api.sendMessage(currentSessionId, userMsg);
        // Add assistant response
        if (response.data.reply) {
          setMessages((prev) => [
            ...prev,
            { role: 'assistant', content: response.data.reply, timestamp: new Date().toISOString() },
          ]);
        }
      } catch (apiErr) {
        console.error('API error:', apiErr);
        // Add demo response
        setMessages((prev) => [
          ...prev,
          { 
            role: 'assistant', 
            content: 'Demo response - Chat API not available. Try: "What categories are available?"', 
            timestamp: new Date().toISOString() 
          },
        ]);
      }

      // Refresh sessions
      fetchSessions();
    } catch (err) {
      console.error('Error sending message:', err);
    } finally {
      setLoading(false);
    }
  };

  const deleteSession = async (sessionId) => {
    if (!window.confirm('Are you sure you want to delete this session?')) return;

    try {
      await api.deleteChatSession(sessionId);
      setSessions((prev) => prev.filter((s) => s.sessionId !== sessionId));
      if (currentSessionId === sessionId) {
        setCurrentSessionId(null);
        setMessages([]);
      }
    } catch (err) {
      setError('Failed to delete session');
    }
  };

  const handleLogout = () => {
    onLogout();
    navigate('/login');
  };

  const formatTime = (timestamp) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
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
          <button onClick={() => navigate('/chat')} className="nav-btn active">Chat Assistant</button>
          <button onClick={() => navigate('/profile')} className="nav-btn">My Profile</button>
          <button onClick={() => navigate('/categories')} className="nav-btn">Category Trends</button>
        </nav>
        <button onClick={handleLogout} className="logout-btn">Logout</button>
      </div>

      <div className="chat-container">
        <div className="chat-sidebar">
          <div className="sessions-header">
            <h3>Conversations</h3>
            <button onClick={startNewChat} className="new-chat-btn">+ New Chat</button>
          </div>

          {sessionsLoading ? (
            <div className="sessions-loading">Loading...</div>
          ) : (
            <div className="sessions-list">
              {sessions.length === 0 ? (
                <div className="no-sessions">No conversations yet</div>
              ) : (
                sessions.map((session) => (
                  <div
                    key={session.sessionId}
                    className={`session-item ${currentSessionId === session.sessionId ? 'active' : ''}`}
                  >
                    <div className="session-info" onClick={() => loadSession(session.sessionId)}>
                      <div className="session-name">{session.name}</div>
                      <div className="session-time">
                        {new Date(session.lastMessageAt).toLocaleDateString()}
                      </div>
                    </div>
                    <button
                      onClick={() => deleteSession(session.sessionId)}
                      className="delete-session-btn"
                      title="Delete session"
                    >
                      ×
                    </button>
                  </div>
                ))
              )}
            </div>
          )}
        </div>

        <div className="chat-main">
          {!currentSessionId ? (
            <div className="empty-chat">
              <h2>No conversation selected</h2>
              <p>Click "New Chat" or select a conversation from the list</p>
            </div>
          ) : (
            <>
              <div className="chat-messages">
                {messages.length === 0 && (
                  <div className="empty-messages">
                    <p>Start a new conversation by typing a message</p>
                  </div>
                )}
                {messages.map((msg, idx) => (
                  <div key={idx} className={`message message-${msg.role}`}>
                    <div className="message-content">
                      <p>{msg.content}</p>
                      <span className="message-time">{formatTime(msg.timestamp)}</span>
                    </div>
                  </div>
                ))}
                {loading && (
                  <div className="message message-assistant typing">
                    <div className="typing-indicator">
                      <span></span>
                      <span></span>
                      <span></span>
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>

              {error && <div className="error-banner">{error}</div>}

              <form onSubmit={sendMessage} className="chat-input-form">
                <input
                  type="text"
                  value={messageInput}
                  onChange={(e) => setMessageInput(e.target.value)}
                  placeholder="Ask me anything about rentpi..."
                  className="chat-input"
                  disabled={loading}
                />
                <button type="submit" className="send-btn" disabled={loading || !messageInput.trim()}>
                  {loading ? '...' : 'Send'}
                </button>
              </form>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default Chat;
