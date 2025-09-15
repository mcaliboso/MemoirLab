import React from 'react';
import { QuestionSuggestion } from '../lib/types';
import { Lightbulb, RefreshCw } from 'lucide-react';

interface SuggestionsPanelProps {
  suggestion: QuestionSuggestion | null;
  onRequestSuggestion: () => void;
}

const SuggestionsPanel: React.FC<SuggestionsPanelProps> = ({ 
  suggestion, 
  onRequestSuggestion 
}) => {
  return (
    <div className="h-full">
      <h2 className="text-xl font-bold mb-4 text-senior-friendly-blue">
        Question Suggestions
      </h2>
      
      <div className="mb-4">
        <button
          onClick={onRequestSuggestion}
          className="btn btn-outline w-full flex items-center justify-center gap-2"
        >
          <RefreshCw className="w-5 h-5" />
          Need Prompt
        </button>
      </div>
      
      {suggestion ? (
        <div className="space-y-4">
          <div className="suggestion-card">
            <div className="flex items-center gap-2 mb-3">
              <Lightbulb className="w-5 h-5 text-yellow-600" />
              <span className="font-semibold text-lg">Primary Question</span>
            </div>
            <p className="text-lg leading-relaxed mb-3">
              "{suggestion.primary}"
            </p>
            <div className="text-sm text-gray-600">
              <strong>Rationale:</strong> {suggestion.rationale}
            </div>
          </div>
          
          <div className="suggestion-card">
            <div className="flex items-center gap-2 mb-3">
              <span className="text-lg">💬</span>
              <span className="font-semibold text-lg">Gentle Alternative</span>
            </div>
            <p className="text-lg leading-relaxed">
              "{suggestion.gentle_alt}"
            </p>
          </div>
          
          {suggestion.safety === 'fallback' && (
            <div className="p-3 bg-yellow-100 border-2 border-yellow-300 rounded-lg">
              <div className="text-sm text-yellow-800">
                <strong>Note:</strong> This is a safety fallback question. 
                The previous topic may have been sensitive.
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="text-center text-gray-500 mt-8">
          <Lightbulb className="w-12 h-12 mx-auto mb-4 text-gray-400" />
          <p className="text-lg">No suggestions yet</p>
          <p className="text-sm mt-2">
            Questions will appear automatically as the conversation progresses, 
            or click "Need Prompt" to request one.
          </p>
        </div>
      )}
      
      <div className="mt-8 p-4 bg-blue-50 border-2 border-blue-200 rounded-lg">
        <h3 className="font-semibold text-blue-800 mb-2">Tips for Good Questions:</h3>
        <ul className="text-sm text-blue-700 space-y-1">
          <li>• Ask open-ended questions</li>
          <li>• Use simple, clear language</li>
          <li>• Follow up on interesting details</li>
          <li>• Be patient and listen</li>
          <li>• Respect sensitive topics</li>
        </ul>
      </div>
    </div>
  );
};

export default SuggestionsPanel;
