import React, { useState, useEffect } from 'react';

interface Session {
  session_id: string;
  created_at: string;
  event_count: number;
}

interface SessionsListProps {
  onSelectSession: (sessionId: string) => void;
}

export const SessionsList: React.FC<SessionsListProps> = ({ onSelectSession }) => {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchSessions();
  }, []);

  const fetchSessions = async () => {
    try {
      const response = await fetch('/api/sessions');
      if (response.ok) {
        const data = await response.json();
        setSessions(data.sessions);
      } else {
        setError('Failed to load sessions');
      }
    } catch (err) {
      setError('Error loading sessions');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    try {
      const date = new Date(dateString);
      return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch {
      return dateString;
    }
  };

  if (loading) {
    return (
      <div className="p-4 text-center">
        <div className="text-lg">Loading sessions...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-4 text-center">
        <div className="text-red-600 text-lg">Error: {error}</div>
        <button 
          onClick={fetchSessions}
          className="mt-2 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
        >
          Retry
        </button>
      </div>
    );
  }

  if (sessions.length === 0) {
    return (
      <div className="p-4 text-center">
        <div className="text-lg text-gray-600">No sessions found</div>
        <div className="text-sm text-gray-500 mt-2">
          Start an interview to create your first session
        </div>
      </div>
    );
  }

  return (
    <div className="p-4">
      <h2 className="text-2xl font-bold mb-4 text-gray-800">Past Interviews</h2>
      <div className="space-y-3">
        {sessions.map((session) => (
          <div
            key={session.session_id}
            className="p-4 border border-gray-300 rounded-lg bg-white hover:bg-gray-50 cursor-pointer"
            onClick={() => onSelectSession(session.session_id)}
          >
            <div className="flex justify-between items-start">
              <div>
                <div className="font-semibold text-lg text-gray-800">
                  Session {session.session_id}
                </div>
                <div className="text-sm text-gray-600 mt-1">
                  {formatDate(session.created_at)}
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  {session.event_count} events
                </div>
              </div>
              <div className="text-blue-600 text-sm font-medium">
                View Transcript →
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
