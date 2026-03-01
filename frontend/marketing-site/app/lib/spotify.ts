'use client';

import React, { createContext, useContext, useEffect, useCallback } from 'react';
import Script from 'next/script';

const PIXEL_ID = process.env.NEXT_PUBLIC_SPOTIFY_PIXEL_ID;
const EVENTS_CONFIG = JSON.parse(process.env.NEXT_PUBLIC_SPOTIFY_EVENTS_CONFIG || '{}');

interface SpotifyPixelContext {
  track: (eventName: string, data?: any) => void;
  trackView: (pageName?: string) => void;
  trackLead: (email?: string, value?: number) => void;
  trackSignup: (userId?: string) => void;
  trackCheckout: (value: number, currency: string) => void;
  trackPurchase: (value: number, currency: string, transactionId: string) => void;
}

const SpotifyContext = createContext<SpotifyPixelContext | null>(null);

export const SpotifyPixelProvider = ({ children }: { children: React.ReactNode }) => {
  const track = useCallback((eventName: string, data: any = {}) => {
    if (typeof window !== 'undefined' && (window as any)['spotify-pixel']) {
      const configParams = EVENTS_CONFIG[eventName] || {};
      (window as any)['spotify-pixel'].track(eventName, { 
        ...configParams,
        ...data, 
        pixelId: PIXEL_ID 
      });
    }
  }, []);

  const trackView = (pageName?: string) => track('view', { page: pageName || 'landing' });
  const trackLead = (email?: string, value?: number) => track('lead', { email, value });
  const trackSignup = (userId?: string) => track('signup', { external_id: userId });
  const trackCheckout = (value: number, currency: string) => track('checkout', { value, currency });
  const trackPurchase = (value: number, currency: string, transactionId: string) => 
    track('purchase', { value, currency, transaction_id: transactionId });

  return (
    <SpotifyContext.Provider value={{ track, trackView, trackLead, trackSignup, trackCheckout, trackPurchase }}>
      <Script
        id="spotify-pixel-loader"
        strategy="afterInteractive"
        dangerouslySetInnerHTML={{
          __html: `
            (function(w, d){
              var id='spotify-pixel';
              var n=w[id]=w[id]||{};
              n.methods=['track','identify','alias'];
              n.factory=function(t){
                return function(){
                  var args=Array.prototype.slice.call(arguments);
                  args.unshift(t);
                  n.push(args);
                  return n;
                };
              };
              for(var i=0;i<n.methods.length;i++){
                var key=n.methods[i];
                n[key]=n.factory(key);
              }
              n.load=function(id,t){
                if(d.getElementById(id)) return;
                var js=d.createElement("script");
                js.id=id;
                js.async=true;
                js.src="https://pixel.spotify.com/pixel.js";
                var f=d.getElementsByTagName("script")[0];
                f.parentNode.insertBefore(js,f);
                n._load=t;
              };
              n.load(id);
              n.track('view', {pixelId: '${PIXEL_ID}'});
            })(window, document);
          `,
        }}
      />
      {children}
    </SpotifyContext.Provider>
  );
};

export const useSpotifyPixel = () => {
  const context = useContext(SpotifyContext);
  if (!context) {
    throw new Error('useSpotifyPixel must be used within a SpotifyPixelProvider');
  }
  return context;
};

