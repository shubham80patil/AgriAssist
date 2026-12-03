import React, { useState } from 'react';
import { Mic, MicOff, Square, Send, Loader2, AlertCircle } from 'lucide-react';
import { useAudioRecorder } from '../hooks/useAudioRecorder';

const VoiceInput = ({ language, onTranscribe, onSubmitQuery, isLoading, isTranscribing }) => {
  const { isRecording, startRecording, stopRecording, audioBlob, error: recorderError, reset, recordingDuration } = useAudioRecorder();
  const [transcribedText, setTranscribedText] = useState('');
  const [localError, setLocalError] = useState(null);

  const handleToggleRecording = async () => {
    if (isRecording) {
      stopRecording();
    } else {
      setTranscribedText('');
      setLocalError(null);
      startRecording();
    }
  };

  const handleTranscribe = async () => {
    if (!audioBlob) {
      setLocalError('No recording available. Please record your query first.');
      return;
    }
    setLocalError(null);
    try {
      const text = await onTranscribe(audioBlob);
      if (text) {
        setTranscribedText(text);
      } else {
        setLocalError('Transcription returned empty. Please try recording again.');
      }
    } catch (err) {
      setLocalError(err.message || 'Transcription failed.');
    }
  };

  const handleSubmit = () => {
    if (transcribedText.trim()) {
      onSubmitQuery(transcribedText.trim());
    }
  };

  const handleReset = () => {
    reset();
    setTranscribedText('');
    setLocalError(null);
  };

  const formatDuration = (seconds) => {
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m}:${s.toString().padStart(2, '0')}`;
  };

  const displayError = recorderError || localError;

  return (
    <div className="space-y-6">
      {/* Microphone Button */}
      <div className="flex flex-col items-center gap-4">
        <button
          onClick={handleToggleRecording}
          disabled={isLoading || isTranscribing}
          className={`relative w-24 h-24 rounded-full flex items-center justify-center transition-all duration-300 shadow-lg focus:outline-none focus:ring-4 ${
            isRecording
              ? 'bg-red-500 hover:bg-red-600 focus:ring-red-300 animate-pulse-subtle'
              : 'bg-agri-green-600 hover:bg-agri-green-700 focus:ring-agri-green-300'
          } ${(isLoading || isTranscribing) ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
        >
          {isRecording ? (
            <Square className="w-8 h-8 text-white fill-white" />
          ) : (
            <Mic className="w-10 h-10 text-white" />
          )}
          {isRecording && (
            <span className="absolute -top-1 -right-1 w-4 h-4 bg-red-400 rounded-full animate-ping" />
          )}
        </button>

        {/* Status Text */}
        <div className="text-center">
          {isRecording ? (
            <div className="space-y-1">
              <p className="text-red-600 font-semibold flex items-center gap-2 justify-center">
                <MicOff className="w-4 h-4" />
                Recording... Click to stop
              </p>
              <p className="text-sm text-slate-500">{formatDuration(recordingDuration)}</p>
            </div>
          ) : audioBlob && !transcribedText ? (
            <p className="text-agri-green-700 font-medium">Recording complete. Click "Transcribe" to convert to text.</p>
          ) : !transcribedText ? (
            <p className="text-slate-500">Click the microphone to start recording your question</p>
          ) : null}
        </div>
      </div>

      {/* Transcribe Button */}
      {audioBlob && !transcribedText && (
        <div className="flex justify-center gap-3">
          <button
            onClick={handleTranscribe}
            disabled={isTranscribing}
            className="flex items-center gap-2 px-6 py-2.5 bg-agri-blue-600 text-white rounded-xl font-semibold hover:bg-agri-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isTranscribing ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Transcribing...
              </>
            ) : (
              <>
                <Mic className="w-4 h-4" />
                Transcribe
              </>
            )}
          </button>
          <button
            onClick={handleReset}
            className="flex items-center gap-2 px-4 py-2.5 bg-slate-200 text-slate-700 rounded-xl font-medium hover:bg-slate-300 transition-colors"
          >
            Re-record
          </button>
        </div>
      )}

      {/* Transcribed Text Area */}
      {transcribedText && (
        <div className="space-y-3">
          <label className="block text-sm font-semibold text-slate-700">
            Transcribed Text (editable)
          </label>
          <textarea
            value={transcribedText}
            onChange={(e) => setTranscribedText(e.target.value)}
            rows={4}
            className="w-full px-4 py-3 border border-slate-300 rounded-xl text-slate-800 text-base focus:outline-none focus:ring-2 focus:ring-agri-green-500 focus:border-transparent resize-y"
          />
          <div className="flex gap-3">
            <button
              onClick={handleSubmit}
              disabled={isLoading || !transcribedText.trim()}
              className="flex-1 flex items-center justify-center gap-2 px-6 py-3 bg-agri-green-600 text-white rounded-xl font-bold text-base hover:bg-agri-green-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed shadow-md"
            >
              {isLoading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <Send className="w-5 h-5" />
                  Analyze Query
                </>
              )}
            </button>
            <button
              onClick={handleReset}
              className="px-4 py-3 bg-slate-200 text-slate-600 rounded-xl font-medium hover:bg-slate-300 transition-colors"
            >
              Reset
            </button>
          </div>
        </div>
      )}

      {/* Error Display */}
      {displayError && (
        <div className="flex items-start gap-3 p-4 bg-red-50 border border-red-200 rounded-xl text-red-700 text-sm">
          <AlertCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />
          <p>{displayError}</p>
        </div>
      )}
    </div>
  );
};

export default VoiceInput;

