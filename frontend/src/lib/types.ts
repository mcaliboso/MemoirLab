export interface TranscriptChunk {
  type: "transcript_chunk";
  id: string;
  speaker: "SENIOR" | "INTERVIEWER";
  t_start: number;
  t_end: number;
  text: string;
  confidence: number;
  highlights: string[];
}

export interface ExtractionUpdate {
  type: "extraction_update";
  chunk_id: string;
  entities: {
    people: string[];
    places: string[];
    years: number[];
  };
  topics: string[];
}

export interface CoverageState {
  type: "coverage_state";
  covered: {
    Childhood: boolean;
    Family: boolean;
    WorkService: boolean;
    Places: boolean;
    TurningPoints: boolean;
    Favorites: boolean;
    Advice: boolean;
  };
  last_mentions: Record<string, number>;
  gaps: string[];
}

export interface QuestionSuggestion {
  type: "question_suggestion";
  id: string;
  primary: string;
  gentle_alt: string;
  rationale: string;
  safety: "ok" | "fallback";
}

export interface UIUpdate {
  type: "ui_update";
  chunk?: TranscriptChunk;
  coverage?: CoverageState;
  suggestion?: QuestionSuggestion;
}

export interface ConsentConfig {
  audio: boolean;
  transcribe: boolean;
  aiQuestions: boolean;
  keepFiles: boolean;
}

export interface SessionState {
  sessionId: string;
  isRecording: boolean;
  isConnected: boolean;
  transcript: TranscriptChunk[];
  coverage: CoverageState | null;
  currentSuggestion: QuestionSuggestion | null;
  highlights: string[];
  recordingStartTime: number | null;
  residentName: string;
  community: string;
  consent: ConsentConfig;
}
