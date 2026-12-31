"use client";

export default function MobileBottomNav({ currentView, setCurrentView }) {
  const navItems = [
    { id: "chat", label: "Assistant" },
    { id: "ingest", label: "Docs" },
    { id: "collections", label: "Spaces" },
    { id: "analytics", label: "Analytics" },
    { id: "activity", label: "Activity" },
  ];

  return (
    <nav className="mobileBottomNav" aria-label="Mobile navigation">
      {navItems.map((item) => (
        <button
          key={item.id}
          type="button"
          className={`mobileNavBtn ${currentView === item.id ? "active" : ""}`}
          onClick={() => setCurrentView(item.id)}
          title={item.label}
        >
          <span className="mobileNavLabel">{item.label}</span>
        </button>
      ))}
    </nav>
  );
}
