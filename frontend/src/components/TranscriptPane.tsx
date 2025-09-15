import React from 'react';
import { TranscriptChunk } from '../lib/types';

interface TranscriptPaneProps {
  transcript: TranscriptChunk[];
  highlights: string[];
  residentName: string;
}

const TranscriptPane: React.FC<TranscriptPaneProps> = ({ 
  transcript, 
  highlights, 
  residentName 
}) => {
  const formatTime = (timestamp: number) => {
    const minutes = Math.floor(timestamp / 60);
    const seconds = Math.floor(timestamp % 60);
    return `${minutes}:${seconds.toString().padStart(2, '0')}`;
  };

  return (
    <div className="h-full">
      <h2 className="text-xl font-bold mb-4 text-senior-friendly-blue">
        Live Transcript
      </h2>
      
      {transcript.length === 0 ? (
        <div className="text-center text-gray-500 mt-8">
          <p className="text-lg">Waiting for audio...</p>
          <p className="text-sm mt-2">
            Make sure your microphone is enabled and start recording.
          </p>
        </div>
      ) : (
        <div className="space-y-4 max-h-full overflow-y-auto">
          {transcript.map((chunk) => (
            <div
              key={chunk.id}
              className={`p-4 rounded-lg border-2 ${
                highlights.includes(chunk.id)
                  ? 'border-yellow-400 bg-yellow-50'
                  : 'border-gray-200 bg-gray-50'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className={`text-sm font-semibold ${
                  chunk.speaker === 'SENIOR' 
                    ? 'text-senior-friendly-blue' 
                    : 'text-senior-friendly-green'
                }`}>
                  {chunk.speaker === 'SENIOR' ? residentName || 'Senior' : 'Interviewer'}
                </span>
                <span className="text-sm text-gray-500 font-mono">
                  {formatTime(chunk.t_start)}
                </span>
              </div>
              
              <p className={`transcript-text ${
                chunk.speaker === 'SENIOR' ? 'speaker-senior' : 'speaker-interviewer'
              }`}>
                {chunk.text}
              </p>
              
              {chunk.confidence > 0 && (
                <div className="mt-2 text-xs text-gray-500">
                  Confidence: {Math.round(chunk.confidence * 100)}%
                </div>
              )}
              
              {highlights.includes(chunk.id) && (
                <div className="mt-2 text-sm text-yellow-600 font-semibold">
                  ⭐ Highlighted
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default TranscriptPane;
