import React from 'react';

function DocumentInfo({ doc }) {
  if (!doc) return null;
  
  return (
    <div className="bg-white rounded-xl p-5 shadow-card border border-gray-200">
      <h4 className="font-semibold text-gray-700">Document</h4>
      <div className="mt-2 text-sm space-y-1">
        <p><span className="text-gray-500">File:</span> {doc.filename}</p>
        <p><span className="text-gray-500">Status:</span> <span className="text-emerald-600 font-medium">{doc.status}</span></p>
        <p><span className="text-gray-500">Chunks:</span> {doc.chunks}</p>
      </div>
    </div>
  );
}

export default DocumentInfo;