import React, { useState, useRef } from 'react';

function UploadCard({ onFileSelect, isLoading }) {
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef(null);

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const files = e.dataTransfer.files;
    if (files.length) onFileSelect(files[0]);
  };

  const handleBrowse = () => fileInputRef.current?.click();

  return (
    <div
      className={`border-2 border-dashed rounded-2xl p-8 text-center transition-fast ${
        dragOver ? 'border-emerald-400 bg-emerald-50' : 'border-gray-300 bg-white'
      }`}
      onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
    >
      <div className="flex flex-col items-center gap-2">
        <div className="text-4xl text-emerald-500">
          <i className="fas fa-cloud-upload-alt"></i>
        </div>
        <p className="text-lg font-medium text-gray-700">Upload your document</p>
        <p className="text-sm text-gray-500">Drag & drop your file here</p>
        <button 
          onClick={handleBrowse} 
          className="text-sm text-emerald-600 font-medium hover:underline"
          disabled={isLoading}
        >
          or browse files
        </button>
        <div className="flex gap-4 text-xs text-gray-400 mt-2">
          <span><i className="far fa-file-pdf mr-1"></i>PDF</span>
          <span><i className="far fa-file-word mr-1"></i>DOCX</span>
          <span><i className="far fa-file-alt mr-1"></i>TXT</span>
          <span>Max 20MB</span>
        </div>
        <input 
          ref={fileInputRef} 
          type="file" 
          className="hidden" 
          accept=".pdf,.docx,.txt" 
          onChange={(e) => e.target.files?.[0] && onFileSelect(e.target.files[0])} 
          disabled={isLoading}
        />
      </div>
    </div>
  );
}

export default UploadCard;