import React, { useState } from 'react';

function ClaimInput({ onSubmit, isLoading }) {
  const [claim, setClaim] = useState('');
  
  const handleSubmit = (e) => {
    e.preventDefault();
    if (claim.trim()) onSubmit(claim.trim());
  };
  
  return (
    <div className="bg-white rounded-xl p-6 shadow-card border border-gray-200">
      <h3 className="font-semibold text-gray-700 mb-2">Ask something about your document</h3>
      <form onSubmit={handleSubmit}>
        <textarea
          rows="3"
          className="w-full border border-gray-300 rounded-xl p-3 text-sm focus:ring-2 focus:ring-emerald-300 focus:border-emerald-400 outline-none transition"
          placeholder="Enter a claim or question… Example: The candidate has experience with React and Node.js."
          value={claim}
          onChange={(e) => setClaim(e.target.value)}
          disabled={isLoading}
        />
        <button 
          type="submit" 
          disabled={isLoading || !claim.trim()} 
          className="mt-3 bg-emerald-600 text-white px-6 py-2 rounded-full hover:bg-emerald-700 transition disabled:opacity-50"
        >
          {isLoading ? 'Analyzing...' : 'Analyze Claim'}
        </button>
      </form>
    </div>
  );
}

export default ClaimInput;