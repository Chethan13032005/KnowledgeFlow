"use client";

export default function AppNavbar({
  onOpenSearch,
  isWakingUp = false,
}) {
  return (
    <nav className="appNavbar" aria-label="Workspace toolbar">
      <div className="navbarLeft">
        <button
          type="button"
          className="globalSearchBar"
          onClick={onOpenSearch}
          title="Search sources and collections"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="11" cy="11" r="8" />
            <line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
          <span>Search sources, collections...</span>
          <span className="kbdShortcut">Ctrl K</span>
        </button>
      </div>

      <div className="navbarRight">
        <span className={`kf-status-pill ${isWakingUp ? "waking" : "online"}`}>
          <span className="kf-status-dot" />
          <span>{isWakingUp ? "Waking backend..." : "API Ready"}</span>
        </span>
      </div>
    </nav>
  );
}
