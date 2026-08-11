export interface SkillEvidenceDetail {
  skill: string;
  claimed: boolean;
  proven: boolean;
  evidence_score: number;

  evidence_level:
    | 'No Evidence'
    | 'Weak Evidence'
    | 'Moderate Evidence'
    | 'Strong Evidence';

  repositories: string[];
  evidence_reasons: string[];
}

export interface GitHubEvidence {
  resume_id: string;
  github_username: string;

  overall_evidence_score: number;

  claimed_skills_count: number;
  proven_skills_count: number;

  strong_skills: string[];
  evidence_gaps: string[];

  skills: SkillEvidenceDetail[];

  summary: string;
}