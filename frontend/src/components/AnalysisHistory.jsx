import React from 'react';

function AnalysisHistory({ history, onSelect }) {
  if (!history?.length) return null;
  
  return (
    <div className="bg-white rounded-xl p-5 shadow-card border border-gray-200">
      <h4 className="font-semibold text-gray-700 mb-3">Analysis History</h4>
      <div className="space-y-2">
        {history.map((item, idx) => (
          <div 
            key={idx} 
            className="border-b border-gray-100 pb-2 last:border-0 flex items-center justify-between text-sm hover:bg-gray-50 p-1 rounded cursor-pointer" 
            onClick={() => onSelect(item)}
          >
            <span className="text-gray-700 truncate max-w-[160px]">{item.claim}</span>
            <div className="flex items-center gap-3">
              <span className={`text-xs px-2 py-0.5 rounded-full ${
                item.verdict?.toLowerCase() === 'support' ? 'bg-emerald-100 text-emerald-700' : 
                item.verdict?.toLowerCase() === 'contradict' ? 'bg-red-100 text-red-700' : 
                'bg-amber-100 text-amber-700'
              }`}>
                {item.verdict}
              </span>
              <span className="font-medium">{(item.confidence * 100).toFixed(0)}%</span>
              <span className={`text-xs ${item.decision === 'ANSWER' ? 'text-emerald-600' : 'text-amber-600'}`}>
                {item.decision}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default AnalysisHistory;