export interface SkillMastery {
  skillId: string;
  title: string;
  mastery: number;
  bkt: number;
  irt: number;
}
export interface CourseKnowledge {
  courseId: string;
  title: string;
  algorithm: string;
  overall: number;
  overallBkt: number;
  overallIrt: number;
  createdAt: string;
  skills: SkillMastery[];
}
export interface KnowledgeAnalysis {
  overall: number;
  strengths: SkillMastery[];
  weaknesses: SkillMastery[];
  courses: CourseKnowledge[];
}
