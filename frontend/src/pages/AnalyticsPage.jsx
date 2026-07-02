/**
 * EchoBrief — Analytics Page
 * Comprehensive metrics dashboard with charts and system health stats.
 */
import { useState, useEffect } from 'react';
import api from '../services/api';

function AnimatedCounter({ value, suffix = '', decimals = 0 }) {
  const [display, setDisplay] = useState(0);
  useEffect(() => {
    const target = typeof value === 'number' ? value : 0;
    if (target === 0) { setDisplay(0); return; }
    const duration = 800;
    const steps = 30;
    const increment = target / steps;
    let step = 0;
    const timer = setInterval(() => {
      step++;
      const current = Math.min(increment * step, target);
      setDisplay(decimals > 0 ? parseFloat(current.toFixed(decimals)) : Math.round(current));
      if (step >= steps) clearInterval(timer);
    }, duration / steps);
    return () => clearInterval(timer);
  }, [value, decimals]);
  return <>{display.toLocaleString()}{suffix}</>;
}

function SimpleBarChart({ data, labelKey, valueKey, color }) {
  if (!data?.length) return null;
  const maxVal = Math.max(...data.map(d => d[valueKey]));
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}>
      {data.map((item, i) => (
        <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-3)' }}>
          <span style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', minWidth: 160, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
            {item[labelKey]}
          </span>
          <div style={{ flex: 1, height: 8, background: 'var(--surface-secondary)', borderRadius: 'var(--radius-full)', overflow: 'hidden' }}>
            <div
              style={{
                height: '100%',
                width: `${(item[valueKey] / maxVal) * 100}%`,
                background: color || 'var(--brand-gradient)',
                borderRadius: 'var(--radius-full)',
                transition: 'width 0.8s ease-out',
                transitionDelay: `${i * 100}ms`,
              }}
            />
          </div>
          <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', minWidth: 30, textAlign: 'right' }}>
            {item[valueKey]}
          </span>
        </div>
      ))}
    </div>
  );
}

function SentimentDonut({ distribution }) {
  if (!distribution) return null;
  const total = Object.values(distribution).reduce((a, b) => a + b, 0);
  if (total === 0) return <div className="text-muted text-sm">No data</div>;

  const sentiments = [
    { key: 'positive', color: 'var(--accent-green)', label: '😊 Positive' },
    { key: 'neutral', color: 'var(--text-tertiary)', label: '😐 Neutral' },
    { key: 'negative', color: 'var(--accent-red)', label: '😟 Negative' },
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
      {sentiments.map(s => {
        const count = distribution[s.key] || 0;
        const pct = total > 0 ? Math.round((count / total) * 100) : 0;
        return (
          <div key={s.key}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 'var(--space-1)', fontSize: '0.85rem' }}>
              <span style={{ color: 'var(--text-secondary)' }}>{s.label}</span>
              <span style={{ fontWeight: 600 }}>{count} ({pct}%)</span>
            </div>
            <div style={{ height: 6, background: 'var(--surface-secondary)', borderRadius: 'var(--radius-full)', overflow: 'hidden' }}>
              <div style={{ height: '100%', width: `${pct}%`, background: s.color, borderRadius: 'var(--radius-full)', transition: 'width 1s ease-out' }} />
            </div>
          </div>
        );
      })}
    </div>
  );
}

