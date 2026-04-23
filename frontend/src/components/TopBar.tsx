import React from 'react';

const TopBar: React.FC = () => (
  <div style={{
    background: '#0078d4',
    height: 48,
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: '0 28px',
    position: 'sticky',
    top: 0,
    zIndex: 100,
  }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
      {/* Microsoft logo grid */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2, width: 18, height: 18 }}>
        {['#f25022','#7fba00','#00a4ef','#ffb900'].map((c, i) => (
          <div key={i} style={{ background: c, width: 8, height: 8 }} />
        ))}
      </div>
      <span style={{ color: '#fff', fontWeight: 700, fontSize: 15, letterSpacing: 0.2 }}>
        Internal Audit Checker
      </span>
      <div style={{ width: 1, height: 20, background: 'rgba(255,255,255,0.3)' }} />
      <span style={{ color: 'rgba(255,255,255,0.85)', fontSize: 13 }}>
        Azure AI-Powered Compliance Validator
      </span>
    </div>
    <div style={{
      width: 32, height: 32, borderRadius: '50%',
      background: 'rgba(255,255,255,0.2)',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      color: '#fff', fontWeight: 700, fontSize: 12,
    }}>MS</div>
  </div>
);

export default TopBar;