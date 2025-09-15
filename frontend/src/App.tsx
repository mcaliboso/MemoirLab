import { useEffect, useState } from 'react';
import { useSessionStore } from './store/useSession';
import { wsManager } from './lib/ws';
import { UIUpdate } from './lib/types';
import TranscriptPane from './components/TranscriptPane';
import CoverageBoard from './components/CoverageBoard';
import SuggestionsPanel from './components/SuggestionsPanel';
import ControlsBar from './components/ControlsBar';
import ConsentDialog from './components/ConsentDialog';
import { SessionsList } from './components/SessionsList';
import { TranscriptViewer } from './components/TranscriptViewer';

type ViewMode = 'interview' | 'sessions' | 'transcript';

function App() {
  const {
    sessionId,
    isRecording,
    isConnected,
    transcript,
    coverage,
    currentSuggestion,
    highlights,
    recordingStartTime,
    residentName,
    community,
    consent,
    startSession,
    endSession,
    setRecording,
    setConnected,
    addTranscriptChunk,
    updateCoverage,
    setSuggestion,
    setConsent,
    requestSuggestion,
    highlightCurrent
  } = useSessionStore();

  const [showConsentDialog, setShowConsentDialog] = useState(true);
  const [audioStream, setAudioStream] = useState<MediaStream | null>(null);
  const [audioContext, setAudioContext] = useState<AudioContext | null>(null);
  const [viewMode, setViewMode] = useState<ViewMode>('sessions');
  const [selectedSessionId, setSelectedSessionId] = useState<string | null>(null);

  // WebSocket connection
  useEffect(() => {
    if (sessionId) {
      wsManager.connect(
        sessionId,
        (data: UIUpdate) => {
          if (data.type === 'ui_update') {
            if (data.chunk) {
              addTranscriptChunk(data.chunk);
            }
            if (data.coverage) {
              updateCoverage(data.coverage);
            }
            if (data.suggestion) {
              setSuggestion(data.suggestion);
            }
          }
        },
        () => setConnected(true),
        () => setConnected(false)
      );

      return () => {
        wsManager.disconnect();
        setConnected(false);
      };
    }
  }, [sessionId]);

  // Audio recording setup
  useEffect(() => {
    if (isRecording && consent.audio) {
      startAudioRecording();
    } else {
      stopAudioRecording();
    }
  }, [isRecording, consent.audio]);

  const startAudioRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      setAudioStream(stream);
      
      const audioCtx = new AudioContext({ sampleRate: 16000 });
      setAudioContext(audioCtx);
      
      const source = audioCtx.createMediaStreamSource(stream);
      const processor = audioCtx.createScriptProcessor(4096, 1, 1);
      
      processor.onaudioprocess = (event) => {
        if (isRecording && consent.transcribe) {
          const inputBuffer = event.inputBuffer;
          const inputData = inputBuffer.getChannelData(0);
          
          // Convert float32 to int16
          const int16Data = new Int16Array(inputData.length);
          for (let i = 0; i < inputData.length; i++) {
            int16Data[i] = Math.max(-32768, Math.min(32767, inputData[i] * 32768));
          }
          
          wsManager.sendAudio(int16Data.buffer);
        }
      };
      
      source.connect(processor);
      processor.connect(audioCtx.destination);
      
    } catch (error) {
      console.error('Error starting audio recording:', error);
    }
  };

  const stopAudioRecording = () => {
    if (audioStream) {
      audioStream.getTracks().forEach(track => track.stop());
      setAudioStream(null);
    }
    if (audioContext) {
      audioContext.close();
      setAudioContext(null);
    }
  };

  const formatTime = (startTime: number) => {
    const elapsed = Date.now() - startTime;
    const minutes = Math.floor(elapsed / 60000);
    const seconds = Math.floor((elapsed % 60000) / 1000);
    return `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
  };

  const handleStartInterview = (residentName: string, community: string, consent: any) => {
    setConsent(consent);
    const newSessionId = `session_${Date.now()}`;
    startSession(newSessionId, residentName, community);
    setShowConsentDialog(false);
    setViewMode('interview');
  };

  const handleEndInterview = () => {
    endSession();
    setShowConsentDialog(true);
    setViewMode('sessions');
  };

  const handleSelectSession = (sessionId: string) => {
    setSelectedSessionId(sessionId);
    setViewMode('transcript');
  };

  const handleBackToSessions = () => {
    setSelectedSessionId(null);
    setViewMode('sessions');
  };

  const handleStartNewInterview = () => {
    setShowConsentDialog(true);
    setViewMode('interview');
  };

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.ctrlKey || event.metaKey) {
        switch (event.key) {
          case 'h':
            event.preventDefault();
            highlightCurrent();
            break;
          case 'q':
            event.preventDefault();
            requestSuggestion();
            break;
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  // Render different views
  if (showConsentDialog && viewMode === 'interview') {
    return (
      <ConsentDialog 
        onSubmit={handleStartInterview}
        residentName={residentName}
        community={community}
        consent={consent}
      />
    );
  }

  if (viewMode === 'sessions') {
    return (
      <div className="min-h-screen bg-gray-100">
        <header className="bg-white shadow-sm border-b-2 border-gray-300 p-4">
          <div className="flex justify-between items-center">
            <h1 className="text-3xl font-bold text-blue-600">Live Interview Copilot</h1>
            <div className="space-x-4">
              <button
                onClick={handleStartNewInterview}
                className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium text-lg"
              >
                Start New Interview
              </button>
            </div>
          </div>
        </header>
        <SessionsList onSelectSession={handleSelectSession} />
      </div>
    );
  }

  if (viewMode === 'transcript' && selectedSessionId) {
    return (
      <div className="min-h-screen bg-gray-100">
        <header className="bg-white shadow-sm border-b-2 border-gray-300 p-4">
          <div className="flex justify-between items-center">
            <h1 className="text-3xl font-bold text-blue-600">Live Interview Copilot</h1>
            <div className="space-x-4">
              <button
                onClick={handleStartNewInterview}
                className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium text-lg"
              >
                Start New Interview
              </button>
            </div>
          </div>
        </header>
        <TranscriptViewer 
          sessionId={selectedSessionId} 
          onBack={handleBackToSessions}
        />
      </div>
    );
  }

  // Main interview view
  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b-2 border-gray-300 p-4">
        <div className="flex justify-between items-center">
          <div className="flex items-center space-x-4">
            <h1 className="text-3xl font-bold text-blue-600">Live Interview Copilot</h1>
            <div className="text-lg text-gray-600">
              {residentName} • {community}
            </div>
          </div>
          <div className="flex items-center space-x-4">
            <div className={`recording-indicator ${isRecording ? 'recording-active' : 'recording-inactive'}`}>
              {isRecording ? '● REC' : '○ STOP'}
            </div>
            {recordingStartTime && (
              <span className="text-lg font-mono">
                {formatTime(recordingStartTime)}
              </span>
            )}
            <button
              onClick={() => {
                handleEndInterview();
                setViewMode('sessions');
              }}
              className="btn btn-danger"
            >
              End & Save
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="grid grid-cols-12 h-screen">
        {/* Coverage Board */}
        <aside className="col-span-2 p-4 border-r-2 border-gray-300 bg-white overflow-auto">
          <CoverageBoard coverage={coverage} />
        </aside>

        {/* Main Transcript Area */}
        <main className="col-span-7 p-4 overflow-auto bg-white">
          <TranscriptPane 
            transcript={transcript} 
            highlights={highlights}
            residentName={residentName}
          />
        </main>

        {/* Suggestions Panel */}
        <aside className="col-span-3 p-4 border-l-2 border-gray-300 bg-white overflow-auto">
          <SuggestionsPanel 
            suggestion={currentSuggestion}
            onRequestSuggestion={requestSuggestion}
          />
        </aside>
      </div>

      {/* Controls Bar */}
      <ControlsBar
        isRecording={isRecording}
        isConnected={isConnected}
        onToggleRecording={() => setRecording(!isRecording)}
        onHighlight={highlightCurrent}
        onRequestSuggestion={requestSuggestion}
      />
    </div>
  );
}

export default App;
