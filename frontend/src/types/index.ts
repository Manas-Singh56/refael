// ============================
// Domain Types
// ============================

export interface Patient {
  id: string;
  first_name: string;
  last_name: string;
  date_of_birth: string;
  medical_record_number: string;
  sex: string;
  genetic_profile: Record<string, string>;
  created_at: string;
  updated_at: string;
}

export interface GeneticSummaryItem {
  gene: string;
  genotype: string;
  phenotype: string;
  description: string;
}

export interface PatientDetail extends Patient {
  genetic_summary: GeneticSummaryItem[];
  analysis_count: number;
}

export interface Drug {
  id: string;
  name: string;
  generic_name: string;
  drug_class: string;
  description: string;
  pgx_info: Record<string, Record<string, { risk_level: string; recommendation: string }>>;
  created_at: string;
}

export interface AffectedGene {
  gene: string;
  genotype: string;
  phenotype: string;
  risk_level: string;
  recommendation: string;
}

export interface Analysis {
  id: string;
  patient_id: string;
  drug_id: string;
  status: 'PENDING' | 'COMPLETED' | 'FAILED';
  risk_level: 'LOW' | 'MODERATE' | 'HIGH' | 'CONTRAINDICATED';
  recommendations: string | null;
  affected_genes: AffectedGene[] | null;
  llm_summary: string | null;
  created_at: string;
  patient_name: string | null;
  drug_name: string | null;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
}

export interface AlternativeDrug {
  drug_id: string;
  drug_name: string;
  generic_name: string;
  drug_class: string;
  risk_level: string;
  recommendation: string;
}

export interface QuickCheckRequest {
  genetic_profile: Record<string, string>;
  drug_id: string;
}

export interface QuickCheckResponse {
  drug_id: string;
  drug_name: string;
  risk_level: string;
  affected_genes: AffectedGene[];
  recommendations: string;
  summary: string;
  alternatives: AlternativeDrug[];
}

export interface SingleDrugResult {
  drug_id: string;
  drug_name: string;
  risk_level: string;
  affected_genes: AffectedGene[];
  recommendations: string;
  alternatives: AlternativeDrug[];
}

export interface InteractionWarning {
  warning: string;
  genes_involved: string[];
  drugs_involved: string[];
  severity: string;
}

export interface MultiDrugAnalysisResponse {
  overall_risk: string;
  per_drug_results: SingleDrugResult[];
  interaction_warnings: InteractionWarning[];
  summary: string;
}

// ============================
// API Types
// ============================

export interface LoginRequest {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface PatientListResponse {
  patients: Patient[];
  total: number;
}

export interface DrugListResponse {
  drugs: Drug[];
  total: number;
}

export interface AnalysisListResponse {
  analyses: Analysis[];
  total: number;
}

export interface DashboardStats {
  total_patients: number;
  total_drugs: number;
  total_analyses: number;
  high_risk_count: number;
}

export interface AnalysisRequest {
  patient_id: string;
  drug_id: string;
}

export interface MultiDrugAnalysisRequest {
  patient_id: string;
  drug_ids: string[];
}

export interface MultiDrugQuickCheckRequest {
  genetic_profile: Record<string, string>;
  drug_ids: string[];
}
