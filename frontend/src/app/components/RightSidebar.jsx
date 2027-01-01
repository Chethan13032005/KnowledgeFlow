"use client";

import { formatNumber, sourceBadge } from "../lib/utils";

export default function RightSidebar({
  allSources = [],
  selectedSources = [],
  onToggleSource,
  onDeleteSource,
}) {
  const activeCount = selectedSources.length;

  return (
    <aside className="rightEvidenceSidebar">
      <div className="evidenceTabBar">
        <div className="evidenceTabItem active" style={{ width: "100%", textAlign: "center" }}>
          All Sources ({allSources.length})
          {activeCount > 0 && ` • ${activeCount} selected`}
        </div>
      </div>

      <div className="evidenceScrollList">
        {allSources.length === 0 ? (
          <div style={{ padding: "30px 16px", textAlign: "center", color: "var(--text-muted)" }}>
            <p style={{ fontWeight: 600 }}>No sources in this collection</p>
            <small style={{ fontSize: "12px", opacity: 0.8 }}>
              Click &quot;Documents&quot; to add files, URLs, or videos.
            </small>
          </div>
        ) : (
          allSources.map((doc, index) => {
            const isSelected = selectedSources.includes(doc.source_name);

            return (
              <div
                key={doc.id || index}
                className="retrievedChunkCard"
                style={{
                  borderColor: isSelected ? "var(--brand-blue)" : undefined,
                }}
              >
                <div className="chunkCardTop" style={{ alignItems: "center", gap: "8px" }}>
                  <input
                    type="checkbox"
                    checked={isSelected}
                    onChange={() => onToggleSource?.(doc.source_name)}
                    title="Include this source in AI answers (leave all unchecked to search all)"
                    aria-label={`Select ${doc.source_name}`}
                    style={{ cursor: "pointer", flexShrink: 0 }}
                  />

                  <span
                    style={{
                      fontSize: "11px",
                      fontWeight: 800,
                      padding: "3px 8px",
                      borderRadius: "999px",
                      background: "var(--badge-blue-bg)",
                      color: "var(--badge-blue-text)",
                      flexShrink: 0,
                    }}
                  >
                    {sourceBadge(doc.source_type)}
                  </span>

                  <div className="chunkSourceMeta" style={{ minWidth: 0, flex: 1 }}>
                    <div className="chunkSourceName" title={doc.source_name}>
                      {doc.source_name}
                    </div>
                    <div className="chunkSourceSubtitle">
                      {doc.chunks || 0} {doc.chunks === 1 ? "chunk" : "chunks"} • {formatNumber(doc.characters || 0)} chars
                    </div>
                  </div>

                  <button
                    type="button"
                    className="chunkActionButton"
                    onClick={() => onDeleteSource?.(doc.source_name)}
                    title={`Delete ${doc.source_name}`}
                    aria-label={`Delete ${doc.source_name}`}
                    style={{ color: "#ef4444", flexShrink: 0 }}
                  >
                    ✕
                  </button>
                </div>
              </div>
            );
          })
        )}
      </div>
    </aside>
  );
}
