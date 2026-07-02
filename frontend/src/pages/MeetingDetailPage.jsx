/**
 * EchoBrief — Meeting Detail Page
 * Tabbed view: Transcript, Summary, Action Items, Decisions, Risks, Topics
 * Speaker-diarized transcript with sentiment indicators and productivity gauge.
 */
import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../services/api';

const SPEAKER_COLORS = [
  'var(--speaker-1)', 'var(--speaker-2)', 'var(--speaker-3)',
  'var(--speaker-4)', 'var(--speaker-5)', 'var(--speaker-6)',
];

function formatTimestamp(seconds) {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}:${s.toString().padStart(2, '0')}`;
}

function formatDate(dateStr) {
  return new Date(dateStr).toLocaleDateString('en-US', {
    weekday: 'long', year: 'numeric', month: 'long', day: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
}

function ProductivityGauge({ score }) {
  const normalizedScore = Math.min(Math.max(score || 0, 0), 100);
  const circumference = 2 * Math.PI * 52;
  const dashOffset = circumference - (normalizedScore / 100) * circumference;
  const color = normalizedScore >= 75 ? 'var(--accent-green)' : normalizedScore >= 50 ? 'var(--accent-yellow)' : 'var(--accent-red)';

  return (
    <div className="score-gauge">
      <svg width="120" height="120" viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="52" fill="none" stroke="var(--border-subtle)" strokeWidth="6" />
        <circle cx="60" cy="60" r="52" fill="none" stroke={color} strokeWidth="6"
          strokeDasharray={circumference} strokeDashoffset={dashOffset}
          strokeLinecap="round" transform="rotate(-90 60 60)"
          style={{ transition: 'stroke-dashoffset 1s ease-out' }}
        />
      </svg>
      <div style={{ position: 'absolute', textAlign: 'center' }}>
        <div className="score-gauge-value" style={{ color }}>{Math.round(normalizedScore)}</div>
        <div className="score-gauge-label">Score</div>
      </div>
    </div>
  );
}

function TranscriptView({ transcripts, speakerColorMap }) {
  if (!transcripts?.length) {
    return <div className="empty-state"><div className="empty-state-icon">📝</div><div className="empty-state-title">No transcript available</div></div>;
  }
  return (
    <div className="transcript-viewer">
      {transcripts.map((seg, i) => (
        <div key={seg.id || i} className="transcript-segment animate-fade-in" style={{ animationDelay: `${Math.min(i * 20, 500)}ms` }}>
          <span className="transcript-timestamp">{formatTimestamp(seg.start_time)}</span>
          <div className={`transcript-sentiment-dot sentiment-${seg.sentiment || 'neutral'}`} />
          <span className="transcript-speaker" style={{ color: speakerColorMap[seg.speaker] || 'var(--text-secondary)' }}>
            {seg.speaker}
          </span>
          <span className="transcript-text">{seg.text}</span>
        </div>
      ))}
    </div>
  );
}

function SummaryView({ meeting }) {
  return (
    <div className="animate-fade-in">
      <div style={{ display: 'flex', gap: 'var(--space-8)', marginBottom: 'var(--space-6)', flexWrap: 'wrap' }}>
        <div style={{ flex: 1, minWidth: 300 }}>
          <h3 style={{ marginBottom: 'var(--space-4)', display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
            📝 Quick Summary
          </h3>
          <div className="card" style={{ marginBottom: 'var(--space-4)' }}>
            <p style={{ color: 'var(--text-secondary)', lineHeight: 1.7, fontSize: '0.95rem' }}>
              {meeting.summary_short || 'No summary available'}
            </p>
          </div>

          <h3 style={{ marginBottom: 'var(--space-4)', display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
            📖 Detailed Summary
          </h3>
          <div className="card">
            {(meeting.summary_detailed || 'No detailed summary available').split('\n\n').map((para, i) => (
              <p key={i} style={{ color: 'var(--text-secondary)', lineHeight: 1.7, fontSize: '0.9rem', marginBottom: i < (meeting.summary_detailed || '').split('\n\n').length - 1 ? 'var(--space-4)' : 0 }}>
                {para}
              </p>
            ))}
          </div>
        </div>

        <div style={{ width: 200, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 'var(--space-4)' }}>
          <h3>🎯 Productivity</h3>
          <ProductivityGauge score={meeting.productivity_score} />
          <div style={{ textAlign: 'center' }}>
            <div className="text-sm text-muted">Sentiment</div>
            <span className={`badge ${meeting.sentiment_overall === 'positive' ? 'badge-success' : meeting.sentiment_overall === 'negative' ? 'badge-danger' : 'badge-neutral'}`} style={{ marginTop: 4 }}>
              {meeting.sentiment_overall === 'positive' ? '😊' : meeting.sentiment_overall === 'negative' ? '😟' : '😐'} {meeting.sentiment_overall || 'N/A'}
            </span>
          </div>
          <div style={{ textAlign: 'center', marginTop: 'var(--space-2)' }}>
            <div className="text-sm text-muted">Duration</div>
            <div style={{ fontWeight: 600 }}>{meeting.duration_minutes}m</div>
          </div>
          <div style={{ textAlign: 'center' }}>
            <div className="text-sm text-muted">Participants</div>
            <div style={{ fontWeight: 600 }}>{meeting.participant_count}</div>
          </div>
        </div>
      </div>
    </div>
  );
}

function ActionItemsView({ actionItems, meetingId }) {
  const [items, setItems] = useState(actionItems || []);

  const toggleItem = async (item) => {
    const newStatus = item.status === 'completed' ? 'pending' : 'completed';
    try {
      const updated = await api.updateActionItem(meetingId, item.id, { status: newStatus });
      setItems(prev => prev.map(i => i.id === item.id ? { ...i, status: updated.status } : i));
    } catch (e) {
      console.error('Failed to update action item:', e);
    }
  };

  const priorityColors = {
    critical: 'var(--accent-red)',
    high: 'var(--accent-orange)',
    medium: 'var(--accent-yellow)',
    low: 'var(--accent-green)',
  };

  if (!items?.length) {
    return <div className="empty-state"><div className="empty-state-icon">✅</div><div className="empty-state-title">No action items</div></div>;
  }

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}>
      {items.map((item, i) => (
        <div key={item.id} className="action-item" style={{ animationDelay: `${i * 50}ms` }}>
          <div
            className={`action-item-checkbox ${item.status === 'completed' ? 'checked' : ''}`}
            onClick={() => toggleItem(item)}
          >
            {item.status === 'completed' && '✓'}
          </div>
          <div className="action-item-content">
            <div className={`action-item-task ${item.status === 'completed' ? 'completed' : ''}`}>
              {item.task}
            </div>
            <div className="action-item-meta">
              {item.owner && <span>👤 {item.owner}</span>}
              {item.deadline && <span>📅 {item.deadline}</span>}
              <span className="badge" style={{
                background: `${priorityColors[item.priority]}15`,
                color: priorityColors[item.priority],
              }}>
                {item.priority}
              </span>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

function DecisionsView({ decisions }) {
  if (!decisions?.length) {
    return <div className="empty-state"><div className="empty-state-icon">⚡</div><div className="empty-state-title">No decisions recorded</div></div>;
  }
  const categoryColors = {
    technical: 'var(--accent-blue)',
    business: 'var(--accent-green)',
    process: 'var(--accent-purple)',
  };
  return (
    <div className="animate-fade-in">
      {decisions.map((d, i) => (
        <div key={d.id} className="decision-card" style={{ borderLeftColor: categoryColors[d.category] || 'var(--brand-primary)' }}>
          <div className="decision-content">{d.content}</div>
          <div className="decision-meta">
            {d.made_by && <span>👤 {d.made_by}</span>}
            {d.category && <span className="badge badge-info">{d.category}</span>}
          </div>
          {d.context && <div style={{ fontSize: '0.82rem', color: 'var(--text-tertiary)', marginTop: 'var(--space-2)' }}>💡 {d.context}</div>}
        </div>
      ))}
    </div>
  );
}

function RisksView({ risks }) {
  if (!risks?.length) {
    return <div className="empty-state"><div className="empty-state-icon">🛡️</div><div className="empty-state-title">No risks identified</div></div>;
  }
  const severityBadge = {
    critical: 'badge-danger',
    high: 'badge-warning',
    medium: 'badge-info',
    low: 'badge-neutral',
  };
  return (
    <div className="animate-fade-in">
      {risks.map((r, i) => (
        <div key={r.id} className="risk-card">
          <div className="risk-header">
            <span className="risk-content">{r.content}</span>
            <span className={`badge ${severityBadge[r.severity] || 'badge-neutral'}`}>{r.severity}</span>
          </div>
          {r.mitigation && (
            <div className="risk-mitigation">
              <strong>Mitigation:</strong> {r.mitigation}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

function TopicsView({ topics }) {
  if (!topics?.length) {
    return <div className="empty-state"><div className="empty-state-icon">💬</div><div className="empty-state-title">No topics extracted</div></div>;
  }
  return (
    <div className="animate-fade-in">
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-3)', marginBottom: 'var(--space-6)' }}>
        {topics.map((t, i) => (
          <div key={t.id} className="topic-pill">
            <span>{t.name}</span>
            {t.duration_percentage && <span className="topic-percentage">{Math.round(t.duration_percentage)}%</span>}
          </div>
        ))}
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}>
        {topics.map(t => (
          <div key={t.id} className="card" style={{ padding: 'var(--space-4)' }}>
            <div style={{ fontWeight: 600, marginBottom: 'var(--space-1)' }}>{t.name}</div>
            {t.summary && <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>{t.summary}</div>}
            {t.duration_percentage && (
              <div style={{ marginTop: 'var(--space-2)' }}>
                <div style={{ height: 4, background: 'var(--surface-secondary)', borderRadius: 'var(--radius-full)', overflow: 'hidden' }}>
                  <div style={{ height: '100%', width: `${Math.min(t.duration_percentage, 100)}%`, background: 'var(--brand-gradient)', borderRadius: 'var(--radius-full)', transition: 'width 0.8s ease-out' }} />
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}


export default function MeetingDetailPage() {
  const { id } = useParams();
  const [meeting, setMeeting] = useState(null);
  const [activeTab, setActiveTab] = useState('summary');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getMeeting(id)
      .then(setMeeting)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return <div className="page-content"><div className="loading-spinner"><div className="spinner" /></div></div>;
  }

  if (!meeting) {
    return <div className="page-content"><div className="empty-state"><div className="empty-state-icon">🔍</div><div className="empty-state-title">Meeting not found</div></div></div>;
  }

  // Build speaker color map
  const speakers = [...new Set(meeting.transcripts?.map(t => t.speaker) || [])];
  const speakerColorMap = {};
  speakers.forEach((s, i) => { speakerColorMap[s] = SPEAKER_COLORS[i % SPEAKER_COLORS.length]; });

  const tabs = [
    { key: 'summary', label: '📝 Summary', count: null },
    { key: 'transcript', label: '🎙️ Transcript', count: meeting.transcripts?.length },
    { key: 'actions', label: '✅ Actions', count: meeting.action_items?.length },
    { key: 'decisions', label: '⚡ Decisions', count: meeting.decisions?.length },
    { key: 'risks', label: '⚠️ Risks', count: meeting.risks?.length },
    { key: 'topics', label: '💬 Topics', count: meeting.topics?.length },
  ];

  return (
    <div className="page-content" id="meeting-detail-page">
      {/* Breadcrumb */}
      <div style={{ marginBottom: 'var(--space-4)', fontSize: '0.85rem' }}>
        <Link to="/" style={{ color: 'var(--text-tertiary)' }}>Dashboard</Link>
        <span style={{ color: 'var(--text-muted)', margin: '0 8px' }}>/</span>
        <Link to="/" style={{ color: 'var(--text-tertiary)' }}>Meetings</Link>
        <span style={{ color: 'var(--text-muted)', margin: '0 8px' }}>/</span>
        <span style={{ color: 'var(--text-secondary)' }}>{meeting.title}</span>
      </div>

      {/* Header */}
      <div className="page-header" style={{ marginBottom: 'var(--space-4)' }}>
        <div>
          <h1 className="page-title">{meeting.title}</h1>
          <p className="page-description">
            {formatDate(meeting.date)} · {meeting.duration_minutes} minutes · {meeting.participant_count} participants
          </p>
        </div>
        <div style={{ display: 'flex', gap: 'var(--space-2)' }}>
          <button className="btn btn-secondary btn-sm" onClick={() => api.postToSlack(meeting.id).then(() => alert('Summary posted to Slack!')).catch(alert)}>
            💬 Share to Slack
          </button>
        </div>
      </div>

      {/* Speaker Legend */}
      <div style={{ display: 'flex', gap: 'var(--space-4)', marginBottom: 'var(--space-6)', flexWrap: 'wrap' }}>
        {speakers.map((speaker, i) => (
          <div key={speaker} style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)', fontSize: '0.8rem' }}>
            <div style={{ width: 10, height: 10, borderRadius: '50%', background: speakerColorMap[speaker] }} />
            <span style={{ color: 'var(--text-secondary)' }}>{speaker}</span>
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div className="tabs">
        {tabs.map(tab => (
          <button
            key={tab.key}
            className={`tab ${activeTab === tab.key ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.key)}
            id={`tab-${tab.key}`}
          >
            {tab.label}
            {tab.count != null && <span className="tab-count">{tab.count}</span>}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === 'summary' && <SummaryView meeting={meeting} />}
      {activeTab === 'transcript' && <TranscriptView transcripts={meeting.transcripts} speakerColorMap={speakerColorMap} />}
      {activeTab === 'actions' && <ActionItemsView actionItems={meeting.action_items} meetingId={meeting.id} />}
      {activeTab === 'decisions' && <DecisionsView decisions={meeting.decisions} />}
      {activeTab === 'risks' && <RisksView risks={meeting.risks} />}
      {activeTab === 'topics' && <TopicsView topics={meeting.topics} />}
    </div>
  );
}
