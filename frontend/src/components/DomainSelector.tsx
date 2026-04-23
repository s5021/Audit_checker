import React, { useState, useRef, useEffect } from 'react';
import { Domain, DomainConfig, SubDomain } from '../types';
import { fetchChecklist } from '../api/auditApi';

interface Props {
  selected: Domain | null;
  selectedSub: string | null;
  onSelect: (domain: Domain, subDomain?: string) => void;
}

const DOMAINS: DomainConfig[] = [
  {
    key: 'data',
    label: 'Data',
    icon: '🗄️',
    desc: 'Analytics on Microsoft Azure',
    disabled: false,
  },
  {
    key: 'ai',
    label: 'AI',
    icon: '🤖',
    desc: 'Coming soon',
    disabled: true,
  },
  {
    key: 'infra',
    label: 'Infra',
    icon: '⚙️',
    desc: 'Infrastructure Specializations',
    disabled: false,
    subDomains: [
      { key: 'infra-avd', label: 'Azure AVD Specialization', description: 'Azure Virtual Desktop audit checklist' },
      { key: 'infra-db', label: 'DB Migration to Azure', description: 'Infrastructure DB migration checklist' },
      { key: 'infra-apps', label: 'Migrate Enterprise Apps', description: 'Enterprise apps migration checklist' },
    ],
  },
  {
    key: 'msp',
    label: 'MSP',
    icon: '🔗',
    desc: 'Azure Expert MSP Full Audit',
    disabled: false,
  },
];

