'use client';

import React, { useState } from 'react';
import { Check, Zap, Shield, Users, Mic, BarChart } from 'lucide-react';

const plans = [
  {
    id: 'starter',
    name: 'Starter Swarm',
    price: 49,
    description: 'Perfect for solopreneurs and rapid prototyping.',
    agents: 3,
    meetings: 5,
    outreach: '1,000',
    features: ['Groq Fast Models', 'Basic Tool Registry', '1 Workspace', 'Email Support'],
    cta: 'Hire Your First Agent',
    highlight: false,
  },
  {
    id: 'pro',
    name: 'Professional Swarm',
    price: 149,
    description: 'The complete AI virtual office for growing businesses.',
    agents: 10,
    meetings: 25,
    outreach: '10,000',
    features: ['Groq Smart Models', 'Full Tool Registry', 'Voice Meetings (ElevenLabs)', '3 Workspaces', 'Priority Support'],
    cta: 'Scale Your Workforce',
    highlight: true,
  },
  {
    id: 'agency',
    name: 'Agency Swarm',
    price: 499,
    description: 'Unleash a massive swarm for client operations.',
    agents: 50,
    meetings: 100,
    outreach: '100,000',
    features: ['Multi-Client Workspaces', 'Custom Agent Roles', 'White-label Reports', 'Unlimited Workspaces', 'Success Manager'],
    cta: 'Launch Your Swarm',
    highlight: false,
  },
];

export default function PricingPage() {
  const [loading, setLoading] = useState<string | null>(null);

  const handleSubscribe = async (priceId: string) => {
    setLoading(priceId);
    try {
      // In a real app, you'd fetch the price_id from the backend /products endpoint
      // For this UX demo, we use the plan ID and the backend handles the mapping or expects a real Stripe price ID
      const response = await fetch('/api/v1/billing/checkout/session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ price_id: priceId }),
      });
      const data = await response.json();
      if (data.checkout_url) {
        window.location.href = data.checkout_url;
      }
    } catch (error) {
      console.error('Checkout error:', error);
    } finally {
      setLoading(null);
    }
  };

  return (
    <div className="bg-slate-950 text-white min-h-screen py-20 px-4">
      <div className="max-w-7xl mx-auto text-center mb-16">
        <h1 className="text-5xl md:text-6xl font-bold mb-6 bg-gradient-to-r from-blue-400 to-emerald-400 bg-clip-text text-transparent">
          Hire Your Autonomous AI Workforce
        </h1>
        <p className="text-xl text-slate-400 max-w-3xl mx-auto">
          Scale your company without the overhead. Real roles, real tools, real-time voice meetings.
          Choose the swarm that fits your mission.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-6xl mx-auto">
        {plans.map((plan) => (
          <div 
            key={plan.id}
            className={`relative rounded-2xl p-8 border ${
              plan.highlight ? 'border-blue-500 bg-slate-900 shadow-2xl scale-105 z-10' : 'border-slate-800 bg-slate-950'
            } transition-all duration-300 hover:border-slate-600`}
          >
            {plan.highlight && (
              <span className="absolute -top-4 left-1/2 -translate-x-1/2 bg-blue-500 text-white px-4 py-1 rounded-full text-sm font-bold uppercase">
                Most Popular
              </span>
            )}
            <div className="mb-8">
              <h2 className="text-2xl font-bold mb-2">{plan.name}</h2>
              <div className="flex items-baseline gap-1 mb-4">
                <span className="text-4xl font-bold">${plan.price}</span>
                <span className="text-slate-400">/mo</span>
              </div>
              <p className="text-slate-400 text-sm leading-relaxed">{plan.description}</p>
            </div>

            <div className="space-y-4 mb-8">
              <div className="flex items-center gap-3 text-sm">
                <Users className="w-4 h-4 text-blue-400" />
                <span>{plan.agents} Active Agents</span>
              </div>
              <div className="flex items-center gap-3 text-sm">
                <Mic className="w-4 h-4 text-blue-400" />
                <span>{plan.meetings} Voice Meetings / mo</span>
              </div>
              <div className="flex items-center gap-3 text-sm">
                <Zap className="w-4 h-4 text-blue-400" />
                <span>{plan.outreach} Monthly Outreach</span>
              </div>
              <hr className="border-slate-800" />
              {plan.features.map((feature) => (
                <div key={feature} className="flex items-center gap-3 text-sm">
                  <Check className="w-4 h-4 text-emerald-400" />
                  <span>{feature}</span>
                </div>
              ))}
            </div>

            <button
              onClick={() => handleSubscribe(plan.id)}
              disabled={loading === plan.id}
              className={`w-full py-4 rounded-xl font-bold transition-all ${
                plan.highlight 
                  ? 'bg-blue-600 hover:bg-blue-500 text-white shadow-lg shadow-blue-900/20' 
                  : 'bg-slate-800 hover:bg-slate-700 text-white'
              } disabled:opacity-50`}
            >
              {loading === plan.id ? 'Connecting...' : plan.cta}
            </button>
          </div>
        ))}
      </div>

      <div className="mt-20 max-w-4xl mx-auto border-t border-slate-800 pt-16">
        <h3 className="text-3xl font-bold text-center mb-12">Frequently Asked Questions</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 text-left">
          {[
            { q: "What is an AI Swarm?", a: "A swarm is a group of specialized AI agents working together using professional playbooks and tools to achieve your business goals." },
            { q: "How do voice meetings work?", a: "You can hop into a real-time call with your agents. They use ElevenLabs for low-latency, human-like voice and can be interrupted mid-sentence just like a real meeting." },
            { q: "Can I create custom roles?", a: "Yes, Pro and Agency plans allow you to use the Role Factory to design custom agents tailored to your specific industry." },
            { q: "Is there a limit on RAG storage?", a: "Each plan comes with a generous amount of vector storage for your company knowledge base, ranging from 500MB to 1TB for Enterprise." }
          ].map((faq, i) => (
            <div key={i}>
              <h4 className="font-bold mb-2 text-blue-400">{faq.q}</h4>
              <p className="text-slate-400 text-sm leading-relaxed">{faq.a}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
