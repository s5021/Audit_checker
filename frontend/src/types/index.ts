export type Domain = 'data' | 'ai' | 'infra' | 'msp' | 'infra-avd' | 'infra-db' | 'infra-apps';

export interface ChecklistItem {
  id: string;
  item: string;
  category: string;
}

export interface ChecklistResponse {
  domain: string;
  items: ChecklistItem[];
  total: number;
}

export interface ComplianceResult {
  item_id: string;
  item: string;
  status: 'compliant' | 'non_compliant' | 'partial';
  source_documents: string[];
  evidence: string | null;
  suggestion: string | null;
  confidence: number;
  coverage: string;
}

export interface AnalysisResponse {
  domain: string;
  total_items: number;
  compliant: number;
  non_compliant: number;
  partial: number;
  compliance_percentage: number;
  results: ComplianceResult[];
  processing_time_seconds: number;
}

export interface UploadedFiles {
  questionnaire: File | null;
  requirements: File | null;
  solution: File | null;
}

export interface InfraComparisonResponse {
  summary: string;
  total_items: Record<string, number>;
  common_requirements: string[];
  unique_to: Record<string, string[]>;
  key_differences: string[];
  recommendations: string[];
}

export interface SubDomain {
  key: string;
  label: string;
  description: string;
}

export interface DomainConfig {
  key: Domain;
  label: string;
  icon: string;
  desc: string;
  disabled?: boolean;
  subDomains?: SubDomain[];
}