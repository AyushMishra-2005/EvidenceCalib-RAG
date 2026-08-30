import React from 'react';

function ProcessingStatus({ steps, isComplete }) {
  const stepList = [
    'Document uploaded',
    'Extracting text',
    'Creating chunks',
    'Generating embeddings',
    'Indexing evidence',
    'Document ready'
  ];
  
  return (
    <div className="bg-white rounded-xl p-6 shadow-card border border-gray-200">
      <h3 className="font-semibold text-gray-700 mb-4">Processing Document</h3>
      <div className="space-y-2">
        {stepList.map((label, idx) => {
          const status = steps[idx] || 'pending';
          const icon = status === 'done' ? 'fa-check-circle text-emerald-500' : 
                       status === 'active' ? 'fa-spinner fa-spin text-emerald-400' : 
                       'fa-circle text-gray-300';
          return (
            <div key={idx} className="flex items-center gap-3 text-sm">
              <i className={`fas ${icon} w-5 text-center`}></i>
              <span className={
                status === 'done' ? 'text-gray-700' : 
                status === 'active' ? 'text-gray-800 font-medium' : 
                'text-gray-400'
              }>
                {label}
              </span>
            </div>
          );
        })}
      </div>
      {isComplete && (
        <p className="mt-4 text-emerald-600 font-medium">
          <i className="fas fa-check-circle mr-2"></i>Document ready for analysis
        </p>
      )}
    </div>
  );
}

export default ProcessingStatus;