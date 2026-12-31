"use client";

import { useEffect, useState } from "react";
import { PERSONAS } from "../lib/constants";

export default function SettingsModal({
  isOpen,
  onClose,
  theme,
  onToggleTheme,
  persona,
  setPersona,
  memoryEnabled,
  setMemoryEnabled,
  onClearMemory,
}) {
  const [confirmClear, setConfirmClear] = useState(false);

  useEffect(() => {
    if (!isOpen) {
      setConfirmClear(false);
      return;
    }
    function handleKeyDown(e) {
      if (e.key === "Escape") onClose();
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div className="modalOverlay" onClick={onClose} role="dialog" aria-modal="true" aria-labelledby="settings-modal-title">
      <div className="modalDialogCard settingsCompactModal" onClick={(e) => e.stopPropagation()}>
        <div className="modalHeader">
          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <circle cx="12" cy="12" r="3" />
              <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" />
            </svg>
            <span id="settings-modal-title" className="modalTitle">Settings</span>
          </div>
          <button type="button" className="modalCloseButton" onClick={onClose} aria-label="Close settings">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>

        <div className="settingsCompactBody">
          <div className="inputFormField">
            <label className="inputFieldLabel" htmlFor="settings-persona-select">
              Default Response Mode
            </label>
            <select
              id="settings-persona-select"
              className="standardInputText"
              value={persona}
              onChange={(e) => setPersona(e.target.value)}
            >
              {PERSONAS.map((p) => (
                <option key={p.value} value={p.value}>
                  {p.label}
                </option>
              ))}
            </select>
            <span className="settingsHelpText">
              Student: learning-oriented • Developer: technical • Concise: brief &amp; direct
            </span>
          </div>

          <div className="settingsDivider" />

          <div className="settingsRowControl">
            <div>
              <div className="settingsRowTitle">Appearance</div>
              <div className="settingsHelpText">Choose your preferred interface theme</div>
            </div>
            <div className="segmentedThemeSwitch" role="group" aria-label="Theme preference">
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

          <div className="settingsDivider" />

          <div className="settingsRowControl">
            <div>
              <div className="settingsRowTitle">Conversation Memory</div>
              <div className="settingsHelpText">Include recent turns for follow-up context</div>
            </div>
            <label className="kfToggleSwitch">
              <input
                type="checkbox"
                checked={memoryEnabled}
                onChange={(e) => setMemoryEnabled(e.target.checked)}
              />
              <span className="kfToggleSlider" />
            </label>
          </div>

          <div className="settingsDivider" />

          <div className="settingsRowControl">
            <div>
              <div className="settingsRowTitle">Clear Conversation</div>
              <div className="settingsHelpText">Reset current chat history and memory</div>
            </div>
            {!confirmClear ? (
              <button
                type="button"
                className="kfBtnDangerOutline"
                onClick={() => setConfirmClear(true)}
              >
                Clear Memory
              </button>
            ) : (
              <div style={{ display: "flex", gap: "8px", alignItems: "center" }}>
                <button
                  type="button"
                  className="kfBtnGhost"
                  onClick={() => setConfirmClear(false)}
                >
                  Cancel
                </button>
                <button
                  type="button"
                  className="kfBtnDanger"
                  onClick={() => {
                    onClearMemory();
                    setConfirmClear(false);
                  }}
                >
                  Confirm
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
