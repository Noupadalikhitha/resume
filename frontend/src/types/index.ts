export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: 'hr' | 'recruiter' | 'admin';
  company?: string;
  department?: string;
  phone?: string;
  avatar?: string;
}

export interface Job {
  id: string;
  title: string;
  company: string;
  department: string;
  description: string;
  required_skills: string[];
  preferred_skills: string[];
  experience_min: number;
  experience_max: number;
  education: string;
  salary_min: number;
  salary_max: number;
  location: string;
  employment_type: string;
  is_archived: boolean;
  is_active: boolean;
  created_at: string;
}

export interface Candidate {
  id: string;
  name: string;
  email: string;
  phone: string;
  linkedin: string;
  github: string;
  portfolio: string;
  location: string;
  skills: string[];
  skill_categories: Record<string, string[]>;
  education: { description: string; degree: string; institution?: string }[];
  experience: { description: string; years: number; company?: string; title?: string }[];
  experience_years: number;
  projects: { description: string; technologies?: string[] }[];
  certifications: string[];
  languages: string[];
  achievements: string[];
  status: string;
  match_score: number;
  ats_score: number;
  job_id: string;
  resume_id: string;
  is_duplicate: boolean;
  created_at: string;
}

export interface MatchResult {
  id: string;
  candidate_id: string;
  job_id: string;
  overall_match: number;
  semantic_similarity: number;
  skill_match: number;
  experience_match: number;
  education_match: number;
  project_relevance: number;
  certification_match: number;
  recommendation: string;
  missing_skills: string[];
  strengths: string[];
  weaknesses: string[];
  interview_readiness: string;
  hiring_recommendation: string;
  summary: string;
}

export interface DashboardData {
  total_candidates: number;
  active_job_openings: number;
  total_resumes: number;
  average_match_score: number;
  interviews_scheduled: number;
  selected_candidates: number;
}

export interface ChartData {
  skill_distribution: { skill: string; count: number }[];
  match_score_histogram: { range: string; count: number }[];
  experience_distribution: { range: string; count: number }[];
  hiring_pipeline: Record<string, number>;
  top_skills: { skill: string; count: number }[];
  resume_upload_trends: { date: string; count: number }[];
}

export interface ATSScore {
  overall_ats_score: number;
  formatting: number;
  keyword_optimization: number;
  readability: number;
  section_completeness: number;
  resume_length: number;
  suggestions: string[];
}

export interface InterviewQuestion {
  question: string;
  difficulty: string;
  related_skills: string[];
  category: string;
}

export interface ApiResponse<T> {
  success: boolean;
  error?: string;
  [key: string]: unknown;
  data?: T;
}
