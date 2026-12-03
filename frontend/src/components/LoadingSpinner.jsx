import React from 'react';
import { Loader2 } from 'lucide-react';

const sizeMap = {
  sm: 'w-5 h-5',
  md: 'w-8 h-8',
  lg: 'w-12 h-12',
};

const LoadingSpinner = ({ message = 'Loading...', size = 'md', className = '' }) => {
  return (
    <div className={`flex flex-col items-center justify-center p-6 text-center ${className}`}>
      <div className="relative">
        <Loader2 className={`${sizeMap[size] || sizeMap.md} animate-spin text-agri-green-600`} />
      </div>
      {message && (
        <p className="mt-3 text-sm font-medium text-slate-600 animate-pulse">
          {message}
        </p>
      )}
    </div>
  );
};

export default LoadingSpinner;