const DomainSelector: React.FC<Props> = ({ selected, selectedSub, onSelect }) => {
  const [checklistCounts, setChecklistCounts] = useState<Record<string, number>>({});
  const [loadingDomain, setLoadingDomain] = useState<string | null>(null);
  const [openDropdown, setOpenDropdown] = useState<string | null>(null);
  const [hoveredSub, setHoveredSub] = useState<string | null>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleOutsideClick = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setOpenDropdown(null);
      }
    };
    document.addEventListener('mousedown', handleOutsideClick);
    return () => document.removeEventListener('mousedown', handleOutsideClick);
  }, []);

  const loadCount = async (key: string) => {
    if (checklistCounts[key] !== undefined) return;
    setLoadingDomain(key);
    try {
      const data = await fetchChecklist(key as Domain);
      setChecklistCounts((prev: Record<string, number>) => ({ ...prev, [key]: data.total }));
    } catch {
      setChecklistCounts((prev: Record<string, number>) => ({ ...prev, [key]: 0 }));
    } finally {
      setLoadingDomain(null);
    }
  };

  const handleCardClick = (domain: DomainConfig) => {
    if (domain.disabled) return;
    if (domain.subDomains) {
      setOpenDropdown(openDropdown === domain.key ? null : domain.key);
      return;
    }
    onSelect(domain.key);
    loadCount(domain.key);
  };

  const handleSubClick = (parentKey: Domain, sub: SubDomain) => {
    setOpenDropdown(null);
    onSelect(parentKey, sub.key);
    loadCount(sub.key);
  };

  const getCount = (key: string) => {
    if (loadingDomain === key) return 'Loading...';
    const n = checklistCounts[key];
    if (n !== undefined) return `${n} checklist items`;
    return 'Click to load';
  };

  const isCardSelected = (domain: DomainConfig) => {
    if (domain.subDomains) return selected === domain.key && !!selectedSub;
    return selected === domain.key;
  };

  return (
    <div style={{ background: '#fff', border: '1px solid #e8e8e8', borderRadius: 12, padding: '20px 24px', marginBottom: 16 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 4 }}>
        <span style={{ fontSize: 14, fontWeight: 700, color: '#1a1a1a' }}>Select Specialization</span>
        <span style={{ fontSize: 10, fontWeight: 700, padding: '2px 8px', borderRadius: 100, background: '#fde7e9', color: '#c80000' }}>Required</span>
      </div>
      <p style={{ fontSize: 12, color: '#666', marginBottom: 18 }}>
        Choose the Microsoft Azure specialization to load the corresponding audit checklist.
      </p>

      <div ref={dropdownRef} style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 12 }}>
        {DOMAINS.map((domain: DomainConfig) => {
          const sel = isCardSelected(domain);
          const hasDropdown = !!domain.subDomains;
          const isOpen = openDropdown === domain.key;

          return (
            <div key={domain.key} style={{ position: 'relative' }}>
              {/* Main card */}
              <div
                onClick={() => handleCardClick(domain)}
                style={{
                  border: `2px solid ${sel || isOpen ? '#0078d4' : domain.disabled ? '#f0f0f0' : '#e8e8e8'}`,
                  borderRadius: 10,
                  padding: '16px 12px',
                  cursor: domain.disabled ? 'not-allowed' : 'pointer',
                  textAlign: 'center',
                  background: sel ? '#e6f3ff' : isOpen ? '#f0f6ff' : domain.disabled ? '#f9f9f9' : '#fafafa',
                  opacity: domain.disabled ? 0.5 : 1,
                  transition: 'all 0.2s',
                  userSelect: 'none',
                  position: 'relative',
                }}
              >
                {sel && (
                  <div style={{ position: 'absolute', top: 8, right: 8, width: 18, height: 18, borderRadius: '50%', background: '#0078d4', color: '#fff', fontSize: 11, fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>✓</div>
                )}
                {domain.disabled && (
                  <div style={{ position: 'absolute', top: 8, right: 8, fontSize: 10, fontWeight: 700, padding: '2px 6px', borderRadius: 100, background: '#f0f0f0', color: '#999' }}>Soon</div>
                )}
                <div style={{ fontSize: 26, marginBottom: 8 }}>{domain.icon}</div>
                <div style={{ fontSize: 14, fontWeight: 700, color: '#1a1a1a', marginBottom: 3 }}>
                  {domain.label}
                  {hasDropdown && <span style={{ marginLeft: 5, fontSize: 10, color: '#0078d4' }}>{isOpen ? '▲' : '▼'}</span>}
                </div>
                <div style={{ fontSize: 11, color: '#666', marginBottom: 6 }}>{domain.desc}</div>
                {!hasDropdown && !domain.disabled && (
                  <div style={{ fontSize: 11, color: sel ? '#0078d4' : '#999', fontWeight: 500 }}>{getCount(domain.key)}</div>
                )}
                {hasDropdown && sel && selectedSub && (
                  <div style={{ fontSize: 10, color: '#0078d4', fontWeight: 600, marginTop: 4, padding: '2px 6px', background: '#ddeeff', borderRadius: 4, display: 'inline-block' }}>
                    {domain.subDomains?.find(s => s.key === selectedSub)?.label}
                  </div>
                )}
              </div>

              {/* Dropdown */}
              {hasDropdown && isOpen && (
                <div style={{ position: 'absolute', top: 'calc(100% + 6px)', left: 0, right: 0, background: '#fff', border: '1.5px solid #0078d4', borderRadius: 10, boxShadow: '0 8px 24px rgba(0,120,212,0.15)', zIndex: 999, overflow: 'hidden' }}>
                  <div style={{ padding: '8px 14px', background: '#0078d4', color: '#fff', fontSize: 11, fontWeight: 600 }}>
                    Choose Infra Specialization
                  </div>
                  {domain.subDomains?.map((sub: SubDomain, idx: number) => {
                    const isSubSelected = selectedSub === sub.key;
                    const isHovered = hoveredSub === sub.key;
                    return (
                      <div
                        key={sub.key}
                        onClick={(e) => { e.stopPropagation(); handleSubClick(domain.key, sub); }}
                        onMouseEnter={() => setHoveredSub(sub.key)}
                        onMouseLeave={() => setHoveredSub(null)}
                        style={{
                          padding: '12px 14px',
                          cursor: 'pointer',
                          borderTop: idx > 0 ? '1px solid #f0f0f0' : 'none',
                          background: isSubSelected ? '#e6f3ff' : isHovered ? '#f5f9ff' : '#fff',
                          transition: 'background 0.15s',
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                        }}
                      >
                        <div>
                          <div style={{ fontSize: 13, fontWeight: 600, color: isSubSelected ? '#0078d4' : '#1a1a1a', marginBottom: 2 }}>{sub.label}</div>
                          <div style={{ fontSize: 11, color: '#888' }}>{sub.description}</div>
                          <div style={{ fontSize: 10, color: '#0078d4', marginTop: 2 }}>{getCount(sub.key)}</div>
                        </div>
                        {isSubSelected && (
                          <div style={{ width: 20, height: 20, borderRadius: '50%', background: '#0078d4', color: '#fff', fontSize: 11, fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>✓</div>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default DomainSelector;