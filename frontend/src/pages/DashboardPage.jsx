/**
 * EchoBrief — Dashboard Page
 * Metrics cards (animated counters), recent meetings list, quick actions.
 */
import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';

function AnimatedCounter({ value, suffix = '' }) {
  const [display, setDisplay] = useState(0);
  useEffect(() => {
    const target = typeof value === 'number' ? value : 0;
    if (target === 0) { setDisplay(0); return; }
    const duration = 800;
    const steps = 30;
    const increment = target / steps;
    let current = 0;
    let step = 0;
    const timer = setInterval(() => {
      step++;
      current = Math.min(Math.round(increment * step), target);
      setDisplay(current);
      if (step >= steps) clearInterval(timer);
    }, duration / steps);
    return () => clearInterval(timer);
  }, [value]);
  return <>{display.toLocaleString()}{suffix}</>;
}

function formatDate(dateStr) {
  const d = new Date(dateStr);
  const now = new Date();
  const diff = (now - d) / 1000 / 60 / 60;
  if (diff < 1) return `${Math.round(diff * 60)}m ago`;
  if (diff < 24) return `${Math.round(diff)}h ago`;
  if (diff < 48) return 'Yesterday';
  if (diff < 168) return `${Math.round(diff / 24)}d ago`;
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
}

function formatDuration(minutes) {
  if (minutes < 60) return `${minutes}m`;
  return `${Math.floor(minutes / 60)}h ${minutes % 60}m`;
}

function getSentimentBadge(sentiment) {
  if (!sentiment) return null;
  const map = {
    positive: { cls: 'badge-success', label: '😊 Positive' },
    neutral: { cls: 'badge-neutral', label: '😐 Neutral' },
    negative: { cls: 'badge-danger', label: '😟 Negative' },
  };
  const s = map[sentiment] || map.neutral;
  return <span className={`badge ${s.cls}`}>{s.label}</span>;
}

export default function DashboardPage() {
  const [meetings, setMeetings] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.getMeetings(), api.getAnalytics()])
      .then(([meetingsData, analyticsData]) => {
        setMeetings(meetingsData);
        setAnalytics(analyticsData);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="page-content">
        <div className="loading-spinner"><div className="spinner" /></div>
      </div>
    );
  }

  return (
    <div className="page-content" id="dashboard-page">
      {/* Page Header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">Dashboard</h1>
          <p className="page-description">Your meeting intelligence at a glance</p>
        </div>
      </div>

      {/* Metrics Grid */}
      <div className="metrics-grid">
        <div className="metric-card animate-fade-in-up stagger-1">
          <div className="metric-card-header">
            <div className="metric-card-icon" style={{ background: 'var(--accent-purple-bg)', color: 'var(--accent-purple)' }}>🎙️</div>
          </div>
          <div className="metric-card-label">Total Meetings</div>
          <div className="metric-card-value">
            <AnimatedCounter value={analytics?.total_meetings || 0} />
          </div>
          <div className="metric-card-trend trend-up">
            ↑ {analytics?.meetings_this_week || 0} this week
          </div>
        </div>

        <div className="metric-card animate-fade-in-up stagger-2">
          <div className="metric-card-header">
            <div className="metric-card-icon" style={{ background: 'var(--accent-blue-bg)', color: 'var(--accent-blue)' }}>✅</div>
          </div>
          <div className="metric-card-label">Action Items</div>
          <div className="metric-card-value">
            <AnimatedCounter value={analytics?.total_action_items || 0} />
          </div>
          <div className="metric-card-trend trend-neutral">
            {analytics?.completed_action_items || 0} completed
          </div>
        </div>

        <div className="metric-card animate-fade-in-up stagger-3">
          <div className="metric-card-header">
            <div className="metric-card-icon" style={{ background: 'var(--accent-green-bg)', color: 'var(--accent-green)' }}>⚡</div>
          </div>
          <div className="metric-card-label">Decisions Made</div>
          <div className="metric-card-value">
            <AnimatedCounter value={analytics?.total_decisions || 0} />
          </div>
          <div className="metric-card-trend trend-up">
            Across all meetings
          </div>
        </div>

        <div className="metric-card animate-fade-in-up stagger-4">
          <div className="metric-card-header">
            <div className="metric-card-icon" style={{ background: 'var(--accent-yellow-bg)', color: 'var(--accent-yellow)' }}>📊</div>
          </div>
          <div className="metric-card-label">Avg Productivity</div>
          <div className="metric-card-value">
            <AnimatedCounter value={Math.round(analytics?.avg_productivity_score || 0)} suffix="%" />
          </div>
          <div className="metric-card-trend trend-up">
            AI-calculated score
          </div>
        </div>
      </div>

      {/* Recent Meetings */}
      <div className="section-header">
        <h2 className="section-title">📋 Recent Meetings</h2>
        <Link to="/meetings" className="btn btn-secondary btn-sm">View All →</Link>
      </div>

      <div className="meeting-list">
        {meetings.slice(0, 8).map((meeting, i) => (
          <Link
            key={meeting.id}
            to={`/meetings/${meeting.id}`}
            className={`meeting-card animate-fade-in-up stagger-${Math.min(i + 1, 5)}`}
            id={`meeting-card-${meeting.id}`}
          >
            <div className="meeting-card-icon">🎙️</div>
            <div className="meeting-card-content">
              <div className="meeting-card-title">{meeting.title}</div>
              <div className="meeting-card-meta">
                <span className="meeting-card-meta-item">🕐 {formatDate(meeting.date)}</span>
                <span className="meeting-card-meta-item">⏱️ {formatDuration(meeting.duration_minutes)}</span>
                <span className="meeting-card-meta-item">👥 {meeting.participant_count}</span>
                {meeting.action_item_count > 0 && (
                  <span className="meeting-card-meta-item">✅ {meeting.action_item_count} items</span>
                )}
              </div>
            </div>
            <div className="meeting-card-badges">
              {meeting.productivity_score && (
                <span className="badge badge-purple">{Math.round(meeting.productivity_score)}%</span>
              )}
              {getSentimentBadge(meeting.sentiment_overall)}
              <span className={`badge ${meeting.status === 'completed' ? 'badge-success' : 'badge-processing'}`}>
                {meeting.status}
              </span>
            </div>
          </Link>
        ))}
      </div>

      {meetings.length === 0 && (
        <div className="empty-state">
          <div className="empty-state-icon">🎙️</div>
          <div className="empty-state-title">No meetings yet</div>
          <div className="empty-state-text">
            Upload a meeting recording or check back after the database is seeded.
          </div>
        </div>
      )}
    </div>
  );
}
