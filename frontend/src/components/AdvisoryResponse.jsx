import React from 'react';
import { Leaf, AlertTriangle, Globe } from 'lucide-react';
import LoadingSpinner from './LoadingSpinner';

const AdvisoryResponse = ({ response, language, isLoading }) => {
  if (isLoading && !response) {
    return (
      <div className="bg-white rounded-2xl shadow-md border border-slate-200 p-8">
        <div className="flex items-center gap-2 mb-4">
          <Leaf className="w-6 h-6 text-agri-green-700" />
          <h2 className="text-xl font-bold text-agri-green-800">Agricultural Advisory</h2>
        </div>
        <LoadingSpinner message="Generating agricultural advice..." size="lg" />
      </div>
    );
  }

  if (!response) return null;

  // Format the response text into readable paragraphs
  const formatResponse = (text) => {
    if (!text) return null;

    return text.split('\n').map((line, idx) => {
      const trimmed = line.trim();
      if (!trimmed) return <br key={idx} />;

      // Handle bold markers **text**
      const parts = trimmed.split(/(\*\*.*?\*\*)/g).map((part, pIdx) => {
        if (part.startsWith('**') && part.endsWith('**')) {
          return (
            <strong key={pIdx} className="font-bold text-agri-green-800">
              {part.slice(2, -2)}
            </strong>
          );
        }
        return part;
      });

      // Handle bullet points
      if (trimmed.startsWith('- ') || trimmed.startsWith('• ') || trimmed.match(/^\d+\.\s/)) {
        return (
          <li key={idx} className="ml-4 mb-1 text-slate-700 leading-relaxed">
            {parts}
          </li>
        );
      }

      // Handle section headers (lines ending with :)
      if (trimmed.endsWith(':') && trimmed.length < 80) {
        return (
          <h4 key={idx} className="font-bold text-agri-green-800 mt-4 mb-2 text-base">
            {parts}
          </h4>
        );
      }

      return (
        <p key={idx} className="text-slate-700 leading-relaxed mb-2">
          {parts}
        </p>
      );
    });
  };

  const langLabel = language === 'hi' ? 'हिंदी' : 'ಕನ್ನಡ';

  return (
    <div className="bg-white rounded-2xl shadow-md border border-slate-200 overflow-hidden">
      {/* Header */}
      <div className="bg-agri-green-50 px-6 py-4 border-b border-agri-green-100 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Leaf className="w-6 h-6 text-agri-green-700" />
          <h2 className="text-xl font-bold text-agri-green-800">🌾 Agricultural Advisory</h2>
        </div>
        <div className="flex items-center gap-1.5 px-3 py-1 bg-agri-green-100 rounded-full text-xs font-semibold text-agri-green-700 border border-agri-green-200">
          <Globe className="w-3.5 h-3.5" />
          {langLabel}
        </div>
      </div>

      {/* Response Content */}
      <div className="p-6 border-l-4 border-agri-green-600">
        <div className="prose prose-sm max-w-none">
          {formatResponse(response)}
        </div>
      </div>

      {/* Safety Disclaimer */}
      <div className="px-6 py-4 bg-amber-50 border-t border-amber-100">
        <div className="flex items-start gap-2.5">
          <AlertTriangle className="w-5 h-5 text-amber-500 mt-0.5 flex-shrink-0" />
          <p className="text-sm text-amber-800 leading-relaxed">
            <strong>Disclaimer:</strong> This is AI-generated guidance. For critical crop issues,
            please consult your local agricultural expert or Krishi Vigyan Kendra (KVK).
            Do not rely solely on AI recommendations for pesticide usage or disease treatment.
          </p>
        </div>
      </div>
    </div>
  );
};

export default AdvisoryResponse;

