import React from 'react';
import { Play, Square, Star, Lightbulb } from 'lucide-react';

interface ControlsBarProps {
  isRecording: boolean;
  isConnected: boolean;
  onToggleRecording: () => void;
  onHighlight: () => void;
  onRequestSuggestion: () => void;
}

const ControlsBar: React.FC<ControlsBarProps> = ({
  isRecording,
  isConnected,
  onToggleRecording,
  onHighlight,
  onRequestSuggestion,
}) => {
  return (
    <div className="flex items-center gap-4 w-full">
      <div className="flex items-center gap-2">
        <div className={`w-3 h-3 rounded-full ${
          isConnected ? 'bg-green-500' : 'bg-red-500'
        }`}></div>
        <span className="text-sm font-medium">
          {isConnected ? 'Connected' : 'Disconnected'}
        </span>
      </div>
      
      <div className="flex-1"></div>
      
      <button
        onClick={onToggleRecording}
        className={`btn flex items-center gap-2 ${
          isRecording ? 'btn-danger' : 'btn-primary'
        }`}
        disabled={!isConnected}
      >
        {isRecording ? (
          <>
            <Square className="w-5 h-5" />
            Stop Recording
          </>
        ) : (
          <>
            <Play className="w-5 h-5" />
            Start Recording
          </>
        )}
      </button>
      
      <button
        onClick={onHighlight}
        className="btn btn-outline flex items-center gap-2"
        disabled={!isConnected}
        title="Highlight current quote (Ctrl+H)"
      >
        <Star className="w-5 h-5" />
        ⭐ Highlight
      </button>
      
      <button
        onClick={onRequestSuggestion}
        className="btn btn-outline flex items-center gap-2"
        disabled={!isConnected}
        title="Request question suggestion (Ctrl+Q)"
      >
        <Lightbulb className="w-5 h-5" />
        Need Prompt
      </button>
    </div>
  );
};

export default ControlsBar;
