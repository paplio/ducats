import type { Metadata } from "next";
import { Space_Grotesk } from "next/font/google";
import { TopNav } from "./components/nav";
import "./globals.css";

const display = Space_Grotesk({ subsets: ["latin"], variable: "--font-display" });

export const metadata: Metadata = {
  title: "Ducats Dashboard",
  description: "Minimal control plane for ducats"
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className={display.variable}>
        <div className="appShell">
          <TopNav />
          <main>{children}</main>
        </div>
      </body>
    </html>
  );
}
