import React, { useState } from 'react';
import { Mic, Keyboard } from 'lucide-react';
import VoiceInput from './VoiceInput';
import TextInput from './TextInput';

const QueryInput = ({ language, onSubmitQuery, onTranscribe, isLoading, isTranscribing }) => {
  const [activeTab, setActiveTab] = useState('text');

  const tabs = [
    { id: 'voice', label: '🎤 Voice Input', icon: Mic },
    { id: 'text', label: '⌨️ Text Input', icon: Keyboard },
  ];

  return (
    <div className="bg-white rounded-2xl shadow-md border border-slate-200 overflow-hidden">
      {/* Tab Headers */}
      <div className="flex border-b border-slate-200">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 flex items-center justify-center gap-2 px-4 py-4 text-sm font-semibold transition-all duration-200 ${
              activeTab === tab.id
                ? 'bg-agri-green-50 text-agri-green-800 border-b-2 border-agri-green-600'
                : 'text-slate-500 hover:text-slate-700 hover:bg-slate-50'
            }`}
          >
            <span>{tab.label}</span>
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="p-6">
        {activeTab === 'voice' ? (
          <VoiceInput
            language={language}
            onTranscribe={onTranscribe}
            onSubmitQuery={onSubmitQuery}
            isLoading={isLoading}
            isTranscribing={isTranscribing}
          />
        ) : (
          <TextInput
            language={language}
            onSubmitQuery={onSubmitQuery}
            isLoading={isLoading}
          />
        )}
      </div>
    </div>
  );
};

export default QueryInput;

