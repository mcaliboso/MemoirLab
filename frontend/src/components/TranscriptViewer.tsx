import React, { useState, useEffect } from 'react';

interface TranscriptViewerProps {
  sessionId: string;
  onBack: () => void;
}

export const TranscriptViewer: React.FC<TranscriptViewerProps> = ({ sessionId, onBack }) => {
  const [transcript, setTranscript] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchTranscript();
  }, [sessionId]);

  const fetchTranscript = async () => {
    try {
      setLoading(true);
      const response = await fetch(`/api/session/${sessionId}/transcript/text`);
      if (response.ok) {
        const data = await response.json();
        setTranscript(data.transcript);
      } else {
        setError('Failed to load transcript');
      }
    } catch (err) {
      setError('Error loading transcript');
    } finally {
      setLoading(false);
    }
  };

  const downloadTranscript = async () => {
    try {
      const response = await fetch(`/api/session/${sessionId}/transcript`);
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `transcript-${sessionId}.md`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      } else {
        setError('Failed to download transcript');
      }
    } catch (err) {
      setError('Error downloading transcript');
    }
  };

  if (loading) {
    return (
      <div className="p-4 text-center">
        <div className="text-lg">Loading transcript...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-4 text-center">
        <div className="text-red-600 text-lg">Error: {error}</div>
        <button 
          onClick={fetchTranscript}
          className="mt-2 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
        >
          Retry
        </button>
        <button 
          onClick={onBack}
          className="mt-2 ml-2 px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
        >
          Back to Sessions
        </button>
      </div>
    );
  }

  return (
    <div className="p-4">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-2xl font-bold text-gray-800">
          Transcript - Session {sessionId}
        </h2>
        <div className="space-x-2">
          <button
            onClick={downloadTranscript}
            className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 font-medium"
          >
            Download Markdown
          </button>
          <button
            onClick={onBack}
            className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700 font-medium"
          >
            Back to Sessions
          </button>
        </div>
      </div>
      
      <div className="bg-white border border-gray-300 rounded-lg p-6">
        <div 
          className="prose prose-lg max-w-none"
          style={{ 
            whiteSpace: 'pre-wrap',
            fontFamily: 'system-ui, -apple-system, sans-serif',
            lineHeight: '1.6'
          }}
          dangerouslySetInnerHTML={{ 
            __html: transcript
              .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
              .replace(/\n/g, '<br>')
              .replace(/# (.*?)(<br>|$)/g, '<h1 class="text-3xl font-bold mb-4 text-gray-800">$1</h1>')
              .replace(/---/g, '<hr class="my-6 border-gray-300">')
          }}
        />
      </div>
    </div>
  );
};
