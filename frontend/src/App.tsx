import React, { useState, useEffect } from 'react';
import { Domain, UploadedFiles, AnalysisResponse } from './types';
import { analyzeDocuments } from './api/auditApi';
import TopBar from './components/TopBar';
import Stepper from './components/Stepper';
import DomainSelector from './components/DomainSelector';
import DocumentUpload from './components/DocumentUpload';
import LoadingOverlay from './components/LoadingOverlay';
import ResultsDashboard from './components/ResultsDashboard';
import InfraComparison from './components/InfraComparison';

const App: React.FC = () => {
  const [domain, setDomain] = useState<Domain | null>(null);
  const [selectedSub, setSelectedSub] = useState<string | null>(null);
  const [files, setFiles] = useState<UploadedFiles>({
    questionnaire: null,
    requirements: null,
    solution: null,
  });
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<AnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const allFilesReady = !!(
    files.questionnaire &&
    files.requirements &&
    files.solution
  );

  // For infra, a sub-domain must also be selected
  const canAnalyze = !!(
    domain &&
    allFilesReady &&
    !loading &&
    (domain !== 'infra' || selectedSub !== null)
  );

  const currentStep = results
    ? 4
    : loading
    ? 3
    : allFilesReady && domain
    ? 3
    : domain
    ? 2
    : 1;

  const handleDomainSelect = (
    domain: Domain,
    subDomain?: string
  ) => {
    setDomain(domain);
    setSelectedSub(subDomain || null);
    setResults(null);
    setError(null);
  };

  // ✅ FIXED ANALYZE LOGIC
  const handleAnalyze = async () => {
    if (!domain || !allFilesReady) return;

    // ✅ Proper typing (important fix)
    const effectiveDomain: Domain =
      (selectedSub as Domain) || domain;

    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const data = await analyzeDocuments(
        effectiveDomain,
        files
      );
      setResults(data);
    } catch (e: any) {
      setError(
        e.response?.data?.detail ||
        'Analysis failed. Please check your documents and try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setDomain(null);
    setSelectedSub(null);
    setFiles({
      questionnaire: null,
      requirements: null,
      solution: null,
    });
    setResults(null);
    setError(null);
  };

  const getButtonText = () => {
    if (!domain) return '← Select a specialization first';
    if (domain === 'infra' && !selectedSub)
      return '← Select an Infra specialization from dropdown';
    if (!allFilesReady) return '← Upload all 3 documents';
    return '▶ Run Compliance Analysis';
  };

  

  return (
    <div
      style={{
        minHeight: '100vh',
        background: '#f5f5f5',
        fontFamily: '"Segoe UI", system-ui, sans-serif',
      }}
    >
      <TopBar />

      <div style={{ maxWidth: 980, margin: '0 auto', padding: '28px 20px' }}>

        {/* Page header */}
        <div style={{ marginBottom: 24 }}>
          <h1 style={{
            fontSize: 22, fontWeight: 700,
            color: '#1a1a1a', margin: 0,
          }}>
            Audit Document Compliance Check
          </h1>
          <p style={{ fontSize: 13, color: '#666', marginTop: 6 }}>
            Select your Microsoft Azure specialization, upload your
            project documents, and let AI verify compliance against
            the official checklist.
          </p>
        </div>

        <Stepper currentStep={currentStep} />

        <DomainSelector
          selected={domain}
          selectedSub={selectedSub}
          onSelect={handleDomainSelect}
        />

        <DocumentUpload files={files} onChange={setFiles} />

        {/* Error message */}
        {error && (
          <div style={{
            background: '#fde7e9',
            border: '1px solid #f5c2c2',
            borderRadius: 10,
            padding: '14px 18px',
            marginBottom: 16,
            fontSize: 13,
            color: '#c80000',
            fontWeight: 500,
          }}>
            ⚠️ {error}
          </div>
        )}

        {/* Analyze button */}
        {!results && !loading && (
          <button
            onClick={handleAnalyze}
            disabled={!canAnalyze}
            style={{
              width: '100%',
              padding: '14px',
              background: canAnalyze ? '#0078d4' : '#ccc',
              color: '#fff',
              border: 'none',
              borderRadius: 10,
              fontSize: 15,
              fontWeight: 700,
              cursor: canAnalyze ? 'pointer' : 'not-allowed',
              transition: 'background 0.2s',
            }}
          >
            {getButtonText()}
          </button>
        )}

        {/* Loading */}
        {loading && <LoadingOverlay />}

        {/* Results */}
        {results && (
          <>
            <ResultsDashboard data={results} />
            <button
              onClick={handleReset}
              style={{
                marginTop: 16,
                width: '100%',
                padding: '12px',
                background: 'transparent',
                border: '2px solid #0078d4',
                color: '#0078d4',
                borderRadius: 10,
                fontSize: 14,
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              ↺ Start New Analysis
            </button>
          </>
        )}

        {/* ✅ ALWAYS SHOW INFRA COMPARISON */}
        <InfraComparison />

      </div>
    </div>
  );
};

export default App;