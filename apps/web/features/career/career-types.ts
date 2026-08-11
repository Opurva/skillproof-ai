export interface CareerRole {
  id: string;
  name: string;
  description: string;
  essential_skills: string[];
  bonus_skills: string[];
}

export interface SkillEvidence {
  skill: string;
  status: 'matched' | 'missing' | 'bonus';
  importance: 'essential' | 'bonus';
}

export interface CareerScoreBreakdown {
  essential_skill_coverage: number;
  bonus_skill_coverage: number;
  resume_quality: number;
  final_score: number;
}

export interface CareerAnalysis {
  resume_id: string;

  target_role_id: string;
  target_role: string;

  readiness_score: number;
  readiness_level:
    | 'Needs Foundation'
    | 'Developing'
    | 'Job Ready'
    | 'Strong Match';

  matched_skills: string[];
  missing_essential_skills: string[];
  matched_bonus_skills: string[];

  skill_evidence: SkillEvidence[];

  score_breakdown: CareerScoreBreakdown;

  strengths: string[];
  gaps: string[];
  recommendations: string[];
  next_steps: string[];
}