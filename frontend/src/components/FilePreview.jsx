import React from 'react';

function FilePreview({ file, onRemove, onProcess, isProcessing }) {
  const fileIcon = file?.name?.endsWith('.pdf') ? 'fa-file-pdf' : 
                   file?.name?.endsWith('.docx') ? 'fa-file-word' : 'fa-file-alt';
  
  return (
    <div className="bg-white rounded-xl p-4 shadow-card border border-gray-200 flex items-center justify-between flex-wrap gap-3">
      <div className="flex items-center gap-3">
        <div className="text-2xl text-emerald-500">
          <i className={`fas ${fileIcon}`}></i>
        </div>
        <div>
          <p className="font-medium text-gray-800">{file?.name}</p>
          <p className="text-xs text-gray-500">
            {file?.type || 'Unknown'} • {(file?.size / 1024 / 1024).toFixed(1)} MB
          </p>
        </div>
      </div>
      <div className="flex gap-2">
        <button 
          onClick={onRemove} 
          className="text-sm text-gray-500 hover:text-red-500 px-3 py-1 rounded-full border border-gray-200 hover:border-red-200 transition-fast"
          disabled={isProcessing}
        >
          Remove
        </button>
        <button 
          onClick={onProcess} 
          disabled={isProcessing} 
          className="bg-emerald-600 text-white text-sm px-4 py-1 rounded-full hover:bg-emerald-700 transition-fast disabled:opacity-50"
        >
          {isProcessing ? 'Processing...' : 'Process Document'}
        </button>
      </div>
    </div>
  );
}

export default FilePreview;