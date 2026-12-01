import type { Metadata, Viewport } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "BebeMomo",
  description: "AI Care Agent for Moms & Newborns",
  manifest: "/manifest.json",

  icons: {
    icon: "/icon-192.png",
    apple: "/apple-touch-icon.png",
  },

  appleWebApp: {
    capable: true,
    title: "BebeMomo",
    statusBarStyle: "default",
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  // Android Chrome: 키보드가 올라오면 레이아웃 높이 자체를 줄인다
  interactiveWidget: "resizes-content",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="ko"
      className="h-full antialiased"
    >
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
