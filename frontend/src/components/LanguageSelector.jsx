import React from 'react';
import { Languages } from 'lucide-react';
import { LANGUAGES } from '../utils/constants';

const LanguageSelector = ({ language, setLanguage, className = '' }) => {
  return (
    <div className={`inline-flex items-center gap-1.5 p-1 bg-slate-100 rounded-xl border border-slate-200/80 shadow-inner ${className}`}>
      <div className="hidden sm:flex items-center px-2 text-slate-500">
        <Languages className="w-4 h-4 mr-1 text-agri-green-700" />
        <span className="text-xs font-semibold uppercase tracking-wider">भाषा / ಭಾಷೆ</span>
      </div>

      {Object.values(LANGUAGES).map((lang) => {
        const isActive = language === lang.code;
        return (
          <button
            key={lang.code}
            type="button"
            onClick={() => setLanguage(lang.code)}
            aria-pressed={isActive}
            className={`flex items-center gap-1.5 px-3.5 py-1.5 text-xs sm:text-sm font-semibold rounded-lg transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-agri-green-500/50 ${
              isActive
                ? 'bg-agri-green-700 text-white shadow-sm font-bold'
                : 'text-slate-700 hover:text-agri-green-800 hover:bg-white/80'
            }`}
          >
            <span>{lang.nativeName}</span>
            <span className={`text-[11px] ${isActive ? 'text-green-100' : 'text-slate-400'}`}>
              ({lang.name})
            </span>
          </button>
        );
      })}
    </div>
  );
};

export default LanguageSelector;
