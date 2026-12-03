import React, { useState } from 'react';
import { Send, Loader2 } from 'lucide-react';
import { LANGUAGES } from '../utils/constants';

const TextInput = ({ language, onSubmitQuery, isLoading }) => {
  const [text, setText] = useState('');

  const langConfig = LANGUAGES[language] || LANGUAGES.hi;

  const handleSubmit = (e) => {
    e.preventDefault();
    if (text.trim() && !isLoading) {
      onSubmitQuery(text.trim());
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-semibold text-slate-700 mb-2">
          Type your agricultural question in {langConfig.nativeName} ({langConfig.name})
        </label>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={langConfig.placeholder}
          rows={5}
          className="w-full px-4 py-3 border border-slate-300 rounded-xl text-slate-800 text-base placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-agri-green-500 focus:border-transparent resize-y transition-shadow"
        />
        <div className="flex justify-between items-center mt-1.5">
          <p className="text-xs text-slate-400">
            {text.length > 0 ? `${text.length} characters` : 'Enter your farming query above'}
          </p>
        </div>
      </div>

      {/* Sample Queries */}
      {text.length === 0 && (
        <div className="space-y-2">
          <p className="text-xs text-slate-500 font-medium">Try a sample query:</p>
          <div className="flex flex-wrap gap-2">
            {langConfig.sampleQueries?.slice(0, 3).map((sample, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => setText(sample)}
                className="text-xs px-3 py-1.5 bg-agri-green-50 text-agri-green-700 rounded-lg border border-agri-green-200 hover:bg-agri-green-100 transition-colors text-left"
              >
                {sample.length > 50 ? sample.slice(0, 50) + '...' : sample}
              </button>
            ))}
          </div>
        </div>
      )}

      <button
        type="submit"
        disabled={!text.trim() || isLoading}
        className="w-full flex items-center justify-center gap-2 px-6 py-3.5 bg-agri-green-600 text-white rounded-xl font-bold text-base hover:bg-agri-green-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed shadow-md hover:shadow-lg"
      >
        {isLoading ? (
          <>
            <Loader2 className="w-5 h-5 animate-spin" />
            Processing your query...
          </>
        ) : (
          <>
            <Send className="w-5 h-5" />
            Analyze Query
          </>
        )}
      </button>
    </form>
  );
};

export default TextInput;

