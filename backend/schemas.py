from pydantic import BaseModel
from typing import List, Dict, Optional, Literal
from datetime import datetime

class TranscriptChunk(BaseModel):
    type: Literal["transcript_chunk"] = "transcript_chunk"
    id: str
    speaker: Literal["SENIOR", "INTERVIEWER"]
    t_start: float
    t_end: float
    text: str
    confidence: float
    highlights: List[str] = []

class ExtractionUpdate(BaseModel):
    type: Literal["extraction_update"] = "extraction_update"
    chunk_id: str
    entities: Dict[str, List[str]]  # {"people": [], "places": [], "years": []}
    topics: List[str]

class CoverageState(BaseModel):
    type: Literal["coverage_state"] = "coverage_state"
    covered: Dict[str, bool]
    last_mentions: Dict[str, float]
    gaps: List[str]

class QuestionSuggestion(BaseModel):
    type: Literal["question_suggestion"] = "question_suggestion"
    id: str
    primary: str
    gentle_alt: str
    rationale: str
    safety: Literal["ok", "fallback"] = "ok"

class UIUpdate(BaseModel):
    type: Literal["ui_update"] = "ui_update"
    chunk: Optional[TranscriptChunk] = None
    coverage: Optional[CoverageState] = None
    suggestion: Optional[QuestionSuggestion] = None

class SessionConfig(BaseModel):
    session_id: str
    resident_name: str
    community: str
    consent_audio: bool = True
    consent_transcribe: bool = True
    consent_ai_questions: bool = True
    consent_keep_files: bool = True
    created_at: datetime = datetime.now()

class EventLog(BaseModel):
    timestamp: datetime
    session_id: str
    event: Dict
