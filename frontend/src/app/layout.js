import "./globals.css";

export const metadata = {
  title: "AI Real Estate Analyzer",
  description: "AI-powered real estate market analytics — investment scores, anomaly detection, scam alerts, and semantic search.",
  keywords: ["real estate", "AI", "investment", "property", "analytics"],
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" className="dark">
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </head>
      <body className="bg-mesh antialiased">
        {children}
      </body>
    </html>
  );
}
