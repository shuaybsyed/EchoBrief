/**
 * EchoBrief — Header Component
 * Top bar with global search and notification icons.
 */
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

export default function Header() {
  const [searchQuery, setSearchQuery] = useState('');
  const navigate = useNavigate();

  const handleSearch = (e) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
      setSearchQuery('');
    }
  };

  return (
    <header className="header" id="main-header">
      <form className="header-search" onSubmit={handleSearch}>
        <span className="header-search-icon">🔍</span>
        <input
          id="global-search"
          type="text"
          className="header-search-input"
          placeholder="Search across all meetings..."
          value={searchQuery}
          onChange={e => setSearchQuery(e.target.value)}
        />
      </form>

      <div className="header-actions">
        <button className="btn btn-ghost btn-icon" title="Notifications">
          🔔
        </button>
        <button className="btn btn-ghost btn-icon" title="Settings">
          ⚙️
        </button>
      </div>
    </header>
  );
}
