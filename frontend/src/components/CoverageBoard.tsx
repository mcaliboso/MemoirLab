import React from 'react';
import { CoverageState } from '../lib/types';

interface CoverageBoardProps {
  coverage: CoverageState | null;
}

const CoverageBoard: React.FC<CoverageBoardProps> = ({ coverage }) => {
  const topics = [
    { key: 'Childhood', label: 'Childhood', icon: '👶' },
    { key: 'Family', label: 'Family', icon: '��‍👩‍👧‍👦' },
    { key: 'WorkService', label: 'Work & Service', icon: '💼' },
    { key: 'Places', label: 'Places', icon: '🏠' },
    { key: 'TurningPoints', label: 'Turning Points', icon: '🔄' },
    { key: 'Favorites', label: 'Favorites', icon: '⭐' },
    { key: 'Advice', label: 'Advice', icon: '💡' },
  ];

  const getCoverageStatus = (topicKey: string) => {
    if (!coverage) return false;
    return coverage.covered[topicKey as keyof typeof coverage.covered] || false;
  };

  const getLastMention = (topicKey: string) => {
    if (!coverage) return null;
    return coverage.last_mentions[topicKey] || null;
  };

  const formatTime = (timestamp: number) => {
    const minutes = Math.floor(timestamp / 60);
    const seconds = Math.floor(timestamp % 60);
    return `${minutes}:${seconds.toString().padStart(2, '0')}`;
  };

  return (
    <div className="h-full">
      <h2 className="text-xl font-bold mb-4 text-senior-friendly-blue">
        Coverage Board
      </h2>
      
      <div className="space-y-3">
        {topics.map((topic) => {
          const isCovered = getCoverageStatus(topic.key);
          const lastMention = getLastMention(topic.key);
          
          return (
            <div
              key={topic.key}
              className={`coverage-tile ${
                isCovered ? 'coverage-covered' : 'coverage-missing'
              }`}
            >
              <div className="text-2xl mb-2">{topic.icon}</div>
              <div className="font-semibold text-lg">{topic.label}</div>
              {isCovered && lastMention && (
                <div className="text-sm mt-1 text-gray-600">
                  Last: {formatTime(lastMention)}
                </div>
              )}
              {!isCovered && (
                <div className="text-sm mt-1 text-gray-500">
                  Not covered yet
                </div>
              )}
            </div>
          );
        })}
      </div>
      
      {coverage && coverage.gaps.length > 0 && (
        <div className="mt-6 p-3 bg-yellow-50 border-2 border-yellow-200 rounded-lg">
          <h3 className="font-semibold text-yellow-800 mb-2">Missing Topics:</h3>
          <ul className="text-sm text-yellow-700">
            {coverage.gaps.map((gap) => (
              <li key={gap} className="flex items-center gap-2">
                <span>•</span>
                <span>{topics.find(t => t.key === gap)?.label || gap}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default CoverageBoard;
