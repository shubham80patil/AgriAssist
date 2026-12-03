import React, { useState, useCallback } from 'react';
import Navbar from './components/Navbar';
import HeroSection from './components/HeroSection';
import QueryInput from './components/QueryInput';
import ProcessingResults from './components/ProcessingResults';
import AdvisoryResponse from './components/AdvisoryResponse';
import Footer from './components/Footer';
import { transcribeAudio, getAdvisory } from './services/api';

const App = () => {
  const [language, setLanguage] = useState('hi');
  const [results, setResults] = useState(null);
  const [advisoryText, setAdvisoryText] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [error, setError] = useState(null);
  const [showAbout, setShowAbout] = useState(false);

  const handleTranscribe = useCallback(async (audioBlob) => {
    setIsTranscribing(true);
    setError(null);
    try {
      const res = await transcribeAudio(audioBlob, language);
      setIsTranscribing(false);
      return res.text || '';
    } catch (err) {
      setError(err.message || 'Transcription failed.');
      setIsTranscribing(false);
      return '';
    }
  }, [language]);

  const handleSubmitQuery = useCallback(async (queryText) => {
    if (!queryText || !queryText.trim()) {
      setError('Please enter or speak a query.');
      return;
    }

    setIsAnalyzing(true);
    setError(null);
    setResults(null);
    setAdvisoryText('');

    try {
      const response = await getAdvisory(queryText.trim(), language);

      setResults({
        original: response.original || queryText,
        preprocessed: response.preprocessed || queryText,
        intent: response.intent || { label: 'general_query', confidence: 0.3, method: 'rule-based' },
        entities: response.entities || [],
        indicbert_status: response.indicbert_status || {
          model_loaded: false,
          model_name: 'ai4bharat/IndicBERT-MLM-Sam',
          device: 'cpu',
          embedding_dim: null,
          error: null,
        },
      });

      setAdvisoryText(
        response.raw_advisory ||
        response.advisory?.raw_text ||
        ''
      );
    } catch (err) {
      setError(err.message || 'Failed to process query. Please try again.');
    } finally {
      setIsAnalyzing(false);
    }
  }, [language]);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar
        language={language}
        setLanguage={setLanguage}
        onOpenAbout={() => setShowAbout(!showAbout)}
      />

      <main className="flex-1">
        <HeroSection />

        {/* About Section */}
        {showAbout && (
          <section className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <div className="bg-white rounded-2xl shadow-md p-8 border border-slate-200">
              <h2 className="text-2xl font-bold text-agri-green-800 mb-4">About AgriAssist</h2>
              <p className="text-slate-600 leading-relaxed mb-4">
                AgriAssist is an AI-powered agricultural advisory system designed to help Indian farmers
                get practical farming guidance in their native language. It uses advanced speech recognition
                (Whisper Small Vaani), natural language understanding (IndicBERT), and generative AI (Gemini)
                to understand and respond to agricultural queries in Hindi and Kannada.
              </p>
              <p className="text-slate-500 text-sm italic">
                Developed as an AI/ML research prototype. For critical crop issues, always consult
                your local agricultural expert or Krishi Vigyan Kendra (KVK).
              </p>
            </div>
          </section>
        )}

        {/* Query Input Section */}
        <section id="query-section" className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <QueryInput
            language={language}
            onSubmitQuery={handleSubmitQuery}
            onTranscribe={handleTranscribe}
            isLoading={isAnalyzing}
            isTranscribing={isTranscribing}
          />

          {/* Error Display */}
          {error && (
            <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-xl text-red-700 text-sm">
              <p className="font-semibold">⚠️ Error</p>
              <p className="mt-1">{error}</p>
            </div>
          )}
        </section>

        {/* Results Section */}
        {(results || isAnalyzing) && (
          <section id="results-section" className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 pb-8">
            <ProcessingResults results={results} isLoading={isAnalyzing} />
          </section>
        )}

        {/* Advisory Section */}
        {(advisoryText || isAnalyzing) && (
          <section id="advisory-section" className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 pb-12">
            <AdvisoryResponse
              response={advisoryText}
              language={language}
              isLoading={isAnalyzing}
            />
          </section>
        )}
      </main>

      <Footer />
    </div>
  );
};

export default App;

