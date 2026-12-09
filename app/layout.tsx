import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Ритм — новости и ваш день",
  description: "Личная лента реальных новостей, календарь привычек и вдохновение на каждый день.",
  icons: {
    icon: "/favicon.svg",
    shortcut: "/favicon.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ru">
      <body className="antialiased">{children}</body>
    </html>
  );
}
