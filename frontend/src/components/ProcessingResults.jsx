import React from 'react';
import { FileText, Wand2, Brain, Target, Tags, AlertTriangle, CheckCircle, XCircle } from 'lucide-react';
import LoadingSpinner from './LoadingSpinner';
import { getIntentInfo } from '../utils/constants';

const ResultCard = ({ icon: Icon, title, children, className = '' }) => (
  <div className={`bg-white rounded-xl shadow-md border border-slate-200 p-6 ${className}`}>
    <div className="flex items-center gap-2 mb-3">
      <Icon className="w-5 h-5 text-agri-green-700" />
      <h3 className="text-sm font-bold text-slate-800 uppercase tracking-wide">{title}</h3>
    </div>
    {children}
  </div>
);

const ProcessingResults = ({ results, isLoading }) => {
  if (isLoading && !results) {
    return (
      <div className="space-y-4">
        <h2 className="text-xl font-bold text-slate-800 flex items-center gap-2">
          <Target className="w-6 h-6 text-agri-green-700" />
          Analysis Results
        </h2>
        <LoadingSpinner message="Analyzing your query..." size="lg" />
      </div>
    );
  }

  if (!results) return null;

  const { original, preprocessed, intent, entities, indicbert_status } = results;
  const intentInfo = getIntentInfo(intent?.label);

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-bold text-slate-800 flex items-center gap-2">
        <Target className="w-6 h-6 text-agri-green-700" />
        Analysis Results
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Original Query */}
        <ResultCard icon={FileText} title="Original Query">
          <p className="text-slate-700 bg-slate-50 rounded-lg p-3 text-sm leading-relaxed border border-slate-100">
            {original || '—'}
          </p>
        </ResultCard>

        {/* Preprocessed Query */}
        <ResultCard icon={Wand2} title="Preprocessed Query">
          <p className="text-slate-700 bg-agri-green-50 rounded-lg p-3 text-sm leading-relaxed border border-agri-green-100">
            {preprocessed || '—'}
          </p>
          {original && preprocessed && original !== preprocessed && (
            <p className="mt-2 text-xs text-agri-green-600 italic">
              ✨ Text was normalized during preprocessing
            </p>
          )}
          {original === preprocessed && (
            <p className="mt-2 text-xs text-slate-400 italic">
              No changes after preprocessing
            </p>
          )}
        </ResultCard>

        {/* IndicBERT Processing */}
        <ResultCard icon={Brain} title="IndicBERT Processing">
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              {indicbert_status?.model_loaded ? (
                <CheckCircle className="w-4 h-4 text-green-500" />
              ) : (
                <XCircle className="w-4 h-4 text-amber-500" />
              )}
              <span className="text-sm font-medium text-slate-700">
                {indicbert_status?.model_loaded ? 'Model Loaded' : 'Model Not Loaded'}
              </span>
            </div>
            <div className="text-xs space-y-1 text-slate-500">
              <p><span className="font-medium">Model:</span> {indicbert_status?.model_name || 'N/A'}</p>
              <p><span className="font-medium">Device:</span> {indicbert_status?.device || 'N/A'}</p>
              {indicbert_status?.embedding_dim && (
                <p><span className="font-medium">Embedding Dim:</span> {indicbert_status.embedding_dim}</p>
              )}
              {indicbert_status?.error && (
                <p className="text-amber-600"><span className="font-medium">Note:</span> {indicbert_status.error}</p>
              )}
            </div>
            <div className="mt-3 p-2 bg-blue-50 rounded-lg border border-blue-100">
              <p className="text-xs text-blue-700">
                ℹ️ Contextual embeddings generated. Fine-tuned classification coming in future version.
              </p>
            </div>
          </div>
        </ResultCard>

        {/* Detected Intent */}
        <ResultCard icon={Target} title="Detected Intent">
          <div className="space-y-3">
            <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border text-sm font-semibold ${intentInfo.color}`}>
              <span>{intentInfo.label}</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="flex-1 bg-slate-100 rounded-full h-2.5 overflow-hidden">
                <div
                  className="h-full bg-agri-green-500 rounded-full transition-all duration-500"
                  style={{ width: `${(intent?.confidence || 0) * 100}%` }}
                />
              </div>
              <span className="text-xs font-semibold text-slate-600">
                {((intent?.confidence || 0) * 100).toFixed(0)}%
              </span>
            </div>
            <div className="flex items-start gap-1.5 p-2 bg-amber-50 rounded-lg border border-amber-100">
              <AlertTriangle className="w-3.5 h-3.5 text-amber-500 mt-0.5 flex-shrink-0" />
              <p className="text-xs text-amber-700">Rule-based baseline prediction</p>
            </div>
          </div>
        </ResultCard>
      </div>

      {/* Extracted Entities - Full Width */}
      {entities && entities.length > 0 && (
        <ResultCard icon={Tags} title="Extracted Agricultural Entities" className="col-span-full">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-200">
                  <th className="text-left py-2 px-3 text-xs font-semibold text-slate-500 uppercase">Type</th>
                  <th className="text-left py-2 px-3 text-xs font-semibold text-slate-500 uppercase">Value</th>
                  <th className="text-left py-2 px-3 text-xs font-semibold text-slate-500 uppercase">Confidence</th>
                </tr>
              </thead>
              <tbody>
                {entities.map((entity, idx) => (
                  <tr key={idx} className="border-b border-slate-100 hover:bg-slate-50 transition-colors">
                    <td className="py-2.5 px-3">
                      <span className="inline-flex px-2 py-0.5 bg-agri-green-50 text-agri-green-700 rounded text-xs font-semibold border border-agri-green-200">
                        {(entity.entity || '').replace(/_/g, ' ')}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-slate-700 font-medium">{entity.value}</td>
                    <td className="py-2.5 px-3 text-slate-500">
                      {((entity.confidence || 0) * 100).toFixed(0)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-3 flex items-start gap-1.5 p-2 bg-amber-50 rounded-lg border border-amber-100">
            <AlertTriangle className="w-3.5 h-3.5 text-amber-500 mt-0.5 flex-shrink-0" />
            <p className="text-xs text-amber-700">Rule-based baseline extraction</p>
          </div>
        </ResultCard>
      )}
    </div>
  );
};

export default ProcessingResults;

