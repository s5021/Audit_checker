import axios from 'axios';
import { ChecklistResponse, AnalysisResponse, Domain, UploadedFiles, InfraComparisonResponse } from '../types';

const BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const api = axios.create({ baseURL: BASE_URL });

export const fetchChecklist = async (domain: Domain): Promise<ChecklistResponse> => {
  const { data } = await api.get<ChecklistResponse>(`/api/checklist/${domain}`);
  return data;
};

export const analyzeDocuments = async (
  domain: Domain,
  files: UploadedFiles
): Promise<AnalysisResponse> => {
  const formData = new FormData();
  formData.append('domain', domain);
  formData.append('questionnaire', files.questionnaire!);
  formData.append('requirements', files.requirements!);
  formData.append('solution', files.solution!);
  const { data } = await api.post<AnalysisResponse>('/api/analyze', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
};

export const compareInfraChecklists = async (): Promise<InfraComparisonResponse> => {
  const { data } = await api.get<InfraComparisonResponse>('/api/compare/infra');
  return data;
};