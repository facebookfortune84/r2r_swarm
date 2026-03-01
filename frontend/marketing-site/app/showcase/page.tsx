'use client';

import React from 'react';
import { Mic, Zap, Layers, BarChart, Shield, Code, Database, Users } from 'lucide-react';
import Link from 'next/link';

const capabilities = [
  {
    icon: <Layers className="w-8 h-8 text-blue-400" />,
    title: "Swarm Orchestration",
    desc: "Autonomous multi-agent missions coordinated by our Sovereign Engine. Watch your CTO, PM, and Engineer debate and execute in a unified context.",
    highlight: "Sovereign Swarm"
  },
  {
    icon: <Mic className="w-8 h-8 text-emerald-400" />,
    title: "Barge-In Voice Meetings",
    desc: "Real-time voice conferences with your entire AI team. Interrupt mid-sentence to pivot goals or ask for status updates. Zero lag, high fidelity.",
    highlight: "ElevenLabs + Nvidia"
  },
  {
    icon: <Database className="w-8 h-8 text-purple-400" />,
    title: "RAG-Driven Expertise",
    desc: "Multi-tenant long-term memory. Agents ingest your repos, PDFs, and URLs to become instant experts in your specific codebase and business policies.",
    highlight: "ChromaDB Persistent"
  },
  {
    icon: <BarChart className="w-8 h-8 text-amber-400" />,
    title: "Autonomous Monetization",
    desc: "Integrated Stripe licensing, affiliate discovery, and an agent marketplace. The swarm doesn't just build—it helps you sell and monetize.",
    highlight: "Full Funnel Sync"
  },
  {
    icon: <Shield className="w-8 h-8 text-red-400" />,
    title: "Compliant Outreach",
    desc: "B2B lead discovery and Gmail API integration. Automated legal footers, unsubscribe management, and role-based lead scoring.",
    highlight: "Audit-Ready Sales"
  },
  {
    icon: <Code className="w-8 h-8 text-cyan-400" />,
    title: "Dual-Core Reliability",
    desc: "Blue/Green backend architecture with a dedicated Red-Team core for safe experimentation and zero-downtime updates.",
    highlight: "High-Availability"
  }
];

export default function ShowcasePage() {
  return (
    <div className="bg-slate-950 text-white min-h-screen pt-32 pb-20 px-4">
      <div className="max-w-7xl mx-auto text-center mb-20">
        <h1 className="text-5xl md:text-7xl font-black mb-6 tracking-tight">Capabilities <span className="text-blue-500">Showcase</span></h1>
        <p className="text-xl text-slate-400 max-w-3xl mx-auto font-medium leading-relaxed">
          Realms2Riches Swarm is more than a chatbot. It's a vertically-integrated, 
          multi-agent operating system for the modern software company.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 max-w-7xl mx-auto">
        {capabilities.map((cap, i) => (
          <div key={i} className="bg-slate-900 border border-slate-800 rounded-[2.5rem] p-10 hover:border-blue-500/50 transition-all group relative overflow-hidden">
            <div className="absolute -top-10 -right-10 w-32 h-32 bg-blue-600 rounded-full blur-3xl opacity-0 group-hover:opacity-20 transition-opacity" />
            <div className="mb-8 w-16 h-16 rounded-2xl bg-slate-950 border border-slate-800 flex items-center justify-center group-hover:scale-110 transition-transform">
              {cap.icon}
            </div>
            <div className="text-blue-500 font-black uppercase tracking-widest text-[10px] mb-3">{cap.highlight}</div>
            <h3 className="text-2xl font-bold mb-4">{cap.title}</h3>
            <p className="text-slate-400 text-sm leading-relaxed mb-6">
              {cap.desc}
            </p>
          </div>
        ))}
      </div>

      <div className="mt-24 text-center">
        <div className="inline-flex flex-col md:flex-row gap-6">
          <Link href="/pricing" className="bg-blue-600 hover:bg-blue-500 text-white text-lg font-black px-12 py-5 rounded-2xl transition-all shadow-2xl shadow-blue-900/40">
            Hire Your Swarm
          </Link>
          <Link href="/docs/investor_onepager.md" className="border border-slate-800 hover:bg-slate-900 text-slate-300 text-lg font-bold px-12 py-5 rounded-2xl transition-all">
            Investor One-Pager
          </Link>
        </div>
      </div>
    </div>
  );
}
