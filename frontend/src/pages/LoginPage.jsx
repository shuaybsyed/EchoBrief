/**
 * EchoBrief — Login Page
 * Sleek auth page with glassmorphism card, gradient background, demo credentials.
 */
import { useState } from 'react';
import { useAuth } from '../context/AuthContext';

export default function LoginPage() {
  const { login, register } = useAuth();
  const [isRegister, setIsRegister] = useState(false);
  const [email, setEmail] = useState('');
  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (isRegister) {
        await register(email, name, password);
      } else {
        await login(email, password);
      }
    } catch (err) {
      setError(err.message || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = () => {
    setEmail('demo@echobrief.ai');
    setPassword('demo123');
    setIsRegister(false);
  };

  return (
    <div className="login-page" id="login-page">
      <div className="login-bg-gradient login-bg-gradient-1" />
      <div className="login-bg-gradient login-bg-gradient-2" />

      <div className="login-card">
        <div className="login-logo">
          <div className="login-logo-icon">🎯</div>
          <span className="login-logo-text">
            <span className="text-brand">Echo</span>Brief
          </span>
        </div>

        <p className="login-subtitle">
          {isRegister
            ? 'Create your account to get started'
            : 'Transform meetings into actionable intelligence'}
        </p>

        {error && <div className="login-error">{error}</div>}

        <form onSubmit={handleSubmit}>
          {isRegister && (
            <div className="form-group">
              <label className="form-label" htmlFor="register-name">Full Name</label>
              <input
                id="register-name"
                className="form-input"
                type="text"
                placeholder="Alex Demo"
                value={name}
                onChange={e => setName(e.target.value)}
                required
              />
            </div>
          )}

          <div className="form-group">
            <label className="form-label" htmlFor="login-email">Email</label>
            <input
              id="login-email"
              className="form-input"
              type="email"
              placeholder="you@company.com"
              value={email}
              onChange={e => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="login-password">Password</label>
            <input
              id="login-password"
              className="form-input"
              type="password"
              placeholder="••••••••"
              value={password}
              onChange={e => setPassword(e.target.value)}
              required
              minLength={6}
            />
          </div>

          <button
            type="submit"
            className="btn btn-primary login-btn"
            disabled={loading}
            id="login-submit"
          >
            {loading ? '⏳ Please wait...' : isRegister ? '🚀 Create Account' : '🔓 Sign In'}
          </button>
        </form>

        <div className="login-toggle">
          {isRegister ? 'Already have an account?' : "Don't have an account?"}{' '}
          <button onClick={() => { setIsRegister(!isRegister); setError(''); }}>
            {isRegister ? 'Sign in' : 'Sign up'}
          </button>
        </div>

        <div className="login-demo-hint">
          <p>Demo credentials — <button onClick={fillDemo} style={{ color: 'var(--brand-primary)', cursor: 'pointer', background: 'none', border: 'none', textDecoration: 'underline' }}>click to fill</button></p>
          <p style={{ marginTop: '4px' }}>
            <code>demo@echobrief.ai</code> / <code>demo123</code>
          </p>
        </div>
      </div>
    </div>
  );
}
