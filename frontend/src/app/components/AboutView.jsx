"use client";

import { Card, Badge } from "./ui/Primitives";

export default function AboutView() {
  return (
    <div className="analyticsViewContainer">
      <div>
        <h2 className="viewHeaderTitle">About KnowledgeFlow</h2>
        <p className="viewHeaderSubtitle">
          Architecture, engineering decisions, security controls, and known limitations.
        </p>
      </div>

      <Card padding="lg">
        <h3 style={{ fontSize: "16px", fontWeight: 700, margin: "0 0 8px" }}>Problem & Purpose</h3>
        <p style={{ fontSize: "13px", color: "var(--text-secondary)", lineHeight: 1.6, margin: 0 }}>
          KnowledgeFlow solves fragmented study and engineering workflows by unifying PDFs, Office documents, web articles, and YouTube transcripts into collection-scoped vector workspaces. Every AI response is grounded strictly in retrieved chunks with clickable citations and confidence gating to prevent hallucinations.
        </p>
      </Card>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: "16px" }}>
        <Card>
          <h3 style={{ fontSize: "15px", fontWeight: 700, margin: "0 0 10px" }}>Technology Stack</h3>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
            <Badge tone="info">Next.js & React</Badge>
            <Badge tone="info">FastAPI (Python)</Badge>
            <Badge tone="success">Supabase PostgreSQL + pgvector</Badge>
            <Badge tone="neutral">FastEmbed ONNX (all-MiniLM-L6-v2)</Badge>
            <Badge tone="neutral">Groq LPU Streaming</Badge>
            <Badge tone="neutral">PyMuPDF / python-docx / BeautifulSoup4</Badge>
          </div>
        </Card>

        <Card>
          <h3 style={{ fontSize: "15px", fontWeight: 700, margin: "0 0 10px" }}>Key Engineering Decisions</h3>
          <ul style={{ margin: 0, paddingLeft: "18px", fontSize: "13px", color: "var(--text-secondary)", lineHeight: 1.6 }}>
            <li>Replaced PyTorch with FastEmbed ONNX to stay well under Render&apos;s 512MB RAM limit.</li>
            <li>Scoped semantic cache by both collection and response mode, with automatic invalidation on document changes.</li>
            <li>Added a 0.40 retrieval confidence gate so out-of-domain queries abstain instead of hallucinating.</li>
          </ul>
        </Card>

        <Card>
          <h3 style={{ fontSize: "15px", fontWeight: 700, margin: "0 0 10px" }}>Security Considerations</h3>
          <ul style={{ margin: 0, paddingLeft: "18px", fontSize: "13px", color: "var(--text-secondary)", lineHeight: 1.6 }}>
            <li>Row-Level Security (RLS) enabled on all public Supabase tables.</li>
            <li>SSRF protection on URL ingestion blocking localhost, private, and cloud metadata IPs.</li>
            <li>Regex-based prompt-injection detection and PII redaction before storage.</li>
            <li>Backend protection preventing public deletion of shared demo collections.</li>
          </ul>
        </Card>

        <Card>
          <h3 style={{ fontSize: "15px", fontWeight: 700, margin: "0 0 10px" }}>Known Limitations & Source</h3>
          <ul style={{ margin: 0, paddingLeft: "18px", fontSize: "13px", color: "var(--text-secondary)", lineHeight: 1.6 }}>
            <li>Context Overlap is a lexical n-gram heuristic, not an LLM-as-judge evaluation.</li>
            <li>Render free tier may experience a cold-start delay after inactivity.</li>
          </ul>
          <div style={{ marginTop: "12px" }}>
            <a
              href="https://github.com/Chethan13032005/KnowledgeFlow"
              target="_blank"
              rel="noopener noreferrer"
              className="kf-btn kf-btn-secondary kf-btn-sm"
            >
              View GitHub Repository ↗
            </a>
          </div>
        </Card>
      </div>
    </div>
  );
}
