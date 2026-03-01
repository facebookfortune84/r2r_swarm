import React from 'react';
import Link from 'next/link';

export const Footer = () => {
  return (
    <footer className="bg-slate-950 border-t border-slate-900 py-12 px-4">
      <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-8">
        <div className="col-span-1 md:col-span-2">
          <h3 className="text-xl font-bold text-white mb-4">Realms2Riches Swarm</h3>
          <p className="text-slate-400 text-sm max-w-sm">
            The world's first autonomous multi-agent AI workforce. Scale your vision with a virtual software company that works around the clock.
          </p>
        </div>
        <div>
          <h4 className="text-white font-bold mb-4 text-sm uppercase tracking-widest">Platform</h4>
          <ul className="space-y-2 text-sm text-slate-400">
            <li><Link href="/how-it-works" className="hover:text-blue-400 transition-colors">How It Works</Link></li>
            <li><Link href="/pricing" className="hover:text-blue-400 transition-colors">Pricing</Link></li>
            <li><Link href="/solutions/solo-founders" className="hover:text-blue-400 transition-colors">For Solo Founders</Link></li>
          </ul>
        </div>
        <div>
          <h4 className="text-white font-bold mb-4 text-sm uppercase tracking-widest">Legal</h4>
          <ul className="space-y-2 text-sm text-slate-400">
            <li><Link href="/legal/terms" className="hover:text-blue-400 transition-colors">Terms of Service</Link></li>
            <li><Link href="/legal/privacy" className="hover:text-blue-400 transition-colors">Privacy Policy</Link></li>
            <li><Link href="/legal/email-policy" className="hover:text-blue-400 transition-colors">Email Policy</Link></li>
          </ul>
        </div>
      </div>
      <div className="max-w-7xl mx-auto mt-12 pt-8 border-t border-slate-900 text-center text-slate-500 text-xs">
        © {new Date().getFullYear()} Realms2Riches. All rights reserved. 
        <br />
        <span className="mt-2 block italic text-slate-600">Built by Swarm Agents for Human Visionaries.</span>
      </div>
    </footer>
  );
};
