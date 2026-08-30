import React from 'react';

function ConfidenceBreakdown({ breakdown }) {
  if (!breakdown) return null;
  
  const items = [
    { label: 'Reranker Relevance', value: breakdown.reranker_relevance },
    { label: 'NLI Evidence Support', value: breakdown.nli_support },
    { label: 'GPT Verdict Score', value: breakdown.gpt_score },
  ];
  
  return (
    <div className="bg-white rounded-xl p-5 shadow-card border border-gray-200">
      <h4 className="font-semibold text-gray-700 mb-3">Confidence Breakdown</h4>
      <div className="space-y-2">
        {items.map((item, idx) => (
          <div key={idx}>
            <div className="flex justify-between text-sm">
              <span className="text-gray-600">{item.label}</span>
              <span className="font-medium">{(item.value * 100).toFixed(1)}%</span>
            </div>
            <div className="progress-bar-bg">
              <div className="progress-fill" style={{ width: `${item.value * 100}%` }}></div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default ConfidenceBreakdown;