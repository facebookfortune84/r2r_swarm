import React from 'react';
import Link from 'next/link';

export const Navbar = () => {
  return (
    <nav className="bg-slate-950/50 backdrop-blur-md sticky top-0 z-50 border-b border-slate-900 px-4 py-4">
      <div className="max-w-7xl mx-auto flex justify-between items-center">
        <Link href="/" className="text-xl font-bold text-white tracking-tight">
          R2R <span className="text-blue-500 italic font-black">SWARM</span>
        </Link>
        
        <div className="hidden md:flex gap-8 items-center text-sm font-medium text-slate-300">
          <Link href="/how-it-works" className="hover:text-white transition-colors">How It Works</Link>
          <Link href="/showcase" className="hover:text-white transition-colors">Showcase</Link>
          <Link href="/solutions/solo-founders" className="hover:text-white transition-colors">Solutions</Link>
          <Link href="/marketplace" className="hover:text-white transition-colors">Marketplace</Link>
          <Link href="/resources" className="hover:text-white transition-colors">Resources</Link>
          <Link href="/pricing" className="hover:text-white transition-colors">Pricing</Link>
        </div>

        <div className="flex gap-4 items-center">
          <Link href="/login" className="text-sm font-medium text-slate-300 hover:text-white transition-colors">Login</Link>
          <Link href="/pricing" className="bg-blue-600 hover:bg-blue-500 text-white text-sm font-bold px-5 py-2 rounded-full transition-all shadow-lg shadow-blue-900/20">
            Get Started
          </Link>
        </div>
      </div>
    </nav>
  );
};
