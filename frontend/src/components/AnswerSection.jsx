import React from 'react';

function AnswerSection({ answer }) {
  if (!answer) return null;
  
  return (
    <div className="bg-white rounded-xl p-5 shadow-card border border-gray-200">
      <h4 className="font-semibold text-gray-700">Answer</h4>
      <p className="text-gray-600 text-sm mt-1">{answer}</p>
    </div>
  );
}

export default AnswerSection;