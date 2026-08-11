export type SectionScores = Record<string, unknown>;

export interface ResumeSummary {
  id: string;
  filename: string;
  file_type: string;
  file_size_bytes: number;
  word_count: number;
  ats_score: number;

  skills: string[];
  section_scores: SectionScores;

  strengths: string[];
  weaknesses: string[];
  suggestions: string[];

  created_at: string;
  updated_at: string;
}

export interface ResumeRead extends ResumeSummary {
  extracted_text: string;
}