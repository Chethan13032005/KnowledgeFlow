"use client";

import { Card, Badge } from "./ui/Primitives";

const INGESTION_STEPS = [
  { step: "1", title: "Document / URL / YouTube", desc: "Upload PDF, DOCX, PPTX, TXT, Markdown, or provide a web URL (SSRF-validated) or YouTube link." },
  { step: "2", title: "Content Extraction", desc: "PyMuPDF, python-docx, python-pptx, BeautifulSoup4, or YouTube Transcript API extracts raw text." },
  { step: "3", title: "Text Cleaning & Chunking", desc: "Normalizes whitespace and splits text into overlapping chunks while preserving source and chunk metadata." },
  { step: "4", title: "FastEmbed ONNX", desc: "Generates 384-dimensional normalized embeddings using all-MiniLM-L6-v2 (~120MB RAM, CPU-only)." },
  { step: "5", title: "Supabase pgvector", desc: "Stores documents and chunk vectors in PostgreSQL with Row-Level Security (RLS) enabled." },
];

const QUERY_STEPS = [
  { step: "1", title: "Input Guardrails", desc: "Compiled regex checks (< 1ms) block prompt injections/jailbreaks and redact PII before embedding." },
  { step: "2", title: "Query Embedding", desc: "Encodes the sanitized query into a 384-dim vector using FastEmbed ONNX." },
  { step: "3", title: "Semantic Cache Check", desc: "Searches semantic_cache scoped by collection_name and response mode (cosine >= 0.84)." },
  { step: "4", title: "Vector Retrieval & Gate", desc: "Queries pgvector for top-k chunks. Refuses generation if max similarity < 0.40." },
  { step: "5", title: "Groq LLM Streaming", desc: "Streams grounded tokens via Server-Sent Events (SSE) with inline source citations and TTFT telemetry." },
];

export default function HowItWorksView() {
  return (
    <div className="analyticsViewContainer">
      <div>
        <h2 className="viewHeaderTitle">How KnowledgeFlow Works</h2>
        <p className="viewHeaderSubtitle">
          End-to-end architecture of the ingestion and retrieval-augmented generation pipelines.
        </p>
      </div>

      <Card padding="lg">
        <div style={{ display: "flex", alignItems: "center", gap: "8px", marginBottom: "14px" }}>
          <Badge tone="info">Pipeline 1</Badge>
          <h3 style={{ fontSize: "16px", fontWeight: 700, margin: 0 }}>Document Ingestion Pipeline</h3>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "12px" }}>
          {INGESTION_STEPS.map((item) => (
            <div
              key={item.step}
              style={{
                padding: "12px",
                borderRadius: "8px",
                border: "1px solid var(--border-subtle)",
                background: "var(--bg-input)",
              }}
            >
              <div style={{ fontSize: "11px", fontWeight: 700, color: "var(--brand-blue)", marginBottom: "4px" }}>
                STEP {item.step}
              </div>
              <div style={{ fontSize: "13px", fontWeight: 700, marginBottom: "6px" }}>{item.title}</div>
              <div style={{ fontSize: "12px", color: "var(--text-secondary)", lineHeight: 1.45 }}>{item.desc}</div>
            </div>
          ))}
        </div>
      </Card>

      <Card padding="lg">
        <div style={{ display: "flex", alignItems: "center", gap: "8px", marginBottom: "14px" }}>
          <Badge tone="success">Pipeline 2</Badge>
          <h3 style={{ fontSize: "16px", fontWeight: 700, margin: 0 }}>Query & Streaming RAG Pipeline</h3>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "12px" }}>
          {QUERY_STEPS.map((item) => (
            <div
              key={item.step}
              style={{
                padding: "12px",
                borderRadius: "8px",
                border: "1px solid var(--border-subtle)",
                background: "var(--bg-input)",
              }}
            >
              <div style={{ fontSize: "11px", fontWeight: 700, color: "var(--brand-blue)", marginBottom: "4px" }}>
                STEP {item.step}
              </div>
              <div style={{ fontSize: "13px", fontWeight: 700, marginBottom: "6px" }}>{item.title}</div>
              <div style={{ fontSize: "12px", color: "var(--text-secondary)", lineHeight: 1.45 }}>{item.desc}</div>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
