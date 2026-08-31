import React, { useState } from 'react';
import { api } from '../services/api';

function EvidenceSection({ evidence }) {
  if (!evidence?.length) return null;
  
  const [expanded, setExpanded] = useState({});
  const [imageErrors, setImageErrors] = useState({});
  
  const toggle = (idx) => setExpanded(prev => ({ ...prev, [idx]: !prev[idx] }));
  
  const handleImageError = (idx) => {
    setImageErrors(prev => ({ ...prev, [idx]: true }));
  };

  const getEvidenceTypeLabel = (type) => {
    if (!type) return 'Text';
    return type.charAt(0).toUpperCase() + type.slice(1);
  };

  const getEvidenceTypeIcon = (type) => {
    if (type === 'image') return '🖼️';
    if (type === 'table') return '📊';
    return '📝';
  };

  const renderEvidenceContent = (item, idx) => {
    if (item.type === 'image') {
      const imageUrl = api.getImageUrl(item.image_path);
      const showFallback = !imageUrl || imageErrors[idx];
      
      return (
        <div className="space-y-3">
          {/* Image display */}
          {imageUrl && !showFallback && (
            <div className="relative">
              <a 
                href={imageUrl} 
                target="_blank" 
                rel="noopener noreferrer"
                className="block cursor-pointer"
                onClick={(e) => e.stopPropagation()}
              >
                <img
                  src={imageUrl}
                  alt={item.text || "Retrieved document evidence"}
                  className="max-w-full max-h-96 object-contain rounded-lg border border-gray-200"
                  onError={() => handleImageError(idx)}
                  loading="lazy"
                />
              </a>
              <span className="absolute top-2 right-2 bg-black bg-opacity-60 text-white text-xs px-2 py-1 rounded">
                Click to enlarge
              </span>
            </div>
          )}
          
          {/* Fallback for failed image load */}
          {(!imageUrl || showFallback) && (
            <div className="bg-gray-100 border border-gray-300 rounded-lg p-4 text-center text-gray-500">
              <p>Image could not be loaded.</p>
              {item.text && <p className="text-xs mt-1 text-gray-400">Description available below</p>}
            </div>
          )}
          
          {/* Gemini generated description */}
          {item.text && (
            <div className="mt-2 p-3 bg-gray-50 rounded border border-gray-200">
              <p className="text-xs font-medium text-gray-500 mb-1">Image Description:</p>
              <p className="text-sm text-gray-700">{item.text}</p>
            </div>
          )}
          
          {/* Page number if available */}
          {item.page && (
            <p className="text-xs text-gray-500">Page: {item.page}</p>
          )}
        </div>
      );
    }
    
    // Text evidence (default)
    return (
      <p className="text-sm text-gray-600 mt-1">{item.text}</p>
    );
  };

  const renderEvidenceMeta = (item) => {
    return (
      <div className="flex flex-wrap items-center gap-3 text-xs text-gray-500">
        {item.type && (
          <span className="flex items-center gap-1">
            {getEvidenceTypeIcon(item.type)}
            <span>{getEvidenceTypeLabel(item.type)}</span>
          </span>
        )}
        {item.reranker_score !== undefined && (
          <span>Reranker Score: {item.reranker_score}</span>
        )}
        {item.nli_label && (
          <span className={`px-2 py-0.5 rounded ${
            item.nli_label === 'ENTAILMENT' ? 'bg-emerald-100 text-emerald-700' :
            item.nli_label === 'CONTRADICTION' ? 'bg-red-100 text-red-700' :
            'bg-amber-100 text-amber-700'
          }`}>
            {item.nli_label}
          </span>
        )}
        {item.entailment !== undefined && (
          <span>Entailment: {(item.entailment * 100).toFixed(1)}%</span>
        )}
        {item.page && item.type !== 'image' && (
          <span>Page: {item.page}</span>
        )}
        {item.id && (
          <span>ID: {item.id}</span>
        )}
      </div>
    );
  };
  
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
              <span className="text-sm font-medium text-gray-700">
                {item.type === 'image' ? 'Image Evidence' : `Evidence ${idx+1}`}
              </span>
              <span className="text-xs text-gray-400">
                <i className={`fas fa-chevron-${expanded[idx] ? 'up' : 'down'}`}></i>
              </span>
            </div>
            
            {/* Always show meta info */}
            <div className="mt-1">
              {renderEvidenceMeta(item)}
            </div>
            
            {/* Collapsible content */}
            {expanded[idx] && (
              <div className="mt-3">
                {renderEvidenceContent(item, idx)}
              </div>
            )}
            
            {/* For images, show description preview even when collapsed */}
            {!expanded[idx] && item.type === 'image' && item.text && (
              <p className="text-xs text-gray-500 mt-1 line-clamp-2">
                {item.text.substring(0, 100)}...
              </p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default EvidenceSection;