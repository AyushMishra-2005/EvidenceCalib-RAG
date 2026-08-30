import React, { useState, useEffect, useRef } from 'react';
import Header from './components/Header';
import UploadCard from './components/UploadCard';
import FilePreview from './components/FilePreview';
import ProcessingStatus from './components/ProcessingStatus';
import ClaimInput from './components/ClaimInput';
import ResultCard from './components/ResultCard';
import AnswerSection from './components/AnswerSection';
import EvidenceSection from './components/EvidenceSection';
import ConfidenceBreakdown from './components/ConfidenceBreakdown';
import DocumentInfo from './components/DocumentInfo';
import AnalysisHistory from './components/AnalysisHistory';
import { api } from './services/api';

function App() {
  const [file, setFile] = useState(null);
  const [documentId, setDocumentId] = useState(null);
  const [docInfo, setDocInfo] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [steps, setSteps] = useState([]);
  const [processingComplete, setProcessingComplete] = useState(false);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState(null);

  const runProcessing = async (docId) => {
    setIsProcessing(true);
    setError(null);
    const stepLabels = ['Document uploaded', 'Extracting text', 'Creating chunks', 'Generating embeddings', 'Indexing evidence', 'Document ready'];
    
    for (let i = 0; i < stepLabels.length; i++) {
      setSteps(prev => {
        const newSteps = [...prev];
        newSteps[i] = i === 0 ? 'done' : 'active';
        return newSteps;
      });
      await new Promise(r => setTimeout(r, 600 + Math.random() * 300));
      setSteps(prev => prev.map((s, idx) => idx === i ? 'done' : s));
    }
    
    setProcessingComplete(true);
    setIsProcessing(false);
    
    try {
      const info = await api.getDocument(docId);
      setDocInfo(info);
    } catch (e) {
      setError('Failed to load document info');
    }
  };

  const handleFileSelect = (selected) => {
    setFile(selected);
    setResult(null);
    setProcessingComplete(false);
    setSteps([]);
    setDocumentId(null);
    setDocInfo(null);
    setHistory([]);
    setError(null);
  };

  const handleProcess = async () => {
    if (!file) return;
    setError(null);
    try {
      const data = await api.uploadDocument(file);
      setDocumentId(data.document_id);
      await runProcessing(data.document_id);
      
      try {
        const hist = await api.getHistory(data.document_id);
        setHistory(hist);
      } catch (e) {
        // Ignore history fetch errors
      }
    } catch (e) {
      setError('Upload failed: ' + e.message);
      setIsProcessing(false);
    }
  };

  const handleAnalyze = async (claim) => {
    if (!documentId) return;
    setIsAnalyzing(true);
    setError(null);
    try {
      const res = await api.analyzeClaim(documentId, claim);
      setResult(res);
      
      setHistory(prev => [{
        claim,
        verdict: res.verdict,
        confidence: res.confidence,
        decision: res.decision
      }, ...prev]);
    } catch (e) {
      setError('Analysis failed: ' + e.message);
    }
    setIsAnalyzing(false);
  };

  const handleHistorySelect = (item) => {
    // In a real app, fetch full evidence for the selected history item
    alert(`Showing evidence for: ${item.claim}`);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <main className="max-w-6xl mx-auto px-4 py-8">
        <div className="text-center mb-8">
          <h2 className="text-2xl font-bold text-gray-800">Analyze Your Document</h2>
          <p className="text-gray-500">Upload a document and verify claims using evidence-backed AI.</p>
        </div>

        {error && (
          <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-xl flex items-center gap-2">
            <i className="fas fa-exclamation-circle"></i> {error}
          </div>
        )}

        {!file && (
          <UploadCard onFileSelect={handleFileSelect} isLoading={isProcessing} />
        )}

        {file && !processingComplete && (
          <div className="space-y-4">
            <FilePreview 
              file={file} 
              onRemove={() => setFile(null)} 
              onProcess={handleProcess} 
              isProcessing={isProcessing} 
            />
            {isProcessing && <ProcessingStatus steps={steps} isComplete={false} />}
          </div>
        )}

        {processingComplete && (
          <div className="space-y-6">
            <div className="bg-emerald-50 border border-emerald-200 rounded-xl p-4 text-emerald-700 flex items-center gap-2">
              <i className="fas fa-check-circle"></i> Document ready for analysis
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="md:col-span-2 space-y-4">
                <ClaimInput onSubmit={handleAnalyze} isLoading={isAnalyzing} />
                
                {result && (
                  <>
                    <ResultCard result={result} />
                    <AnswerSection answer={result.answer} />
                    <EvidenceSection evidence={result.evidence} />
                    <ConfidenceBreakdown breakdown={result.confidence_breakdown} />
                  </>
                )}
              </div>
              
              <div className="space-y-4">
                <DocumentInfo doc={docInfo} />
                {history.length > 0 && (
                  <AnalysisHistory history={history} onSelect={handleHistorySelect} />
                )}
              </div>
            </div>
          </div>
        )}

        {!file && !processingComplete && (
          <div className="mt-8 text-center text-gray-400 text-sm">
            <i className="fas fa-upload mr-2"></i> Upload a document to begin
          </div>
        )}
      </main>
    </div>
  );
}

export default App;