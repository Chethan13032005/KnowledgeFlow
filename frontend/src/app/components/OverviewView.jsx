"use client";

import { Card, Button, Badge, EmptyState } from "./ui/Primitives";
import { formatNumber } from "../lib/utils";

export default function OverviewView({
  collectionName,
  collections = [],
  analyticsData,
  realtimeData,
  stats,
  allSources = [],
  activity = [],
  onNavigate,
  onSelectCollection,
}) {
  const totalDocs = analyticsData?.documents ?? stats?.documents ?? allSources.length ?? 0;
  const totalChunks = analyticsData?.chunks ?? stats?.chunks ?? 0;
  const totalCollections = analyticsData?.collections ?? collections.length ?? 0;
  const totalQueries = realtimeData?.total_queries ?? 0;
  const cacheHitRate = realtimeData?.cache_hit_rate_pct ?? 0;

  return (
    <div className="analyticsViewContainer">
      <Card padding="lg">
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "16px" }}>
          <div style={{ maxWidth: "600px" }}>
            <Badge tone="info">Multi-Source RAG Workspace</Badge>
            <h1 className="viewHeaderTitle" style={{ marginTop: "8px", fontSize: "22px" }}>
              Your knowledge, connected.
            </h1>
            <p className="viewHeaderSubtitle" style={{ marginTop: "4px" }}>
              Ingest PDFs, Office docs, websites, and YouTube transcripts into Supabase pgvector, then ask grounded questions with real-time Groq streaming and source citations.
            </p>
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
            <Button variant="primary" onClick={() => onNavigate("chat")}>
              Ask KnowledgeFlow
            </Button>
            <Button variant="secondary" onClick={() => onNavigate("ingest")}>
              Upload Document
            </Button>
            <Button variant="secondary" onClick={() => onNavigate("how-it-works")}>
              How It Works
            </Button>
          </div>
        </div>
      </Card>

      <div className="metricsFourGrid">
        <Card className="kpiStatCard">
          <span className="metricStatTitle">Global Documents</span>
          <div className="metricStatValue">{formatNumber(totalDocs)}</div>
        </Card>
        <Card className="kpiStatCard">
          <span className="metricStatTitle">Global Chunks</span>
          <div className="metricStatValue">{formatNumber(totalChunks)}</div>
        </Card>
        <Card className="kpiStatCard">
          <span className="metricStatTitle">Collections</span>
          <div className="metricStatValue">{formatNumber(totalCollections)}</div>
        </Card>
        <Card className="kpiStatCard">
          <span className="metricStatTitle">Queries ({cacheHitRate}% Cached)</span>
          <div className="metricStatValue">{formatNumber(totalQueries)}</div>
        </Card>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "16px" }}>
        <Card>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "12px" }}>
            <h3 style={{ fontSize: "15px", fontWeight: 700, margin: 0 }}>
              Active Collection: {collectionName}
            </h3>
            <Button size="sm" variant="secondary" onClick={() => onNavigate("collections")}>
              Manage
            </Button>
          </div>

          {allSources.length === 0 ? (
            <EmptyState
              title="No documents in this collection"
              description="Upload a PDF, paste notes, or add a website URL to start asking grounded questions."
              action={
                <Button size="sm" variant="primary" onClick={() => onNavigate("ingest")}>
                  Add Documents
                </Button>
              }
            />
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
              {allSources.slice(0, 5).map((src, idx) => (
                <div
                  key={src.id || idx}
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    padding: "8px 10px",
                    borderRadius: "8px",
                    border: "1px solid var(--border-subtle)",
                    fontSize: "13px",
                  }}
                >
                  <span style={{ fontWeight: 600, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", maxWidth: "220px" }}>
                    {src.source_name}
                  </span>
                  <div style={{ display: "flex", gap: "6px", alignItems: "center" }}>
                    <Badge tone="neutral">{src.source_type}</Badge>
                    <span style={{ fontSize: "12px", color: "var(--text-muted)" }}>
                      {src.chunks === 1 ? "1 chunk" : `${src.chunks} chunks`}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "12px" }}>
            <h3 style={{ fontSize: "15px", fontWeight: 700, margin: 0 }}>Recent Session Activity</h3>
            <Button size="sm" variant="secondary" onClick={() => onNavigate("activity")}>
              View All
            </Button>
          </div>

          {activity.length === 0 ? (
            <EmptyState
              title="No activity in this session yet"
              description="Your document uploads, collection updates, and AI queries will appear here."
            />
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
              {activity.slice(0, 5).map((item) => (
                <div
                  key={item.id}
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    padding: "8px 10px",
                    borderRadius: "8px",
                    border: "1px solid var(--border-subtle)",
                    fontSize: "13px",
                    gap: "10px",
                  }}
                >
                  <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    {item.message}
                  </span>
                  <span style={{ fontSize: "11px", color: "var(--text-muted)", flexShrink: 0 }}>
                    {item.time}
                  </span>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
