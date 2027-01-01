"use client";

import { formatNumber, sourceBadge } from "../lib/utils";

export default function RightSidebar({ allSources = [] }) {
  return (
    <aside className="rightEvidenceSidebar">
      <div className="evidenceTabBar">
        <div className="evidenceTabItem active" style={{ width: "100%", textAlign: "center" }}>
          All Sources ({allSources.length})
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
          allSources.map((doc, index) => (
            <div key={doc.id || index} className="retrievedChunkCard">
              <div className="chunkCardTop">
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

                <div className="chunkSourceMeta">
                  <div className="chunkSourceName" title={doc.source_name}>
                    {doc.source_name}
                  </div>
                  <div className="chunkSourceSubtitle">
                    {doc.chunks || 0} {doc.chunks === 1 ? "chunk" : "chunks"} • {formatNumber(doc.characters || 0)} chars
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </aside>
  );
}
