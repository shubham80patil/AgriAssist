import React from 'react';
import { Leaf, Sprout, Sparkles, Mic, Brain, ShieldCheck } from 'lucide-react';

const HeroSection = ({ language }) => {
  return (
    <section className="relative overflow-hidden bg-gradient-to-br from-green-700 via-green-800 to-green-900 text-white py-12 sm:py-16 lg:py-20">
      {/* Decorative background shapes */}
      <div className="absolute inset-0 opacity-10 pointer-events-none overflow-hidden">
        <Leaf className="absolute -top-10 -right-10 w-64 h-64 text-green-300 transform rotate-45" />
        <Sprout className="absolute bottom-0 -left-12 w-56 h-56 text-green-200 transform -rotate-12" />
        <div className="absolute top-1/2 left-1/3 w-96 h-96 bg-green-500 rounded-full blur-3xl opacity-20"></div>
      </div>

      <div className="relative max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        {/* Badge */}
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/10 backdrop-blur-md border border-white/20 text-green-100 text-xs sm:text-sm font-medium mb-6 shadow-sm">
          <Sparkles className="w-4 h-4 text-yellow-300 animate-spin" style={{ animationDuration: '6s' }} />
          <span>Multilingual AI Research Prototype • IndicBERT Powered</span>
        </div>

        {/* Heading */}
        <h1 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-extrabold tracking-tight text-white leading-tight">
          Your Smart <span className="text-green-300 underline decoration-green-400 decoration-wavy decoration-2 underline-offset-8">Agricultural</span> Assistant
        </h1>

        {/* Subheading */}
        <p className="mt-5 max-w-2xl mx-auto text-base sm:text-lg md:text-xl text-green-100/90 leading-relaxed font-light">
          Ask your farming questions in <span className="font-semibold text-white">Hindi</span> or <span className="font-semibold text-white">Kannada</span> and get AI-powered agricultural guidance tailored to your crops.
        </p>

        {/* Feature Highlights Pills */}
        <div className="mt-8 flex flex-wrap items-center justify-center gap-3 sm:gap-4 text-xs sm:text-sm">
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-green-950/40 border border-green-500/30 text-green-200">
            <Mic className="w-4 h-4 text-green-400" />
            <span>Voice & Speech Recognition</span>
          </div>
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-green-950/40 border border-green-500/30 text-green-200">
            <Brain className="w-4 h-4 text-sky-300" />
            <span>IndicBERT NLU Engine</span>
          </div>
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-green-950/40 border border-green-500/30 text-green-200">
            <ShieldCheck className="w-4 h-4 text-emerald-300" />
            <span>Domain-Specific Crop Advice</span>
          </div>
        </div>
      </div>
    </section>
  );
};

export default HeroSection;
