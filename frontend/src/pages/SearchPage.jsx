/**
 * EchoBrief — Search Page
 * Full semantic search with highlighted results and meeting context cards.
 */
import { useState, useEffect } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import api from '../services/api';

export default function SearchPage() {
  const [searchParams] = useSearchParams();
  const initialQuery = searchParams.get('q') || '';
  const [query, setQuery] = useState(initialQuery);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [searchTime, setSearchTime] = useState(0);

  useEffect(() => {
    if (initialQuery) {
      performSearch(initialQuery);
    }
  }, [initialQuery]);

  const performSearch = async (q) => {
    if (!q.trim()) return;
    setLoading(true);
    try {
      const data = await api.search(q.trim(), 20);
      setResults(data.results);
      setSearchTime(data.search_time_ms);
    } catch (err) {
      console.error('Search failed:', err);
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    performSearch(query);
  };

  const highlightText = (text, q) => {
    if (!q) return text;
    const words = q.toLowerCase().split(/\s+/).filter(Boolean);
    let highlighted = text;
    words.forEach(word => {
      const regex = new RegExp(`(${word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
      highlighted = highlighted.replace(regex, '<mark>$1</mark>');
    });
    return highlighted;
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString('en-US', {
      month: 'short', day: 'numeric', year: 'numeric',
    });
  };

  const suggestions = [
    "What did we decide about authentication?",
    "Action items from last sprint planning",
    "Database migration risks",
    "Customer feedback discussions",
    "Performance optimization tasks",
  ];

  return (
    <div className="page-content" id="search-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">🔍 Search Meetings</h1>
          <p className="page-description">
            Semantic search across all transcripts, decisions, and action items
          </p>
        </div>
      </div>

      {/* Search Form */}
      <form onSubmit={handleSubmit} style={{ marginBottom: 'var(--space-8)' }}>
        <div style={{ display: 'flex', gap: 'var(--space-3)' }}>
          <div style={{ flex: 1, position: 'relative' }}>
            <input
              id="search-input"
              type="text"
              className="form-input"
              placeholder='Try: "What did we decide about authentication last month?"'
              value={query}
              onChange={e => setQuery(e.target.value)}
              style={{ padding: '14px 20px', fontSize: '1rem', paddingLeft: '44px' }}
            />
            <span style={{ position: 'absolute', left: 16, top: '50%', transform: 'translateY(-50%)', fontSize: '1.1rem' }}>🔍</span>
          </div>
          <button type="submit" className="btn btn-primary btn-lg" disabled={loading}>
            {loading ? '⏳' : 'Search'}
          </button>
        </div>
      </form>

      {/* Suggestions (shown when no results) */}
      {!results && !loading && (
        <div className="animate-fade-in">
          <h3 style={{ marginBottom: 'var(--space-4)', color: 'var(--text-secondary)' }}>💡 Try searching for:</h3>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-2)' }}>
            {suggestions.map(s => (
              <button
                key={s}
                className="btn btn-secondary btn-sm"
                onClick={() => { setQuery(s); performSearch(s); }}
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Loading */}
      {loading && (
        <div className="loading-spinner">
          <div className="spinner" />
        </div>
      )}

      {/* Results */}
      {results && !loading && (
        <div className="animate-fade-in">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 'var(--space-6)' }}>
            <span style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
              {results.length} result{results.length !== 1 ? 's' : ''} found
            </span>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)', fontFamily: 'var(--font-mono)' }}>
              ⚡ {searchTime.toFixed(1)}ms
            </span>
          </div>

          {results.length === 0 ? (
            <div className="empty-state">
              <div className="empty-state-icon">🔍</div>
              <div className="empty-state-title">No results found</div>
              <div className="empty-state-text">
                Try different keywords or check the search suggestions above.
              </div>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}>
              {results.map((result, i) => (
                <Link
                  key={i}
                  to={`/meetings/${result.meeting_id}`}
                  className={`search-result-card animate-fade-in-up stagger-${Math.min(i + 1, 5)}`}
                  id={`search-result-${i}`}
                >
                  <div className="search-result-header">
                    <span className="search-result-title">{result.meeting_title}</span>
                    <span className="search-result-score">
                      {Math.round(result.relevance_score * 100)}% match
                    </span>
                  </div>
                  <div
                    className="search-result-text"
                    dangerouslySetInnerHTML={{ __html: highlightText(result.chunk_text, query) }}
                  />
                  <div className="search-result-meta">
                    <span>📅 {formatDate(result.meeting_date)}</span>
                    {result.speaker && <span>👤 {result.speaker}</span>}
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
