"use client";

import { useRef, useState } from "react";
import { SOURCE_TABS } from "../lib/constants";

export default function IngestView({
  collectionName,
  sourceName,
  setSourceName,
  rawText,
  setRawText,
  url,
  setUrl,
  youtubeUrl,
  setYoutubeUrl,
  file,
  setFile,
  ingestLoading,
  handleIngest,
  activeTab,
  setActiveTab,
}) {
  const fileInputRef = useRef(null);

  const tabsConfig = [
    {
      id: "text",
      label: "Paste notes",
      icon: (
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
          <polyline points="14 2 14 8 20 8" />
          <line x1="16" y1="13" x2="8" y2="13" />
          <line x1="16" y1="17" x2="8" y2="17" />
        </svg>
      ),
    },
    {
      id: "file",
      label: "File Upload",
      icon: (
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
          <polyline points="17 8 12 3 7 8" />
          <line x1="12" y1="3" x2="12" y2="15" />
        </svg>
      ),
    },
    {
      id: "url",
      label: "Web URL Extract",
      icon: (
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <circle cx="12" cy="12" r="10" />
          <line x1="2" y1="12" x2="22" y2="12" />
          <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" />
        </svg>
      ),
    },
    {
      id: "youtube",
      label: "YouTube Transcript",
      icon: (
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <polygon points="5 3 19 12 5 21 5 3" />
        </svg>
      ),
    },
  ];

  function handleFileDrop(e) {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
      setActiveTab("file");
    }
  }

  return (
    <div className="ingestViewContainer">
      <div>
        <h2 className="viewHeaderTitle">Ingest Knowledge Sources</h2>
        <p className="viewHeaderSubtitle">
          Extract, clean, chunk, and embed knowledge into workspace: <strong>{collectionName}</strong>
        </p>
      </div>

      {/* Quick Source Type Buttons */}
      <div className="quickSourceTypeTabs">
        {tabsConfig.map((tab) => (
          <button
            key={tab.id}
            type="button"
            className={`sourceTypeSelectButton ${activeTab === tab.id ? "active" : ""}`}
            onClick={() => setActiveTab(tab.id)}
          >
            <span className="sourceTypeIcon">{tab.icon}</span>
            <span>{tab.label}</span>
          </button>
        ))}
      </div>

      {/* Drag & Drop Dropzone — only shown in File Upload tab */}
      {activeTab === "file" && (
        <div
          className="dragDropDropzone"
          onDragOver={(e) => e.preventDefault()}
          onDrop={handleFileDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.txt,.md,.docx,.pptx"
            style={{ display: "none" }}
            onChange={(e) => {
              if (e.target.files?.[0]) setFile(e.target.files[0]);
            }}
          />

          <div className="dropzoneIconCloud">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
              <polyline points="17 8 12 3 7 8" />
              <line x1="12" y1="3" x2="12" y2="15" />
            </svg>
          </div>
          <div className="dropzoneMainText">
            {file ? `Selected: ${file.name}` : "Drag & drop files here, or browse"}
          </div>
          <div className="dropzoneHintText">
            Supports PDF, DOCX, PPTX, TXT, MD (Max 10 MB)
          </div>
        </div>
      )}

      {/* Ingestion Form Body */}
      <div className="ingestFormCard">
        {(activeTab === "text" || activeTab === "file") && (
          <div className="inputFormField">
            <label className="inputFieldLabel">Source Title / Reference Name</label>
            <input
              type="text"
              className="standardInputText"
              placeholder={activeTab === "file" ? "Defaults to filename" : "e.g. dynamic_programming_lecture"}
              value={sourceName}
              onChange={(e) => setSourceName(e.target.value)}
            />
          </div>
        )}

        {activeTab === "text" && (
          <div className="inputFormField">
            <label className="inputFieldLabel">Raw Text / Code / Notes</label>
            <textarea
              className="standardTextarea"
              rows={8}
              placeholder="Paste lecture notes, study guide, documentation or meeting summary here..."
              value={rawText}
              onChange={(e) => setRawText(e.target.value)}
            />
          </div>
        )}

        {activeTab === "url" && (
          <div className="inputFormField">
            <label className="inputFieldLabel">Website Article / Documentation URL</label>
            <input
              type="url"
              className="standardInputText"
              placeholder="https://en.wikipedia.org/wiki/Dynamic_programming"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
            />
          </div>
        )}

        {activeTab === "youtube" && (
          <div className="inputFormField">
            <label className="inputFieldLabel">YouTube Video URL</label>
            <input
              type="url"
              className="standardInputText"
              placeholder="https://www.youtube.com/watch?v=..."
              value={youtubeUrl}
              onChange={(e) => setYoutubeUrl(e.target.value)}
            />
          </div>
        )}

        <button
          className="primaryActionButton"
          onClick={handleIngest}
          disabled={ingestLoading}
        >
          {ingestLoading ? "Processing & Vectorizing..." : "⚡ Ingest & Vectorize Source"}
        </button>
      </div>
    </div>
  );
}
