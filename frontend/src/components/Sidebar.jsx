/**
 * EchoBrief — Sidebar Component
 * Navigation sidebar with icons, active states, user avatar.
 */
import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Sidebar() {
  const { user, logout } = useAuth();

  const navItems = [
    { path: '/', icon: '📊', label: 'Dashboard' },
    { path: '/meetings', icon: '🎙️', label: 'Meetings' },
    { path: '/search', icon: '🔍', label: 'Search' },
    { path: '/analytics', icon: '📈', label: 'Analytics' },
  ];

  const integrationItems = [
    { path: '#', icon: '💬', label: 'Slack' },
    { path: '#', icon: '📅', label: 'Calendar' },
  ];

  const initials = user?.name
    ? user.name.split(' ').map(n => n[0]).join('').toUpperCase()
    : '?';

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <div className="sidebar-logo-icon">🎯</div>
        <span className="sidebar-logo-text">
          <span className="text-brand">Echo</span>Brief
        </span>
      </div>

      <nav className="sidebar-nav">
        <div className="sidebar-section-label">Main</div>
        {navItems.map(item => (
          <NavLink
            key={item.path}
            to={item.path}
            end={item.path === '/'}
            className={({ isActive }) =>
              `sidebar-link ${isActive ? 'active' : ''}`
            }
          >
            <span className="sidebar-link-icon">{item.icon}</span>
            {item.label}
          </NavLink>
        ))}

        <div className="sidebar-section-label">Integrations</div>
        {integrationItems.map(item => (
          <span key={item.label} className="sidebar-link" style={{ opacity: 0.5, cursor: 'default' }}>
            <span className="sidebar-link-icon">{item.icon}</span>
            {item.label}
            <span className="badge badge-neutral" style={{ marginLeft: 'auto', fontSize: '0.65rem' }}>Soon</span>
          </span>
        ))}

        <div style={{ flex: 1 }} />
      </nav>

      <div className="sidebar-user">
        <div className="sidebar-avatar">{initials}</div>
        <div className="sidebar-user-info">
          <div className="sidebar-user-name">{user?.name || 'User'}</div>
          <div className="sidebar-user-email">{user?.email || ''}</div>
        </div>
        <button className="btn btn-ghost" onClick={logout} title="Logout" style={{ fontSize: '1.1rem' }}>
          ⏻
        </button>
      </div>
    </aside>
  );
}
