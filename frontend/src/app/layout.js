import "./globals.css";

export const metadata = {
  title: "KnowledgeFlow – Multi-source knowledge processing",
  description:
    "Ingest • Retrieve • Understand • Generate. Your personal, grounded AI over documents, web, and videos.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" data-theme="dark" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `(function(){try{var t=localStorage.getItem('knowledgeflow-theme');if(t==='light'||t==='dark'){document.documentElement.setAttribute('data-theme',t);}}catch(e){}})();`,
          }}
        />
      </head>
      <body>{children}</body>
    </html>
  );
}