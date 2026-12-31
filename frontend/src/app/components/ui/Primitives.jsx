"use client";

export function Button({
  children,
  variant = "secondary",
  size = "md",
  className = "",
  type = "button",
  ...props
}) {
  return (
    <button
      type={type}
      className={`kf-btn kf-btn-${variant} kf-btn-${size} ${className}`.trim()}
      {...props}
    >
      {children}
    </button>
  );
}

export function Badge({ children, tone = "neutral", className = "" }) {
  return (
    <span className={`kf-badge kf-badge-${tone} ${className}`.trim()}>
      {children}
    </span>
  );
}

export function Card({ children, className = "", padding = "md", ...props }) {
  return (
    <div className={`kf-card kf-card-pad-${padding} ${className}`.trim()} {...props}>
      {children}
    </div>
  );
}

export function EmptyState({ icon, title, description, action }) {
  return (
    <div className="kf-empty-state">
      {icon && <div className="kf-empty-icon">{icon}</div>}
      <h3 className="kf-empty-title">{title}</h3>
      {description && <p className="kf-empty-desc">{description}</p>}
      {action && <div className="kf-empty-action">{action}</div>}
    </div>
  );
}

export function Skeleton({ width = "100%", height = "16px", className = "" }) {
  return (
    <div
      className={`kf-skeleton ${className}`.trim()}
      style={{ width, height }}
      aria-hidden="true"
    />
  );
}

export function ConfirmDialog({
  isOpen,
  title,
  message,
  confirmLabel = "Confirm",
  cancelLabel = "Cancel",
  tone = "danger",
  onConfirm,
  onCancel,
}) {
  if (!isOpen) return null;

  return (
    <div className="kf-modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="kf-confirm-title">
      <div className="kf-modal-card">
        <h3 id="kf-confirm-title" className="kf-modal-title">{title}</h3>
        <p className="kf-modal-desc">{message}</p>
        <div className="kf-modal-actions">
          <Button variant="secondary" onClick={onCancel}>
            {cancelLabel}
          </Button>
          <Button variant={tone === "danger" ? "danger" : "primary"} onClick={onConfirm}>
            {confirmLabel}
          </Button>
        </div>
      </div>
    </div>
  );
}
