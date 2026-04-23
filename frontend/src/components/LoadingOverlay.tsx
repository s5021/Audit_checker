import React, { useEffect, useState } from 'react';

const messages = [
  '🔍 Fetching checklist from Azure Blob Storage...',
  '📄 Extracting text from your documents...',
  '🤖 Sending to Azure OpenAI GPT-4o...',
  '🔗 Mapping documents to checklist items...',
  '📊 Generating compliance report...',
];

const LoadingOverlay: React.FC = () => {
  const [msgIndex, setMsgIndex] = useState(0);
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    const msgTimer = setInterval(() => {
      setMsgIndex(i => (i + 1 < messages.length ? i + 1 : i));
    }, 2500);
    const progTimer = setInterval(() => {
      setProgress(p => Math.min(p + 2, 90));
    }, 200);
    return () => { clearInterval(msgTimer); clearInterval(progTimer); };
  }, []);

  return (
    <div style={{
      background: '#fff', border: '1px solid #e8e8e8',
      borderRadius: 12, padding: '48px 24px', textAlign: 'center', marginTop: 16,
    }}>
      {/* Spinning ring */}
      <div style={{
        width: 52, height: 52, margin: '0 auto 24px',
        borderRadius: '50%', border: '4px solid #e8e8e8',
        borderTopColor: '#0078d4',
        animation: 'spin 0.8s linear infinite',
      }} />
      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>

      <div style={{ fontSize: 15, fontWeight: 600, color: '#1a1a1a', marginBottom: 8 }}>
        Analyzing Your Documents
      </div>
      <div style={{ fontSize: 13, color: '#666', marginBottom: 28, minHeight: 20, transition: 'all 0.3s' }}>
        {messages[msgIndex]}
      </div>

      {/* Progress bar */}
      <div style={{
        maxWidth: 360, margin: '0 auto',
        background: '#f0f0f0', borderRadius: 100, height: 6, overflow: 'hidden',
      }}>
        <div style={{
          width: `${progress}%`, height: '100%',
          background: 'linear-gradient(90deg, #0078d4, #40a9ff)',
          borderRadius: 100, transition: 'width 0.3s ease',
        }} />
      </div>
      <div style={{ fontSize: 11, color: '#999', marginTop: 8 }}>{progress}% complete</div>
    </div>
  );
};

export default LoadingOverlay;