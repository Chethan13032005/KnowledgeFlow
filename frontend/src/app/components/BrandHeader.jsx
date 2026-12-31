"use client";

export default function BrandHeader({ theme, onToggleTheme }) {
  return (
    <header className="brandHeaderBanner">
      <div className="brandLeft">
        <div className="brandLogoIcon">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            <polygon points="12 2 2 7 12 12 22 7 12 2" />
            <polyline points="2 17 12 22 22 17" />
            <polyline points="2 12 12 17 22 12" />
          </svg>
        </div>
        <div className="brandTitles">
          <div className="brandNameMain">
            KnowledgeFlow
            <span className="brandSubtitleInline">Multi-Source RAG Assistant</span>
          </div>
        </div>
      </div>

      <div className="brandFeaturePills">
        <div className="segmentedThemeSwitch" role="group" aria-label="Theme mode">
          <button
            type="button"
            className={`themeSegmentBtn ${theme === "light" ? "active" : ""}`}
            onClick={() => onToggleTheme("light")}
          >
            Light
          </button>
          <button
            type="button"
            className={`themeSegmentBtn ${theme === "dark" ? "active" : ""}`}
            onClick={() => onToggleTheme("dark")}
          >
            Dark
          </button>
        </div>
      </div>
    </header>
  );
}
