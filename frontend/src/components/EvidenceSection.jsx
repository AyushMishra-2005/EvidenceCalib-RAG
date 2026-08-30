import React, { useState } from 'react';

function EvidenceSection({ evidence }) {
  if (!evidence?.length) return null;
  
  const [expanded, setExpanded] = useState({});
  const toggle = (idx) => setExpanded(prev => ({ ...prev, [idx]: !prev[idx] }));
  
  return (
    <div className="bg-white rounded-xl p-5 shadow-card border border-gray-200">
      <h4 className="font-semibold text-gray-700 mb-3">Supporting Evidence</h4>
      <div className="space-y-3">
        {evidence.map((item, idx) => (
          <div 
            key={idx} 
            className="border border-gray-200 rounded-lg p-3 hover:bg-gray-50 transition cursor-pointer" 
            onClick={() => toggle(idx)}
          >
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-gray-700">Evidence {idx+1}</span>
              <span className="text-xs text-gray-400">
                <i className={`fas fa-chevron-${expanded[idx] ? 'up' : 'down'}`}></i>
              </span>
            </div>
            <p className="text-sm text-gray-600 mt-1 line-clamp-2">{item.text}</p>
            {expanded[idx] && (
              <div className="mt-2 text-xs text-gray-500 space-y-1 border-t border-gray-100 pt-2">
                <p><span className="font-medium">Reranker Score:</span> {item.reranker_score}</p>
                <p><span className="font-medium">NLI:</span> {item.nli_label} ({(item.entailment * 100).toFixed(1)}%)</p>
                <p><span className="font-medium">Document ID:</span> {item.id || '—'}</p>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default EvidenceSection;