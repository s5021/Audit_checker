import React, { useRef } from 'react';
import { UploadedFiles } from '../types';

interface Props {
  files: UploadedFiles;
  onChange: (files: UploadedFiles) => void;
}

const uploadFields: {
  key: keyof UploadedFiles;
  label: string;
  icon: string;
  format: string;
  accept: string;
}[] = [
  {
    key: 'questionnaire',
    label: 'Questionnaire',
    icon: '📊',
    format: 'PDF, Excel or Word',
    accept: '.pdf,.xlsx,.xls,.docx,.doc',
  },
  {
    key: 'requirements',
    label: 'Requirement Gathering',
    icon: '📋',
    format: 'PDF or Word',
    accept: '.pdf,.docx,.doc',
  },
  {
    key: 'solution',
    label: 'Solution Document',
    icon: '📄',
    format: 'PDF or Word',
    accept: '.pdf,.docx,.doc',
  },
];

const DocumentUpload: React.FC<Props> = ({ files, onChange }) => {
  const questionnaireRef = useRef<HTMLInputElement>(null);
  const requirementsRef  = useRef<HTMLInputElement>(null);
  const solutionRef      = useRef<HTMLInputElement>(null);

  const refs: Record<keyof UploadedFiles, React.RefObject<HTMLInputElement>> = {
    questionnaire: questionnaireRef,
    requirements:  requirementsRef,
    solution:      solutionRef,
  };

  const handleFileChange = (key: keyof UploadedFiles, file: File | null) => {
    onChange({ ...files, [key]: file });
  };

  const handleDrop = (key: keyof UploadedFiles, e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file) handleFileChange(key, file);
  };

  const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
  };

  return (
    <div style={{
      background: '#fff',
      border: '1px solid #e8e8e8',
      borderRadius: 12,
      padding: '20px 24px',
      marginBottom: 16,
    }}>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 4 }}>
        <span style={{ fontSize: 14, fontWeight: 700, color: '#1a1a1a' }}>
          Upload Project Documents
        </span>
        <span style={{
          fontSize: 10, fontWeight: 700, padding: '2px 8px',
          borderRadius: 100, background: '#fde7e9', color: '#c80000',
        }}>
          All 3 Required
        </span>
      </div>
      <p style={{ fontSize: 12, color: '#666', marginBottom: 18 }}>
        Upload all three documents for a complete compliance analysis. Drag and drop or click to browse.
      </p>

      {/* Upload boxes */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 14 }}>
        {uploadFields.map((field) => {
          const file = files[field.key];
          const isUploaded = !!file;

          return (
            <div
              key={field.key}
              onClick={() => refs[field.key].current?.click()}
              onDragOver={handleDragOver}
              onDrop={(e) => handleDrop(field.key, e)}
              style={{
                border: `2px dashed ${isUploaded ? '#107c10' : '#ccc'}`,
                borderRadius: 10,
                padding: '20px 14px',
                cursor: 'pointer',
                textAlign: 'center',
                background: isUploaded ? '#f1faf1' : '#fafafa',
                transition: 'all 0.2s',
              }}
            >
              <input
                ref={refs[field.key]}
                type="file"
                accept={field.accept}
                style={{ display: 'none' }}
                onChange={(e) => handleFileChange(field.key, e.target.files?.[0] ?? null)}
              />

              <div style={{ fontSize: 24, marginBottom: 10 }}>
                {isUploaded ? '✅' : field.icon}
              </div>

              <div style={{ fontSize: 13, fontWeight: 700, color: '#1a1a1a', marginBottom: 4 }}>
                {field.label}
              </div>

              <div style={{ fontSize: 11, color: '#888', marginBottom: 8 }}>
                {field.format}
              </div>

              {isUploaded ? (
                <div style={{
                  fontSize: 11, color: '#107c10', fontWeight: 600,
                  background: '#dff6dd', borderRadius: 6,
                  padding: '3px 8px', wordBreak: 'break-all',
                }}>
                  {file.name}
                </div>
              ) : (
                <div style={{ fontSize: 11, color: '#999' }}>
                  Click or drag and drop
                </div>
              )}

              {isUploaded && (
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleFileChange(field.key, null);
                  }}
                  style={{
                    marginTop: 8, fontSize: 10, color: '#c80000',
                    background: 'none', border: 'none',
                    cursor: 'pointer', padding: 0,
                  }}
                >
                  Remove
                </button>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default DocumentUpload;