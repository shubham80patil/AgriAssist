import React from 'react';
import { Leaf } from 'lucide-react';

const Footer = () => {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="bg-agri-green-900 text-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col items-center text-center gap-3">
          <div className="flex items-center gap-2">
            <Leaf className="w-5 h-5 text-agri-green-400" />
            <span className="text-lg font-bold">AgriAssist</span>
          </div>
          <p className="text-agri-green-200 text-sm">
            AgriAssist – AI-Powered Agricultural Advisory System
          </p>
          <p className="text-agri-green-300/70 text-xs">
            Developed as an AI/ML research prototype.
          </p>
          <p className="text-agri-green-400/50 text-xs mt-2">
            © {currentYear} AgriAssist. All rights reserved.
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;

