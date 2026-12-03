import React, { useState } from 'react';
import { Sprout, Menu, X, Info, Home, Sparkles } from 'lucide-react';
import LanguageSelector from './LanguageSelector';

const Navbar = ({ language, setLanguage, onOpenAbout }) => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [logoError, setLogoError] = useState(false);

  return (
    <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-slate-200/80 shadow-sm transition-all">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Brand Logo & Name */}
          <div className="flex items-center gap-3">
            <a href="#" className="flex items-center gap-2.5 group">
              {!logoError ? (
                <img
                  src="/logo.png"
                  alt="AgriAssist Logo"
                  onError={() => setLogoError(true)}
                  className="h-14 w-auto object-contain transition-transform duration-200 group-hover:scale-105"
                />
              ) : (
                <div className="w-10 h-10 rounded-xl bg-agri-green-800 text-white flex items-center justify-center shadow-sm">
                  <Sprout className="w-6 h-6 text-agri-green-300" />
                </div>
              )}
              <div className="flex flex-col">
                <span className="text-xl sm:text-2xl font-black tracking-tight text-agri-green-800 group-hover:text-agri-green-700">
                  Agri<span className="text-agri-blue-600">Assist</span>
                </span>
                <span className="text-[10px] font-semibold text-slate-500 uppercase tracking-widest -mt-1 hidden sm:block">
                  Smart Farming Advisory
                </span>
              </div>
            </a>
          </div>

          {/* Center Navigation Links (Desktop) */}
          <nav className="hidden md:flex items-center space-x-1 lg:space-x-2">
            <a
              href="#query-section"
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium text-slate-700 hover:text-agri-green-800 hover:bg-agri-green-50 transition-colors"
            >
              <Home className="w-4 h-4 text-agri-green-700" />
              <span>Home</span>
            </a>
            <a
              href="#features-section"
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium text-slate-700 hover:text-agri-green-800 hover:bg-agri-green-50 transition-colors"
            >
              <Sparkles className="w-4 h-4 text-agri-blue-600" />
              <span>Features</span>
            </a>
            <button
              type="button"
              onClick={onOpenAbout}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium text-slate-700 hover:text-agri-green-800 hover:bg-agri-green-50 transition-colors"
            >
              <Info className="w-4 h-4 text-agri-green-700" />
              <span>About</span>
            </button>
          </nav>

          {/* Right Section: Language Selector + Mobile Menu Toggle */}
          <div className="flex items-center gap-3">
            <div className="hidden sm:block">
              <LanguageSelector language={language} setLanguage={setLanguage} />
            </div>

            {/* Mobile Hamburger Button */}
            <button
              type="button"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="md:hidden p-2 rounded-lg text-slate-600 hover:text-slate-900 hover:bg-slate-100 focus:outline-none focus:ring-2 focus:ring-agri-green-500"
              aria-label="Toggle Navigation Menu"
            >
              {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Dropdown Menu */}
      {mobileMenuOpen && (
        <div className="md:hidden border-t border-slate-200 bg-white px-4 pt-3 pb-5 space-y-3 shadow-lg">
          <div className="sm:hidden pb-2 border-b border-slate-100 flex justify-center">
            <LanguageSelector language={language} setLanguage={setLanguage} />
          </div>
          <div className="grid gap-1 pt-1">
            <a
              href="#query-section"
              onClick={() => setMobileMenuOpen(false)}
              className="flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-base font-medium text-slate-700 hover:bg-agri-green-50 hover:text-agri-green-800"
            >
              <Home className="w-5 h-5 text-agri-green-700" />
              <span>Home</span>
            </a>
            <a
              href="#features-section"
              onClick={() => setMobileMenuOpen(false)}
              className="flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-base font-medium text-slate-700 hover:bg-agri-green-50 hover:text-agri-green-800"
            >
              <Sparkles className="w-5 h-5 text-agri-blue-600" />
              <span>Features</span>
            </a>
            <button
              type="button"
              onClick={() => {
                setMobileMenuOpen(false);
                if (onOpenAbout) onOpenAbout();
              }}
              className="flex items-center gap-2.5 w-full text-left px-3 py-2.5 rounded-lg text-base font-medium text-slate-700 hover:bg-agri-green-50 hover:text-agri-green-800"
            >
              <Info className="w-5 h-5 text-agri-green-700" />
              <span>About AgriAssist</span>
            </button>
          </div>
        </div>
      )}
    </header>
  );
};

export default Navbar;
