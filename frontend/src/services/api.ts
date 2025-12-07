/**
 * API Client for LeadForge Backend
 */

import axios from 'axios';
import type { Lead, LeadDetail, EnrichmentJob, LeadFilters } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const api = {
  // Lead Management
  async uploadCSV(file: File, autoEnrich: boolean = true) {
    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post(
      `/api/leads/upload?auto_enrich=${autoEnrich}`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  },

  async createLead(companyName: string, domain?: string, industry?: string, autoEnrich: boolean = false) {
    const response = await apiClient.post(
      `/api/leads/manual?auto_enrich=${autoEnrich}`,
      {
        company_name: companyName,
        domain,
        industry,
      }
    );
    return response.data;
  },

  async getLeads(filters: Partial<LeadFilters> = {}) {
    const params = new URLSearchParams();

    params.append('min_score', (filters.min_score ?? 0).toString());
    params.append('max_score', (filters.max_score ?? 100).toString());
    if (filters.industry) params.append('industry', filters.industry);
    if (filters.status) params.append('status', filters.status);
    params.append('page', (filters.page ?? 1).toString());
    params.append('page_size', (filters.page_size ?? 50).toString());

    const response = await apiClient.get<{ leads: Lead[]; total: number }>('/api/leads', { params });
    return response.data;
  },

  async getLead(leadId: number) {
    const response = await apiClient.get<LeadDetail>(`/api/leads/${leadId}`);
    return response.data;
  },

  async deleteLead(leadId: number) {
    const response = await apiClient.delete(`/api/leads/${leadId}`);
    return response.data;
  },

  async exportLeads(filters: Partial<LeadFilters> = {}) {
    const params = new URLSearchParams();

    params.append('min_score', (filters.min_score ?? 0).toString());
    params.append('max_score', (filters.max_score ?? 100).toString());
    if (filters.industry) params.append('industry', filters.industry);
    if (filters.status) params.append('status', filters.status);

    const response = await apiClient.get('/api/leads/export/csv', {
      params,
      responseType: 'blob',
    });
    return response.data;
  },

  // Enrichment Jobs
  async startEnrichment(leadIds: number[]) {
    const response = await apiClient.post<EnrichmentJob>('/api/enrichment/start', {
      lead_ids: leadIds,
    });
    return response.data;
  },

  async getJob(jobId: number) {
    const response = await apiClient.get<EnrichmentJob>(`/api/enrichment/jobs/${jobId}`);
    return response.data;
  },

  async getJobLeads(jobId: number) {
    const response = await apiClient.get<Lead[]>(`/api/enrichment/jobs/${jobId}/leads`);
    return response.data;
  },
};
