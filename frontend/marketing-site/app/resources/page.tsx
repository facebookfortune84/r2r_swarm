'use client';

import React, { useState, useEffect } from 'react';
import { ExternalLink, Zap, Mic, CreditCard, Cloud, Shield } from 'lucide-react';

const iconMap: any = {
  Zap: <Zap className="w-6 h-6 text-yellow-400" />,
  Mic: <Mic className="w-6 h-6 text-emerald-400" />,
  CreditCard: <CreditCard className="w-6 h-6 text-blue-400" />,
  Cloud: <Cloud className="w-6 h-6 text-cyan-400" />,
  Shield: <Shield className="w-6 h-6 text-purple-400" />,
};

export default function ResourcesPage() {
  const [recs, setRecs] = useState<any[]>([]);

  useEffect(() => {
    fetch('/api/v1/affiliates/recommendations')
      .then(res => res.json())
      .then(data => setRecs(data));
  }, []);

  return (
    <div className="bg-slate-950 min-h-screen text-white pt-32 pb-20 px-4">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-16">
          <h1 className="text-5xl font-black mb-4">Swarm Approved <span className="text-blue-500 italic">Tools</span></h1>
          <p className="text-xl text-slate-400 max-w-2xl mx-auto">
            The same professional-grade resources we use to power the Realms2Riches Swarm.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {recs.map((rec) => (
            <div key={rec.id} className="bg-slate-900 border border-slate-800 rounded-3xl p-8 hover:border-blue-500/50 transition-all group">
              <div className="flex justify-between items-start mb-6">
                <div className="w-12 h-12 bg-slate-950 rounded-xl border border-slate-800 flex items-center justify-center">
                  {iconMap[rec.icon] || <Zap className="w-6 h-6 text-blue-400" />}
                </div>
                <a href={rec.url} target="_blank" rel="noopener noreferrer" className="text-slate-500 hover:text-white transition-colors">
                  <ExternalLink className="w-5 h-5" />
                </a>
              </div>
              
              <h3 className="text-2xl font-bold mb-4">{rec.name}</h3>
              
              <div className="space-y-4 text-sm">
                <div>
                  <span className="text-blue-400 font-bold uppercase tracking-widest text-[10px]">Best For</span>
                  <p className="text-slate-300">{rec.who_its_for}</p>
                </div>
                <div>
                  <span className="text-emerald-400 font-bold uppercase tracking-widest text-[10px]">Why We Love It</span>
                  <p className="text-slate-300">{rec.why_useful}</p>
                </div>
                <div className="pt-4 border-t border-slate-800 italic text-slate-400 text-xs">
                  {rec.complement_swarm}
                </div>
              </div>

              <a 
                href={rec.url} 
                target="_blank" 
                rel="noopener noreferrer"
                className="mt-8 w-full block text-center py-3 bg-white text-black font-black rounded-xl hover:bg-blue-500 hover:text-white transition-all"
              >
                Get the Tool
              </a>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
