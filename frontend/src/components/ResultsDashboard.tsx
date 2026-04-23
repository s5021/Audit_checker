import React, { useState } from 'react';
import { AnalysisResponse, ComplianceResult } from '../types';

interface Props { data: AnalysisResponse; }

const statusConfig = {
  compliant:     { label: '✓ Compliant',     bg: '#dff6dd', color: '#0e700e' },
  non_compliant: { label: '✗ Non-Compliant', bg: '#fde7e9', color: '#c80000' },
  partial:       { label: '~ Partial',        bg: '#fff4ce', color: '#7a5f00' },
};

const docColor: Record<string, string> = {
  'Questionnaire':        '#0078d4',
  'Requirement Gathering':'#107c10',
  'Solution Document':    '#8764b8',
};

const ResultsDashboard: React.FC<Props> = ({ data }) => {
  const [filter, setFilter] = useState<'all' | 'compliant' | 'non_compliant' | 'partial'>('all');
  const [expandedRow, setExpandedRow] = useState<string | null>(null);

  const pct   = data.compliance_percentage;
  const color = pct >= 75 ? '#107c10' : pct >= 50 ? '#7a5f00' : '#c80000';
  const statusLabel = pct >= 75 ? '✅ Largely Compliant' : pct >= 50 ? '⚠️ Partially Compliant' : '❌ Needs Attention';

  const filtered = filter === 'all'
    ? data.results
    : data.results.filter(r => r.status === filter);

  // Document coverage summary
  const docSummary: Record<string, number> = {};
  data.results.forEach(r => {
    (r.source_documents || []).forEach(doc => {
      docSummary[doc] = (docSummary[doc] || 0) + 1;
    });
  });

  const exportCSV = () => {
    const headers = ['Item ID', 'Item', 'Status', 'Source Documents', 'Coverage', 'Evidence', 'Suggestion', 'Compliance'];
    const rows = data.results.map(r => [
      r.item_id,
      `"${r.item}"`,
      r.status,
      `"${(r.source_documents || []).join(', ')}"`,
      r.coverage || 'none',
      `"${r.evidence || ''}"`,
      `"${r.suggestion || ''}"`,
      `${Math.round(r.confidence * 100)}%`,
    ]);
    const csv  = [headers, ...rows].map(r => r.join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href = url;
    a.download = `audit-report-${data.domain}.csv`;
    a.click();
  };

  return (
    <div style={{ background: '#fff', border: '1px solid #e8e8e8', borderRadius: 12, padding: 24, marginTop: 16 }}>

      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <div>
          <div style={{ fontSize: 16, fontWeight: 700, color: '#1a1a1a' }}>
            Compliance Results — {data.domain.toUpperCase()} Specialization
          </div>
          <div style={{ fontSize: 12, color: '#666', marginTop: 2 }}>
            Processed in {data.processing_time_seconds}s • {data.total_items} controls checked
          </div>
        </div>
        <button onClick={exportCSV} style={{ padding: '8px 16px', background: '#0078d4', color: '#fff', border: 'none', borderRadius: 8, cursor: 'pointer', fontSize: 13, fontWeight: 600 }}>
          ⬇ Export CSV
        </button>
      </div>

      {/* Status banner */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 20, background: color === '#107c10' ? '#f1faf1' : color === '#7a5f00' ? '#fffcf0' : '#fef6f6', border: `1px solid ${color === '#107c10' ? '#c3e6c3' : color === '#7a5f00' ? '#ffe5a3' : '#f5c2c2'}`, borderRadius: 10, padding: '16px 20px', marginBottom: 20 }}>
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: 15, fontWeight: 700, color }}>{statusLabel}</div>
          <div style={{ fontSize: 12, color: '#666', marginTop: 2 }}>
            {data.compliant} of {data.total_items} controls fully compliant
          </div>
        </div>
        <div style={{ fontSize: 36, fontWeight: 700, color }}>{pct}%</div>
      </div>

      {/* Metric cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 12, marginBottom: 20 }}>
        {[
          { label: 'Compliant',     value: data.compliant,     color: '#107c10', bg: '#f1faf1' },
          { label: 'Non-Compliant', value: data.non_compliant, color: '#c80000', bg: '#fef6f6' },
          { label: 'Partial',       value: data.partial,       color: '#7a5f00', bg: '#fffcf0' },
          { label: 'Total Checked', value: data.total_items,   color: '#1a1a1a', bg: '#f5f5f5' },
        ].map(m => (
          <div key={m.label} style={{ background: m.bg, borderRadius: 10, padding: 14, textAlign: 'center' }}>
            <div style={{ fontSize: 28, fontWeight: 700, color: m.color }}>{m.value}</div>
            <div style={{ fontSize: 11, color: '#666', marginTop: 4 }}>{m.label}</div>
          </div>
        ))}
      </div>

      {/* Document Coverage Summary */}
      {Object.keys(docSummary).length > 0 && (
        <div style={{ background: '#f8f9fa', borderRadius: 10, padding: '14px 18px', marginBottom: 20 }}>
          <div style={{ fontSize: 13, fontWeight: 700, color: '#1a1a1a', marginBottom: 10 }}>
            📂 Document Coverage Summary
          </div>
          <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
            {Object.entries(docSummary).map(([doc, count]) => (
              <div key={doc} style={{ display: 'flex', alignItems: 'center', gap: 8, background: '#fff', border: `1px solid ${docColor[doc] || '#ccc'}`, borderRadius: 8, padding: '6px 12px' }}>
                <div style={{ width: 8, height: 8, borderRadius: '50%', background: docColor[doc] || '#ccc' }} />
                <span style={{ fontSize: 12, fontWeight: 600, color: docColor[doc] || '#333' }}>{doc}</span>
                <span style={{ fontSize: 12, color: '#666' }}>— evidence in {count} controls</span>
              </div>
            ))}
            {data.results.filter(r => (r.source_documents || []).length === 0).length > 0 && (
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, background: '#fff', border: '1px solid #ccc', borderRadius: 8, padding: '6px 12px' }}>
                <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#c80000' }} />
                <span style={{ fontSize: 12, fontWeight: 600, color: '#c80000' }}>Not Found</span>
                <span style={{ fontSize: 12, color: '#666' }}>— {data.results.filter(r => (r.source_documents || []).length === 0).length} controls missing</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Filter tabs */}
      <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
        {(['all', 'compliant', 'non_compliant', 'partial'] as const).map(f => (
          <button key={f} onClick={() => setFilter(f)} style={{ padding: '6px 14px', borderRadius: 100, border: `1px solid ${filter === f ? '#0078d4' : '#e0e0e0'}`, background: filter === f ? '#e6f3ff' : '#fff', color: filter === f ? '#0078d4' : '#666', fontSize: 12, fontWeight: 600, cursor: 'pointer' }}>
            {f === 'all' ? `All (${data.total_items})` : f === 'compliant' ? `✓ Compliant (${data.compliant})` : f === 'non_compliant' ? `✗ Non-Compliant (${data.non_compliant})` : `~ Partial (${data.partial})`}
          </button>
        ))}
      </div>

      {/* Results table */}
      <div style={{ border: '1px solid #f0f0f0', borderRadius: 10, overflow: 'hidden' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
          <thead>
            <tr style={{ background: '#f7f7f7' }}>
              {['ID', 'Checklist Control', 'Status', 'Source Documents', 'Compliance', 'Details'].map((h, i) => (
                <th key={h} style={{ textAlign: 'left', padding: '10px 14px', fontWeight: 600, color: '#555', fontSize: 11, textTransform: 'uppercase', letterSpacing: '0.04em', width: i === 1 ? '30%' : i === 3 ? '18%' : 'auto' }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filtered.map((r, i) => {
              const sc        = statusConfig[r.status];
              const isExpanded = expandedRow === r.item_id;
              const sourceDocs = r.source_documents || [];

              return (
                <React.Fragment key={r.item_id}>
                  <tr
                    style={{ borderTop: '1px solid #f0f0f0', background: i % 2 === 0 ? '#fff' : '#fafafa', cursor: 'pointer' }}
                    onClick={() => setExpandedRow(isExpanded ? null : r.item_id)}
                  >
                    <td style={{ padding: '12px 14px', color: '#888', fontSize: 11, fontWeight: 600 }}>{r.item_id}</td>
                    <td style={{ padding: '12px 14px', fontWeight: 500, color: '#1a1a1a' }}>{r.item}</td>
                    <td style={{ padding: '12px 14px' }}>
                      <span style={{ display: 'inline-block', padding: '3px 10px', borderRadius: 100, background: sc.bg, color: sc.color, fontSize: 11, fontWeight: 700 }}>{sc.label}</span>
                    </td>
                    <td style={{ padding: '12px 14px' }}>
                      {sourceDocs.length > 0 ? (
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
                          {sourceDocs.map(doc => (
                            <span key={doc} style={{ fontSize: 10, fontWeight: 600, padding: '2px 7px', borderRadius: 100, background: `${docColor[doc]}20` || '#f0f0f0', color: docColor[doc] || '#666', border: `1px solid ${docColor[doc]}40` || '#ccc', whiteSpace: 'nowrap' }}>
                              {doc === 'Requirement Gathering' ? 'Requirements' : doc}
                            </span>
                          ))}
                        </div>
                      ) : (
                        <span style={{ fontSize: 11, color: '#c80000', fontStyle: 'italic' }}>Not found</span>
                      )}
                    </td>
                    <td style={{ padding: '12px 14px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                        <div style={{ flex: 1, height: 6, background: '#f0f0f0', borderRadius: 100, overflow: 'hidden' }}>
                          <div style={{ width: `${Math.round(r.confidence * 100)}%`, height: '100%', background: r.confidence > 0.7 ? '#0078d4' : '#ffb900', borderRadius: 100 }} />
                        </div>
                        <span style={{ fontSize: 11, color: '#666', minWidth: 30 }}>{Math.round(r.confidence * 100)}%</span>
                      </div>
                    </td>
                    <td style={{ padding: '12px 14px', color: '#0078d4', fontSize: 12 }}>
                      {isExpanded ? '▲ Hide' : '▼ Show'}
                    </td>
                  </tr>

                  {/* Expanded row */}
                  {isExpanded && (
                    <tr style={{ borderTop: '1px solid #f0f0f0', background: '#f9fbff' }}>
                      <td colSpan={6} style={{ padding: '14px 20px' }}>
                        {/* Document mapping */}
                        {sourceDocs.length > 0 && (
                          <div style={{ marginBottom: 10 }}>
                            <span style={{ fontSize: 11, fontWeight: 700, color: '#0078d4' }}>
                              📂 Found in:
                            </span>
                            <span style={{ fontSize: 12, color: '#333', marginLeft: 6 }}>
                              {sourceDocs.join(' + ')}
                            </span>
                          </div>
                        )}

                        {/* Evidence */}
                        {r.evidence && (
                          <div style={{ marginBottom: 10 }}>
                            <span style={{ fontSize: 11, fontWeight: 700, color: '#107c10', marginRight: 8 }}>
                              📎 Evidence:
                            </span>
                            <span style={{ fontSize: 12, color: '#333' }}>{r.evidence}</span>
                          </div>
                        )}

                        {/* Coverage */}
                        <div style={{ marginBottom: r.suggestion ? 10 : 0 }}>
                          <span style={{ fontSize: 11, fontWeight: 700, color: '#555', marginRight: 8 }}>
                            📊 Coverage:
                          </span>
                          <span style={{
                            fontSize: 11, fontWeight: 600, padding: '2px 8px', borderRadius: 100,
                            background: r.coverage === 'full' ? '#dff6dd' : r.coverage === 'partial' ? '#fff4ce' : '#fde7e9',
                            color: r.coverage === 'full' ? '#107c10' : r.coverage === 'partial' ? '#7a5f00' : '#c80000',
                          }}>
                            {r.coverage === 'full' ? '✓ Fully covered' : r.coverage === 'partial' ? '~ Partially covered' : '✗ Not covered'}
                          </span>
                        </div>

                        {/* Suggestion */}
                        {r.suggestion && (
                          <div style={{ background: '#fff8e1', border: '1px solid #ffe082', borderRadius: 8, padding: '10px 14px', marginTop: 8 }}>
                            <span style={{ fontSize: 11, fontWeight: 700, color: '#7a5f00', marginRight: 8 }}>
                              💡 Suggestion:
                            </span>
                            <span style={{ fontSize: 12, color: '#5a4000' }}>{r.suggestion}</span>
                          </div>
                        )}
                      </td>
                    </tr>
                  )}
                </React.Fragment>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ResultsDashboard;