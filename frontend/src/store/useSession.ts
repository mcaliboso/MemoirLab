import { create } from 'zustand';
import { SessionState, TranscriptChunk, CoverageState, QuestionSuggestion, ConsentConfig } from '../lib/types';

interface SessionStore extends SessionState {
  // Actions
  startSession: (sessionId: string, residentName: string, community: string) => void;
  endSession: () => void;
  setRecording: (recording: boolean) => void;
  setConnected: (connected: boolean) => void;
  addTranscriptChunk: (chunk: TranscriptChunk) => void;
  updateCoverage: (coverage: CoverageState) => void;
  setSuggestion: (suggestion: QuestionSuggestion | null) => void;
  addHighlight: (chunkId: string) => void;
  setConsent: (consent: ConsentConfig) => void;
  requestSuggestion: () => void;
  highlightCurrent: () => void;
}

export const useSessionStore = create<SessionStore>((set, get) => ({
  // Initial state
  sessionId: '',
  isRecording: false,
  isConnected: false,
  transcript: [],
  coverage: null,
  currentSuggestion: null,
  highlights: [],
  recordingStartTime: null,
  residentName: '',
  community: '',
  consent: {
    audio: true,
    transcribe: true,
    aiQuestions: true,
    keepFiles: true,
  },

  // Actions
  startSession: (sessionId: string, residentName: string, community: string) => {
    set({
      sessionId,
      residentName,
      community,
      isRecording: false,
      isConnected: false,
      transcript: [],
      coverage: null,
      currentSuggestion: null,
      highlights: [],
      recordingStartTime: null,
    });
  },

  endSession: () => {
    set({
      isRecording: false,
      isConnected: false,
      transcript: [],
      coverage: null,
      currentSuggestion: null,
      highlights: [],
      recordingStartTime: null,
    });
  },

  setRecording: (recording: boolean) => {
    set((state) => ({
      isRecording: recording,
      recordingStartTime: recording ? Date.now() : state.recordingStartTime,
    }));
  },

  setConnected: (connected: boolean) => {
    set({ isConnected: connected });
  },

  addTranscriptChunk: (chunk: TranscriptChunk) => {
    set((state) => ({
      transcript: [...state.transcript, chunk],
    }));
  },

  updateCoverage: (coverage: CoverageState) => {
    set({ coverage });
  },

  setSuggestion: (suggestion: QuestionSuggestion | null) => {
    set({ currentSuggestion: suggestion });
  },

  addHighlight: (chunkId: string) => {
    set((state) => ({
      highlights: [...state.highlights, chunkId],
    }));
  },

  setConsent: (consent: ConsentConfig) => {
    set({ consent });
  },

  requestSuggestion: async () => {
    const { sessionId } = get();
    if (!sessionId) return;

    try {
      const response = await fetch(`/api/suggest-question/${sessionId}`, {
        method: 'POST',
      });
      
      if (response.ok) {
        const suggestion = await response.json();
        set({ currentSuggestion: suggestion });
      }
    } catch (error) {
      console.error('Error requesting suggestion:', error);
    }
  },

  highlightCurrent: async () => {
    const { sessionId, transcript } = get();
    if (!sessionId || transcript.length === 0) return;

    const lastChunk = transcript[transcript.length - 1];
    if (lastChunk) {
      try {
        const response = await fetch(`/api/highlight/${sessionId}`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ chunk_id: lastChunk.id }),
        });
        
        if (response.ok) {
          get().addHighlight(lastChunk.id);
        }
      } catch (error) {
        console.error('Error highlighting chunk:', error);
      }
    }
  },
}));
