'use client';

import React from 'react';
import Link from 'next/link';
import { Target, Clock, ShieldCheck, Zap } from 'lucide-react';

export default function SoloFounders() {
  const benefits = [
    {
      icon: <Clock className="text-blue-400" />,
      t: "Reclaim Your Time",
      d: "Delegate the heavy lifting of lead discovery and email outreach to your specialized SDR agents. Focus on closing deals while the swarm fills your pipeline."
    },
    {
      icon: <Zap className="text-emerald-400" />,
      t: "Technical Leverage",
      d: "No CTO? No problem. Use our Senior Engineer agents to draft technical specs and perform repository scans to find architectural bottlenecks."
    },
    {
      icon: <ShieldCheck className="text-purple-400" />,
      t: "Instant Compliance",
      d: "A single legal mistake can kill a startup. Our Compliance and DPO agents ensure your data processing and outreach are audit-ready from day one."
    }
  ];

  return (
    <div className="bg-slate-950 text-white pt-32 pb-20 px-4">
      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-16 items-center mb-24">
        <div>
          <div className="text-blue-500 font-black uppercase tracking-widest text-sm mb-4 flex items-center gap-2">
            <Target className="w-4 h-4" /> Solutions for Solo Founders
          </div>
          <h1 className="text-5xl md:text-7xl font-black mb-8 leading-tight">
            Stop being a <br />
            <span className="text-slate-500">bottleneck.</span>
          </h1>
          <p className="text-xl text-slate-400 mb-10 leading-relaxed max-w-xl font-medium">
            Building a company alone is a recipe for burnout. Realms2Riches Swarm gives you the 
            leverage of a 10-person team for less than the cost of a single freelance developer.
          </p>
          <Link href="/pricing" className="bg-white text-black text-lg font-black px-10 py-5 rounded-2xl hover:bg-slate-200 transition-all inline-block shadow-2xl">
            Empower Your Startup
          </Link>
        </div>
        <div className="bg-slate-900 border border-slate-800 rounded-[3rem] p-12 relative">
          <div className="absolute -top-6 -right-6 w-24 h-24 bg-blue-600 rounded-3xl rotate-12 -z-10 blur-2xl opacity-50" />
          <h3 className="text-2xl font-bold mb-8 italic text-slate-300">"The Swarm is the co-founder I never had."</h3>
          <div className="space-y-8">
            {benefits.map((b, i) => (
              <div key={i} className="flex gap-6">
                <div className="shrink-0 w-10 h-10 rounded-lg bg-slate-950 border border-slate-800 flex items-center justify-center">
                  {b.icon}
                </div>
                <div>
                  <h4 className="font-bold text-lg mb-2">{b.t}</h4>
                  <p className="text-slate-400 text-sm leading-relaxed">{b.d}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
