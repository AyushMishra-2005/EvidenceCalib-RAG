import React from 'react';

function ResultCard({ result }) {
  if (!result) return null;
  
  const { verdict, confidence, decision } = result;
  const verdictClass = verdict?.toLowerCase() === 'support' ? 'verdict-support' : 
                       verdict?.toLowerCase() === 'contradict' ? 'verdict-contradict' : 
                       'verdict-insufficient';
  
  return (
    <div className={`rounded-xl p-5 shadow-card border border-gray-200 ${verdictClass}`}>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <span className="text-xs uppercase tracking-wider text-gray-500">Verdict</span>
          <p className="text-2xl font-bold">{verdict || '—'}</p>
        </div>
        <div className="text-right">
          <span className="text-xs uppercase tracking-wider text-gray-500">Confidence</span>
          <p className="text-2xl font-bold">{(confidence * 100).toFixed(1)}%</p>
          <div className="w-32 progress-bar-bg mt-1">
            <div className="progress-fill" style={{ width: `${confidence * 100}%` }}></div>
          </div>
        </div>
        <div>
          <span className="text-xs uppercase tracking-wider text-gray-500">Decision</span>
          <p className={`text-lg font-bold ${decision === 'ANSWER' ? 'text-emerald-600' : 'text-amber-600'}`}>
            {decision || '—'}
          </p>
        </div>
      </div>
    </div>
  );
}

export default ResultCard;