import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import { SpotifyPixelProvider } from './lib/spotify';
import { Navbar } from './components/Navbar';
import { Footer } from './components/Footer';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'Realms2Riches Swarm | Autonomous AI Software Company',
  description: 'Scale your vision with an autonomous virtual software company. Voice meetings, multi-agent swarms, and end-to-end execution.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={`${inter.className} bg-slate-950`}>
        <SpotifyPixelProvider>
          <Navbar />
          <main className="min-h-screen">
            {children}
          </main>
          <Footer />
        </SpotifyPixelProvider>
      </body>
    </html>
  );
}
