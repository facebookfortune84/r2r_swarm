'use client';

import React, { useState, useEffect } from 'react';
import { ShoppingBag, Star, Zap, Wrench, FileCode, Check } from 'lucide-react';

export default function MarketplacePage() {
  const [items, setItems] = useState<any[]>([]);
  const [category, setCategory] = useState<string>('all');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const fetchCatalog = async () => {
      const url = category === 'all' ? '/api/v1/billing/catalog' : `/api/v1/billing/catalog?category=${category}`;
      const res = await fetch(url);
      const data = await res.json();
      setItems(data);
    };
    fetchCatalog();
  }, [category]);

  const handlePurchase = async (priceId: string) => {
    setLoading(true);
    try {
      const response = await fetch('/api/v1/billing/checkout/session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ price_id: priceId }),
      });
      const data = await response.json();
      if (data.checkout_url) window.location.href = data.checkout_url;
    } finally {
      setLoading(false);
    }
  };

  const categories = [
    { id: 'all', name: 'All Products', icon: <ShoppingBag className="w-4 h-4" /> },
    { id: 'saas', name: 'Subscriptions', icon: <Zap className="w-4 h-4" /> },
    { id: 'service', name: 'Services', icon: <Wrench className="w-4 h-4" /> },
    { id: 'template', name: 'Templates', icon: <FileCode className="w-4 h-4" /> },
  ];

  return (
    <div className="bg-slate-950 min-h-screen text-white pt-32 pb-20 px-4">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-16">
          <h1 className="text-5xl font-black mb-4 tracking-tight">The Swarm <span className="text-blue-500">Marketplace</span></h1>
          <p className="text-xl text-slate-400">Professional agents, bespoke services, and proven configurations.</p>
        </div>

        {/* Filter Bar */}
        <div className="flex flex-wrap justify-center gap-4 mb-12">
          {categories.map((cat) => (
            <button
              key={cat.id}
              onClick={() => setCategory(cat.id)}
              className={`flex items-center gap-2 px-6 py-2.5 rounded-full text-sm font-bold border transition-all ${
                category === cat.id ? 'bg-blue-600 border-blue-500 text-white' : 'bg-slate-900 border-slate-800 text-slate-400 hover:border-slate-600'
              }`}
            >
              {cat.icon} {cat.name}
            </button>
          ))}
        </div>

        {/* Product Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {items.map((item) => (
            <div key={item.id} className="bg-slate-900 border border-slate-800 rounded-3xl p-8 flex flex-col hover:border-slate-600 transition-all group">
              <div className="mb-6">
                <div className="text-blue-500 text-xs font-black uppercase tracking-widest mb-2">{item.category}</div>
                <h3 className="text-2xl font-bold mb-2 group-hover:text-blue-400 transition-colors">{item.name}</h3>
                <p className="text-slate-400 text-sm leading-relaxed">{item.description}</p>
              </div>

              <div className="mb-8 space-y-3 flex-grow">
                {item.benefits.map((benefit: string, i: number) => (
                  <div key={i} className="flex items-center gap-3 text-sm text-slate-300">
                    <Check className="w-4 h-4 text-emerald-500" />
                    <span>{benefit}</span>
                  </div>
                ))}
              </div>

              <div className="pt-6 border-t border-slate-800 flex items-center justify-between">
                <div>
                  <div className="text-3xl font-black">${item.price}</div>
                  <div className="text-slate-500 text-xs font-bold">{item.interval ? `per ${item.interval}` : 'one-time purchase'}</div>
                </div>
                <button 
                  onClick={() => handlePurchase(item.stripe_price_id)}
                  disabled={loading}
                  className="bg-white text-black font-black px-6 py-3 rounded-xl hover:bg-blue-500 hover:text-white transition-all disabled:opacity-50"
                >
                  {item.cta_text}
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
