'use client';

import React from 'react';
import Link from 'next/link';
import { UserPlus, Database, Rocket, Coffee } from 'lucide-react';

export default function HowItWorks() {
  const steps = [
    {
      icon: <UserPlus className="w-8 h-8 text-blue-400" />,
      title: "1. Design the Role",
      description: "Use the Role Factory to simulate an interview. Define goals, tools, and persona traits. Whether it's a 'Growth-Obsessed SDR' or a 'Strict Compliance DPO', the swarm adapts to your needs."
    },
    {
      icon: <Database className="w-8 h-8 text-emerald-400" />,
      title: "2. Feed the Memory",
      description: "Upload docs, PDFs, or URLs. Our RAG system ensures every agent is trained on your specific technical stack, legal requirements, and brand guidelines. Multi-tenant security keeps your data isolated."
    },
    {
      icon: <Rocket className="w-8 h-8 text-purple-400" />,
      title: "3. Launch the Mission",
      description: "Dispatch complex goals. The Sovereign Orchestrator breaks tasks down, assigns roles, and coordinates execution. Watch the meeting logs as agents debate and finalize deliverables."
    },
    {
      icon: <Coffee className="w-8 h-8 text-amber-400" />,
      title: "4. Join the Meeting",
      description: "Hop into real-time voice conferences. Interject, redirect, or just listen in as your virtual software company executes your vision. Human-in-the-loop, AI-on-the-tap."
    }
  ];

  return (
    <div className="bg-slate-950 text-white pt-32 pb-20 px-4">
      <div className="max-w-4xl mx-auto text-center mb-20">
        <h1 className="text-5xl md:text-6xl font-black mb-6 tracking-tight">The Lifecycle of a Swarm</h1>
        <p className="text-xl text-slate-400 font-medium">From blueprint to production in record time.</p>
      </div>

      <div className="max-w-5xl mx-auto space-y-12">
        {steps.map((step, i) => (
          <div key={i} className="flex flex-col md:flex-row gap-8 items-start p-10 rounded-3xl bg-slate-900/50 border border-slate-800 hover:border-blue-500/30 transition-all group">
            <div className="shrink-0 w-16 h-16 rounded-2xl bg-slate-950 border border-slate-800 flex items-center justify-center group-hover:scale-110 transition-transform">
              {step.icon}
            </div>
            <div>
              <h3 className="text-2xl font-bold mb-4">{step.title}</h3>
              <p className="text-slate-400 leading-relaxed text-lg">{step.description}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-20 text-center">
        <Link href="/pricing" className="bg-blue-600 hover:bg-blue-500 text-white text-xl font-bold px-10 py-5 rounded-2xl transition-all shadow-xl shadow-blue-900/20 inline-block">
          Ready to Deploy? View Plans
        </Link>
      </div>
    </div>
  );
}
