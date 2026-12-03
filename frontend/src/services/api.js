import axios from 'axios';

const API_BASE_URL = '';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Helper for consistent error handling
const handleApiError = (error, contextMsg) => {
  let message = 'An unexpected error occurred. Please try again.';

  if (error.response) {
    // Server responded with a status code outside the 2xx range
    const serverMsg = error.response.data?.detail || error.response.data?.message || error.response.data?.error;
    if (typeof serverMsg === 'string') {
      message = serverMsg;
    } else if (Array.isArray(serverMsg)) {
      message = serverMsg.map((m) => m.msg || JSON.stringify(m)).join(', ');
    } else {
      message = `Server returned error (${error.response.status}).`;
    }
  } else if (error.request) {
    // Request was made but no response was received (network failure / server down)
    message = 'Unable to connect to the AgriAssist backend server. Please check if the server is running.';
  } else if (error.message) {
    message = error.message;
  }

  const err = new Error(`${contextMsg ? `${contextMsg}: ` : ''}${message}`);
  err.original = error;
  return err;
};

/**
 * Transcribe recorded audio file to text using backend ASR
 * @param {Blob} audioBlob - Audio recording blob (webm/wav)
 * @param {string} language - 'hi' or 'kn'
 * @returns {Promise<{text: string, language?: string}>}
 */
export const transcribeAudio = async (audioBlob, language = 'hi') => {
  try {
    const formData = new FormData();
    // Providing both standard field names ('file' and 'audio_file') for backend compatibility
    const fileExtension = audioBlob.type.includes('wav') ? 'wav' : 'webm';
    const audioFile = new File([audioBlob], `recording.${fileExtension}`, {
      type: audioBlob.type || 'audio/webm',
    });

    formData.append('file', audioFile);
    formData.append('language', language);

    const response = await api.post('/api/asr/transcribe', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    // Handle various response key structures ({ text }, { transcription }, { result })
    const data = response.data;
    const transcribedText =
      data.text ||
      data.transcription ||
      data.transcript ||
      data.query ||
      (typeof data === 'string' ? data : '');

    return {
      text: transcribedText,
      raw: data,
    };
  } catch (error) {
    throw handleApiError(error, 'Audio Transcription Failed');
  }
};

/**
 * Perform NLP analysis (IndicBERT embeddings, intent detection, entity extraction)
 * @param {string} text - User query in Hindi or Kannada
 * @param {string} language - 'hi' or 'kn'
 * @returns {Promise<object>}
 */
export const analyzeQuery = async (text, language = 'hi') => {
  try {
    const payload = {
      text: text.trim(),
      query: text.trim(),
      language,
    };

    const response = await api.post('/api/nlp/analyze', payload);
    return response.data;
  } catch (error) {
    throw handleApiError(error, 'Query Analysis Failed');
  }
};

/**
 * Get AI-powered agricultural advisory recommendations
 * @param {string} text - User query in Hindi or Kannada
 * @param {string} language - 'hi' or 'kn'
 * @returns {Promise<object>}
 */
export const getAdvisory = async (text, language = 'hi') => {
  try {
    const payload = {
      query: text.trim(),
      text: text.trim(),
      language,
    };

    const response = await api.post('/api/advisory/query', payload);
    return response.data;
  } catch (error) {
    throw handleApiError(error, 'Advisory Fetch Failed');
  }
};

/**
 * Check backend health & status
 * @returns {Promise<object>}
 */
export const healthCheck = async () => {
  try {
    const response = await api.get('/api/health');
    return response.data;
  } catch (error) {
    throw handleApiError(error, 'Health Check Failed');
  }
};

export default {
  transcribeAudio,
  analyzeQuery,
  getAdvisory,
  healthCheck,
};
