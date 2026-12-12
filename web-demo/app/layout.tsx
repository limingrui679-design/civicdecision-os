import type { Metadata, Viewport } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import { headers } from "next/headers";
import "./globals.css";
import "./atlas.css";

const geistSans = Geist({ variable: "--font-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-mono", subsets: ["latin"] });

const title = "CivicDecision OS · Auditable urban intervention analysis";
const description = "Compare service locations across 222 Suffolk County tracts, adjust distance and budget, and inspect the public data behind each modeled plan.";

export async function generateMetadata(): Promise<Metadata> {
  const requestHeaders = await headers();
  const host = requestHeaders.get("x-forwarded-host") ?? requestHeaders.get("host") ?? "localhost:3000";
  const protocol = requestHeaders.get("x-forwarded-proto") ?? (host.startsWith("localhost") ? "http" : "https");
  const metadataBase = new URL(`${protocol}://${host}`);

  return {
    metadataBase,
    title,
    description,
    icons: { icon: "/favicon.svg", shortcut: "/favicon.svg" },
    alternates: { canonical: "/" },
    openGraph: {
      type: "website",
      title,
      description,
      siteName: "CivicDecision OS",
      images: [{ url: "/og.png", width: 1200, height: 630, alt: "Lowest group coverage across scenarios. A plan chosen for the toughest conditions raises the weaker group’s worst coverage from 16.02% to 22.65%. Under ideal conditions, total coverage falls from 49.94% to 40.29%." }],
    },
    twitter: { card: "summary_large_image", title, description, images: ["/og.png"] },
  };
}

export const viewport: Viewport = { themeColor: "#102b32", colorScheme: "light" };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body className={`${geistSans.variable} ${geistMono.variable}`}>{children}</body></html>;
}