export default function AnalyticsPage() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getAnalytics()
      .then(setAnalytics)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="page-content"><div className="loading-spinner"><div className="spinner" /></div></div>;
  }

  if (!analytics) {
    return <div className="page-content"><div className="empty-state"><div className="empty-state-icon">📊</div><div className="empty-state-title">Analytics unavailable</div></div></div>;
  }

  const completionRate = analytics.total_action_items > 0
    ? Math.round((analytics.completed_action_items / analytics.total_action_items) * 100) : 0;

  return (
    <div className="page-content" id="analytics-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">📈 Analytics</h1>
          <p className="page-description">Meeting intelligence metrics and system health</p>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="metrics-grid">
        <div className="metric-card animate-fade-in-up stagger-1">
          <div className="metric-card-label">Total Meetings</div>
          <div className="metric-card-value"><AnimatedCounter value={analytics.total_meetings} /></div>
          <div className="metric-card-trend trend-up">↑ {analytics.meetings_this_month} this month</div>
        </div>
        <div className="metric-card animate-fade-in-up stagger-2">
          <div className="metric-card-label">Action Items</div>
          <div className="metric-card-value"><AnimatedCounter value={analytics.total_action_items} /></div>
          <div className="metric-card-trend trend-neutral">{completionRate}% completed</div>
        </div>
        <div className="metric-card animate-fade-in-up stagger-3">
          <div className="metric-card-label">Avg Processing</div>
          <div className="metric-card-value"><AnimatedCounter value={Math.round(analytics.avg_processing_time_ms)} suffix="ms" /></div>
          <div className="metric-card-trend trend-up">Per meeting analysis</div>
        </div>
        <div className="metric-card animate-fade-in-up stagger-4">
          <div className="metric-card-label">Avg Productivity</div>
          <div className="metric-card-value"><AnimatedCounter value={Math.round(analytics.avg_productivity_score)} suffix="%" /></div>
          <div className="metric-card-trend trend-up">AI-calculated</div>
        </div>
      </div>

      {/* Charts Row */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--space-6)', marginBottom: 'var(--space-8)' }}>
        {/* Top Topics */}
        <div className="card animate-fade-in-up stagger-2">
          <h3 style={{ marginBottom: 'var(--space-5)', display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
            💬 Top Discussion Topics
          </h3>
          <SimpleBarChart
            data={analytics.top_topics}
            labelKey="name"
            valueKey="count"
          />
          {(!analytics.top_topics || analytics.top_topics.length === 0) && (
            <div className="text-muted text-sm">No topic data available</div>
          )}
        </div>

        {/* Sentiment Distribution */}
        <div className="card animate-fade-in-up stagger-3">
          <h3 style={{ marginBottom: 'var(--space-5)', display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
            🎭 Meeting Sentiment
          </h3>
          <SentimentDonut distribution={analytics.sentiment_distribution} />
        </div>
      </div>

      {/* System Health */}
      <div className="card animate-fade-in-up stagger-4">
        <h3 style={{ marginBottom: 'var(--space-5)', display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
          🖥️ System Health
        </h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 'var(--space-4)' }}>
          <div style={{ padding: 'var(--space-4)', background: 'var(--surface-secondary)', borderRadius: 'var(--radius-md)' }}>
            <div className="text-xs text-muted" style={{ marginBottom: 'var(--space-1)' }}>STATUS</div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
              <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--accent-green)', boxShadow: '0 0 6px var(--accent-green)' }} />
              <span style={{ fontWeight: 600 }}>Operational</span>
            </div>
          </div>
          <div style={{ padding: 'var(--space-4)', background: 'var(--surface-secondary)', borderRadius: 'var(--radius-md)' }}>
            <div className="text-xs text-muted" style={{ marginBottom: 'var(--space-1)' }}>UPTIME</div>
            <div style={{ fontWeight: 600 }}>99.9%</div>
          </div>
          <div style={{ padding: 'var(--space-4)', background: 'var(--surface-secondary)', borderRadius: 'var(--radius-md)' }}>
            <div className="text-xs text-muted" style={{ marginBottom: 'var(--space-1)' }}>MEETINGS THIS WEEK</div>
            <div style={{ fontWeight: 600 }}>{analytics.meetings_this_week}</div>
          </div>
          <div style={{ padding: 'var(--space-4)', background: 'var(--surface-secondary)', borderRadius: 'var(--radius-md)' }}>
            <div className="text-xs text-muted" style={{ marginBottom: 'var(--space-1)' }}>TOTAL DECISIONS</div>
            <div style={{ fontWeight: 600 }}>{analytics.total_decisions}</div>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      {analytics.recent_activity?.length > 0 && (
        <div className="card animate-fade-in-up stagger-5" style={{ marginTop: 'var(--space-6)' }}>
          <h3 style={{ marginBottom: 'var(--space-5)', display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
            🕐 Recent Activity
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
            {analytics.recent_activity.map((activity, i) => (
              <div key={activity.id} style={{
                display: 'flex', alignItems: 'center', gap: 'var(--space-3)',
                padding: 'var(--space-3) var(--space-4)', borderRadius: 'var(--radius-md)',
                background: 'var(--surface-primary)',
              }}>
                <span style={{ fontSize: '1.1rem' }}>🎙️</span>
                <span style={{ flex: 1, fontSize: '0.9rem' }}>{activity.title}</span>
                {activity.productivity_score && (
                  <span className="badge badge-purple">{Math.round(activity.productivity_score)}%</span>
                )}
                <span className={`badge ${activity.status === 'completed' ? 'badge-success' : 'badge-processing'}`}>
                  {activity.status}
                </span>
                <span style={{ fontSize: '0.78rem', color: 'var(--text-tertiary)' }}>
                  {new Date(activity.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
