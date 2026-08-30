import React from 'react';

function Header() {
  return (
    <header className="bg-white border-b border-gray-200 px-6 py-4 flex flex-wrap items-center justify-between">
      <div className="flex items-center gap-2">
        <div className="bg-emerald-600 text-white w-8 h-8 rounded-lg flex items-center justify-center font-bold text-lg">E</div>
        <div>
          <h1 className="text-lg font-semibold text-gray-800 leading-tight">EvidenceCalib RAG</h1>
          <p className="text-xs text-gray-500 -mt-0.5">Evidence-Calibrated Document Intelligence</p>
        </div>
      </div>
      <nav className="flex items-center gap-6 text-sm font-medium text-gray-600">
        <a href="#" className="hover:text-emerald-700">Documents</a>
        <a href="#" className="hover:text-emerald-700">Analysis</a>
        <div className="w-8 h-8 rounded-full bg-gray-200 flex items-center justify-center text-gray-600">
          <i className="fas fa-user"></i>
        </div>
      </nav>
    </header>
  );
}

export default Header;