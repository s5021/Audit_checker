import React, { useState } from 'react';
import { InfraComparisonResponse } from '../types';
import { compareInfraChecklists } from '../api/auditApi';

const InfraComparison: React.FC = () => {
  const [loading, setLoading]   = useState(false);
  const [data, setData]         = useState<InfraComparisonResponse | null>(null);
  const [error, setError]       = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'common' | 'unique' | 'diff' | 'recommendations'>('common');

  const handleCompare = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await compareInfraChecklists();
      setData(result);
    } catch (e: any) {
      setError(e.response?.data?.detail || 'Comparison failed.');
    } finally {
      setLoading(false);
    }
  };

  const domainLabels: Record<string, string> = {
    'infra-avd':  'Azure AVD Specialization',
    'infra-db':   'DB Migration to Azure',
    'infra-apps': 'Migrate Enterprise Apps',
  };

  const domainColors: Record<string, string> = {
    'infra-avd':  '#0078d4',
    'infra-db':   '#107c10',
    'infra-apps': '#8764b8',
  };

  return (
    <div style={{ background: '#fff', border: '1px solid #e8e8e8', borderRadius: 12, padding: 24, marginTop: 16 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <div>
          <div style={{ fontSize: 16, fontWeight: 700, color: '#1a1a1a' }}>
            ⚖️ Infra Checklist Comparison
          </div>
          <div style={{ fontSize: 12, color: '#666', marginTop: 2 }}>
            Compare all 3 infrastructure checklists — AVD, DB Migration, Enterprise Apps
          </div>
        </div>
        <button
          onClick={handleCompare}
          disabled={loading}
          style={{ padding: '10px 20px', background: loading ? '#ccc' : '#0078d4', color: '#fff', border: 'none', borderRadius: 8, cursor: loading ? 'not-allowed' : 'pointer', fontSize: 13, fontWeight: 600 }}
        >
          {loading ? '⏳ Comparing...' : '▶ Run Comparison'}
        </button>
      </div>

      {error && (
        <div style={{ background: '#fde7e9', border: '1px solid #f5c2c2', borderRadius: 8, padding: '12px 16px', marginBottom: 16, fontSize: 13, color: '#c80000' }}>
          ⚠️ {error}
        </div>
      )}

      {loading && (
        <div style={{ textAlign: 'center', padding: 40 }}>
          <div style={{ width: 40, height: 40, border: '3px solid #f0f0f0', borderTopColor: '#0078d4', borderRadius: '50%', animation: 'spin 0.8s linear infinite', margin: '0 auto 16px' }} />
          <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
          <div style={{ fontSize: 14, color: '#666' }}>Fetching all 3 checklists and comparing with AI...</div>
        </div>
      )}

      {data && !loading && (
        <>
          {/* Summary */}
          <div style={{ background: '#f0f6ff', border: '1px solid #cce0ff', borderRadius: 10, padding: '14px 18px', marginBottom: 20 }}>
            <div style={{ fontSize: 13, fontWeight: 700, color: '#0078d4', marginBottom: 6 }}>📋 Summary</div>
            <div style={{ fontSize: 13, color: '#333' }}>{data.summary}</div>
          </div>

          {/* Item counts */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 12, marginBottom: 20 }}>
            {Object.entries(data.total_items).map(([domain, count]) => (
              <div key={domain} style={{ background: '#f8f8f8', borderRadius: 10, padding: 14, textAlign: 'center', borderTop: `3px solid ${domainColors[domain] || '#ccc'}` }}>
                <div style={{ fontSize: 24, fontWeight: 700, color: domainColors[domain] || '#333' }}>{count}</div>
                <div style={{ fontSize: 11, color: '#666', marginTop: 4 }}>{domainLabels[domain] || domain}</div>
              </div>
            ))}
          </div>

          {/* Tabs */}
          <div style={{ display: 'flex', gap: 8, marginBottom: 16, borderBottom: '1px solid #f0f0f0', paddingBottom: 8 }}>
            {[
              { key: 'common',          label: `🤝 Common (${data.common_requirements.length})` },
              { key: 'unique',          label: '🔑 Unique per Checklist' },
              { key: 'diff',            label: `⚡ Key Differences (${data.key_differences.length})` },
              { key: 'recommendations', label: `💡 Recommendations (${data.recommendations.length})` },
            ].map(tab => (
              <button
                key={tab.key}
                onClick={() => setActiveTab(tab.key as any)}
                style={{ padding: '6px 14px', borderRadius: 8, border: `1px solid ${activeTab === tab.key ? '#0078d4' : '#e0e0e0'}`, background: activeTab === tab.key ? '#e6f3ff' : '#fff', color: activeTab === tab.key ? '#0078d4' : '#666', fontSize: 12, fontWeight: 600, cursor: 'pointer' }}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Common requirements */}
          {activeTab === 'common' && (
            <div>
              <div style={{ fontSize: 13, color: '#666', marginBottom: 12 }}>
                These requirements appear across ALL 3 infra checklists:
              </div>
              {data.common_requirements.map((req, i) => (
                <div key={i} style={{ display: 'flex', gap: 12, padding: '10px 14px', background: i % 2 === 0 ? '#f8f8f8' : '#fff', borderRadius: 8, marginBottom: 4 }}>
                  <span style={{ color: '#107c10', fontWeight: 700, flexShrink: 0 }}>✓</span>
                  <span style={{ fontSize: 13, color: '#333' }}>{req}</span>
                </div>
              ))}
            </div>
          )}

          {/* Unique items */}
          {activeTab === 'unique' && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16 }}>
              {Object.entries(data.unique_to).map(([domain, items]) => (
                <div key={domain} style={{ border: `1px solid ${domainColors[domain] || '#ccc'}`, borderRadius: 10, overflow: 'hidden' }}>
                  <div style={{ padding: '10px 14px', background: domainColors[domain] || '#ccc', color: '#fff', fontSize: 12, fontWeight: 700 }}>
                    {domainLabels[domain] || domain}
                    <span style={{ marginLeft: 8, opacity: 0.8 }}>({items.length} unique)</span>
                  </div>
                  <div style={{ padding: 12 }}>
                    {items.length > 0 ? items.map((item, i) => (
                      <div key={i} style={{ fontSize: 12, color: '#333', padding: '6px 0', borderBottom: i < items.length - 1 ? '1px solid #f0f0f0' : 'none' }}>
                        • {item}
                      </div>
                    )) : (
                      <div style={{ fontSize: 12, color: '#999', fontStyle: 'italic' }}>No unique items</div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Key differences */}
          {activeTab === 'diff' && (
            <div>
              {data.key_differences.map((diff, i) => (
                <div key={i} style={{ display: 'flex', gap: 12, padding: '12px 14px', background: i % 2 === 0 ? '#fff8e1' : '#fff', border: '1px solid #ffe082', borderRadius: 8, marginBottom: 8 }}>
                  <span style={{ color: '#7a5f00', fontWeight: 700, flexShrink: 0 }}>⚡</span>
                  <span style={{ fontSize: 13, color: '#5a4000' }}>{diff}</span>
                </div>
              ))}
            </div>
          )}

          {/* Recommendations */}
          {activeTab === 'recommendations' && (
            <div>
              {data.recommendations.map((rec, i) => (
                <div key={i} style={{ display: 'flex', gap: 12, padding: '12px 14px', background: '#f0f6ff', border: '1px solid #cce0ff', borderRadius: 8, marginBottom: 8 }}>
                  <span style={{ color: '#0078d4', fontWeight: 700, flexShrink: 0 }}>💡</span>
                  <span style={{ fontSize: 13, color: '#003a75' }}>{rec}</span>
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default InfraComparison;