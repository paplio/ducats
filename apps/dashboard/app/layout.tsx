import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Ducats Dashboard",
  description: "Minimal control plane for ducats"
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
