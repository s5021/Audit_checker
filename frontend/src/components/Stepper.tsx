import React from 'react';

interface Props { currentStep: number; }

const steps = [
  { label: 'Select Domain', sub: 'Choose your team' },
  { label: 'Upload Documents', sub: '3 required files' },
  { label: 'Analyze', sub: 'AI verification' },
  { label: 'View Results', sub: 'Compliance report' },
];

const Stepper: React.FC<Props> = ({ currentStep }) => (
  <div style={{ display: 'flex', alignItems: 'center', marginBottom: 28 }}>
    {steps.map((step, i) => {
      const num = i + 1;
      const isDone = currentStep > num;
      const isActive = currentStep === num;
      return (
        <React.Fragment key={i}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{
              width: 30, height: 30, borderRadius: '50%',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: 13, fontWeight: 700, flexShrink: 0,
              background: isDone || isActive ? '#0078d4' : '#f0f0f0',
              color: isDone || isActive ? '#fff' : '#888',
              border: isActive ? '3px solid rgba(0,120,212,0.25)' : 'none',
              boxSizing: 'border-box',
              transition: 'all 0.3s',
            }}>
              {isDone ? '✓' : num}
            </div>
            <div>
              <div style={{ fontSize: 13, fontWeight: 600, color: isActive ? '#0078d4' : isDone ? '#333' : '#999' }}>
                {step.label}
              </div>
              <div style={{ fontSize: 11, color: '#999' }}>{step.sub}</div>
            </div>
          </div>
          {i < steps.length - 1 && (
            <div style={{
              flex: 1, height: 2, margin: '0 12px',
              background: isDone ? '#0078d4' : '#e8e8e8',
              transition: 'background 0.3s',
            }} />
          )}
        </React.Fragment>
      );
    })}
  </div>
);

export default Stepper;