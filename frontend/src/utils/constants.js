export const LANGUAGES = {
  hi: {
    code: 'hi',
    name: 'Hindi',
    nativeName: 'हिंदी',
    flag: '🇮🇳',
    placeholder: 'मेरी टमाटर की फसल के पत्ते पीले हो रहे हैं। मुझे क्या करना चाहिए?',
    voiceInstruction: 'माइक बटन दबाएं और स्पष्ट रूप से बोलें...',
    sampleQueries: [
      'टमाटर के पत्ते पीले पड़ रहे हैं और सूख रहे हैं। क्या उपाय करें?',
      'गेहूं की फसल में दीमक का प्रकोप है, कौन सा कीटनाशक इस्तेमाल करें?',
      'धान में यूरिया कब और कितनी मात्रा में डालना चाहिए?',
      'इस सप्ताह मौसम कैसा रहेगा और क्या बारिश की संभावना है?'
    ]
  },
  kn: {
    code: 'kn',
    name: 'Kannada',
    nativeName: 'ಕನ್ನಡ',
    flag: '🇮🇳',
    placeholder: 'ನನ್ನ ಟೊಮೇಟೊ ಗಿಡದ ಎಲೆಗಳು ಹಳದಿಯಾಗುತ್ತಿವೆ. ನಾನು ಏನು ಮಾಡಬೇಕು?',
    voiceInstruction: 'ಮೈಕ್ ಬಟನ್ ಒತ್ತಿ ಮತ್ತು ಸ್ಪಷ್ಟವಾಗಿ ಮಾತನಾಡಿ...',
    sampleQueries: [
      'ಟೊಮೇಟೊ ಗಿಡದ ಎಲೆಗಳು ಹಳದಿಯಾಗುತ್ತಿವೆ, ಏನು ಮಾಡಬೇಕು?',
      'ರಾಗಿ ಬೆಳೆಗೆ ಕೀಟಬಾಧೆ ಇದೆ, ಯಾವ ಕೀಟನಾಶಕ ಬಳಸಬೇಕು?',
      'ಭತ್ತಕ್ಕೆ ಯೂರಿಯಾ ಗೊಬ್ಬರ ಯಾವಾಗ ಮತ್ತು ಎಷ್ಟು ಹಾಕಬೇಕು?',
      'ಈ ವಾರ ಮಳೆ ಬರುವ ಮುನ್ಸೂಚನೆ ಇದೆಯೇ?'
    ]
  }
};

export const INTENTS = {
  crop_disease: {
    label: 'Crop Disease',
    labelHi: 'फसल रोग / बीमारी',
    labelKn: 'ಬೆಳೆ ರೋಗ',
    color: 'bg-red-50 text-red-700 border-red-200',
    badge: 'bg-red-500',
    icon: 'Bug'
  },
  pest_management: {
    label: 'Pest Management',
    labelHi: 'कीट प्रबंधन व रोकथाम',
    labelKn: 'ಕೀಟ ನಿರ್ವಹಣೆ',
    color: 'bg-amber-50 text-amber-700 border-amber-200',
    badge: 'bg-amber-500',
    icon: 'AlertTriangle'
  },
  weather_advisory: {
    label: 'Weather Advisory',
    labelHi: 'मौसम सलाह',
    labelKn: 'ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ',
    color: 'bg-sky-50 text-sky-700 border-sky-200',
    badge: 'bg-sky-500',
    icon: 'CloudSun'
  },
  weather_query: {
    label: 'Weather Advisory',
    labelHi: 'मौसम सलाह',
    labelKn: 'ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ',
    color: 'bg-sky-50 text-sky-700 border-sky-200',
    badge: 'bg-sky-500',
    icon: 'CloudSun'
  },
  fertilizer_guidance: {
    label: 'Fertilizer Guidance',
    labelHi: 'खाद एवं उर्वरक सलाह',
    labelKn: 'ರಸಗೊಬ್ಬರ ಮಾಹಿತಿ',
    color: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    badge: 'bg-emerald-500',
    icon: 'Sparkles'
  },
  irrigation_advisory: {
    label: 'Irrigation & Water',
    labelHi: 'सिंचाई व जल प्रबंधन',
    labelKn: 'ನೀರಾವರಿ ಮಾಹಿತಿ',
    color: 'bg-blue-50 text-blue-700 border-blue-200',
    badge: 'bg-blue-500',
    icon: 'Droplets'
  },
  market_price: {
    label: 'Market & Price',
    labelHi: 'मंडी भाव व बाजार',
    labelKn: 'ಮಾರುಕಟ್ಟೆ ದರ',
    color: 'bg-purple-50 text-purple-700 border-purple-200',
    badge: 'bg-purple-500',
    icon: 'TrendingUp'
  },
  general_farming: {
    label: 'General Agriculture',
    labelHi: 'सामान्य कृषि सलाह',
    labelKn: 'ಸಾಮಾನ್ಯ ಕೃಷಿ ಮಾಹಿತಿ',
    color: 'bg-green-50 text-green-700 border-green-200',
    badge: 'bg-green-500',
    icon: 'Sprout'
  },
  unknown: {
    label: 'General Farming Query',
    labelHi: 'सामान्य कृषि पूछताछ',
    labelKn: 'ಸಾಮಾನ್ಯ ಕೃಷಿ ವಿಚಾರಣೆ',
    color: 'bg-slate-100 text-slate-700 border-slate-300',
    badge: 'bg-slate-400',
    icon: 'HelpCircle'
  }
};

export const getIntentInfo = (intentKey) => {
  if (!intentKey) return INTENTS.unknown;
  const normalized = String(intentKey).toLowerCase().trim().replace(/[-\s]/g, '_');
  return INTENTS[normalized] || {
    label: intentKey.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()),
    labelHi: intentKey,
    labelKn: intentKey,
    color: 'bg-slate-100 text-slate-700 border-slate-300',
    badge: 'bg-slate-500',
    icon: 'Tag'
  };
};
