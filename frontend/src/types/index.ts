// Type definitions for LeadForge API

export interface Lead {
  id: number;
  company_name: string;
  domain?: string | null;
  industry?: string | null;
  status: string;
  overall_score: number;
  created_at: string;
  updated_at: string;
}

export interface CompanyData {
  id: number;
  lead_id: number;
  headcount?: number | null;
  funding_stage?: string | null;
  funding_amount?: number | null;
  founded_year?: number | null;
  location?: string | null;
  description?: string | null;
  growth_signals?: Record<string, boolean> | null;
  tech_stack?: string[] | null;
  created_at: string;
}

export interface Personnel {
  id: number;
  lead_id: number;
  name?: string | null;
  title?: string | null;
  department?: string | null;
  linkedin_url?: string | null;
  recent_job_change: boolean;
  created_at: string;
}

export interface LeadScore {
  id: number;
  lead_id: number;
  overall_score: number;
  company_fit_score?: number | null;
  buying_signal_score?: number | null;
  personnel_score?: number | null;
  reasoning?: string | null;
  created_at: string;
}

export interface OutreachTemplate {
  id: number;
  lead_id: number;
  subject_line?: string | null;
  email_body?: string | null;
  talking_points?: string[] | null;
  personalization_notes?: string | null;
  created_at: string;
}

export interface LeadDetail extends Lead {
  company_data?: CompanyData | null;
  personnel: Personnel[];
  scoring?: LeadScore | null;
  outreach?: OutreachTemplate | null;
}

export interface EnrichmentJob {
  id: number;
  total_leads: number;
  processed_leads: number;
  failed_leads: number;
  status: string;
  started_at: string;
  completed_at?: string | null;
}

export interface LeadFilters {
  min_score: number;
  max_score: number;
  industry?: string;
  status?: string;
  page: number;
  page_size: number;
}
