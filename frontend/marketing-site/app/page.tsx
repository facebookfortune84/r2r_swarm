'use client';

import React, { useEffect } from 'react';
import Link from 'next/link';
import { Mic, Zap, Users, Code, ArrowRight, Play } from 'lucide-react';
import { useSpotifyPixel } from './lib/spotify';

export default function LandingPage() {
  const { trackView, trackLead } = useSpotifyPixel();

  useEffect(() => {
    trackView('home');
  }, [trackView]);

  return (
    <div className="text-white">
      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4">
        <div className="max-w-7xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 bg-blue-500/10 border border-blue-500/20 px-4 py-1.5 rounded-full text-blue-400 text-sm font-bold mb-8">
            <Zap className="w-4 h-4 fill-current" />
            <span>Now with Groq-powered Ultra-Low Latency</span>
          </div>
          <h1 className="text-6xl md:text-8xl font-black mb-8 tracking-tighter leading-none">
            Hire a <span className="bg-gradient-to-r from-blue-500 to-emerald-500 bg-clip-text text-transparent">Virtual Software Company</span>
          </h1>
          <p className="text-xl md:text-2xl text-slate-400 max-w-3xl mx-auto mb-12 font-medium">
            Realms2Riches Swarm is an autonomous multi-agent workforce that plans, codes, and sells for you. 
            Join live voice meetings with your AI team and witness end-to-end execution.
          </p>
          <div className="flex flex-col md:flex-row gap-6 justify-center items-center">
            <Link 
              href="/pricing" 
              onClick={() => trackLead('hero_cta')}
              className="bg-blue-600 hover:bg-blue-500 text-white text-xl font-black px-10 py-5 rounded-2xl transition-all shadow-2xl shadow-blue-900/40 flex items-center gap-3 group"
            >
              Start Your Swarm <ArrowRight className="w-6 h-6 group-hover:translate-x-1 transition-transform" />
            </Link>
            <Link href="/how-it-works" className="text-slate-300 hover:text-white font-bold flex items-center gap-2 py-4">
              <Play className="w-5 h-5 fill-current" /> See it in action
            </Link>
          </div>
        </div>
      </section>

      {/* Feature Grid: The "Flagship" Demo */}
      <section className="py-24 bg-slate-900/50 border-y border-slate-900 px-4">
        <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">
          <div>
            <h2 className="text-4xl md:text-5xl font-bold mb-8 tracking-tight">
              Talk to your agents in <br />
              <span className="text-blue-500 italic">Real-Time.</span>
            </h2>
            <div className="space-y-6">
              {[
                { icon: <Mic className="text-emerald-400" />, t: "Barge-In Capabilities", d: "Interrupt your agents mid-sentence to redirect goals or ask for clarifications. No lag, just conversation." },
                { icon: <Users className="text-blue-400" />, t: "Multi-Agent Conferences", d: "Watch your Senior Engineer debate with your Growth Marketer. Collaborative intelligence at scale." },
                { icon: <Code className="text-purple-400" />, t: "Direct Repository Access", d: "Agents scan your code, generate specs, and execute commits directly to your GitHub repo." }
              ].map((f, i) => (
                <div key={i} className="flex gap-4 p-6 rounded-2xl bg-slate-950 border border-slate-800 hover:border-slate-700 transition-all">
                  <div className="shrink-0 w-12 h-12 rounded-xl bg-slate-900 flex items-center justify-center">
                    {f.icon}
                  </div>
                  <div>
                    <h4 className="font-bold text-lg mb-1">{f.t}</h4>
                    <p className="text-slate-400 text-sm leading-relaxed">{f.d}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
          <div className="relative aspect-video rounded-3xl overflow-hidden border border-slate-800 bg-slate-950 shadow-2xl group">
            {/* Visual placeholder for voice meeting UI demo */}
            <div className="absolute inset-0 flex items-center justify-center bg-gradient-to-br from-blue-900/20 to-emerald-900/20">
              <div className="flex gap-4">
                {[1, 2, 3].map(i => (
                  <div key={i} className="w-12 h-12 bg-blue-500 rounded-full animate-pulse flex items-center justify-center opacity-50" style={{ animationDelay: `${i * 0.2}s` }}>
                    <div className="w-6 h-6 bg-blue-400 rounded-full" />
                  </div>
                ))}
              </div>
            </div>
            <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity bg-slate-950/40">
               <button className="bg-white text-black font-black px-8 py-4 rounded-full flex items-center gap-2">
                 Watch the Demo
               </button>
            </div>
          </div>
        </div>
      </section>

      {/* Trust & CTA */}
      <section className="py-24 px-4 text-center">
        <h2 className="text-4xl font-bold mb-12 tracking-tight">Ready to de-risk your growth?</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto mb-16">
          <div className="p-8 rounded-3xl bg-slate-900 border border-slate-800">
            <div className="text-4xl font-black text-blue-500 mb-2">0</div>
            <p className="text-slate-400 font-bold uppercase tracking-widest text-xs">Payroll Overhead</p>
          </div>
          <div className="p-8 rounded-3xl bg-slate-900 border border-slate-800">
            <div className="text-4xl font-black text-emerald-500 mb-2">24/7</div>
            <p className="text-slate-400 font-bold uppercase tracking-widest text-xs">Swarm Availability</p>
          </div>
          <div className="p-8 rounded-3xl bg-slate-900 border border-slate-800">
            <div className="text-4xl font-black text-purple-500 mb-2">100%</div>
            <p className="text-slate-400 font-bold uppercase tracking-widest text-xs">Ownership of Code</p>
          </div>
        </div>
        <Link href="/pricing" className="bg-white text-black text-xl font-black px-12 py-6 rounded-2xl hover:scale-105 transition-all inline-block shadow-2xl">
          Get Started Risk-Free
        </Link>
      </section>
    </div>
  );
}
