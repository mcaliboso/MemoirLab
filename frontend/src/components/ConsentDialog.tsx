import React, { useState } from 'react';
import { ConsentConfig } from '../lib/types';

interface ConsentDialogProps {
  onSubmit: (residentName: string, community: string, consent: ConsentConfig) => void;
  residentName?: string;
  community?: string;
  consent?: ConsentConfig;
}

const ConsentDialog: React.FC<ConsentDialogProps> = ({ 
  onSubmit, 
  residentName: initialResidentName = '', 
  community: initialCommunity = '', 
  consent: initialConsent 
}) => {
  const [residentName, setResidentName] = useState(initialResidentName);
  const [community, setCommunity] = useState(initialCommunity);
  const [consent, setConsent] = useState<ConsentConfig>(initialConsent || {
    audio: true,
    transcribe: true,
    aiQuestions: true,
    keepFiles: true,
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (residentName.trim()) {
      onSubmit(residentName.trim(), community.trim(), consent);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-8 max-w-2xl w-full mx-4">
        <h1 className="text-3xl font-bold text-blue-600 mb-6 text-center">
          Interview Copilot Setup
        </h1>
        
        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-lg font-semibold mb-2">
              Resident Name *
            </label>
            <input
              type="text"
              value={residentName}
              onChange={(e) => setResidentName(e.target.value)}
              className="w-full p-3 border border-gray-300 rounded-lg text-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Enter the resident's name"
              required
            />
          </div>
          
          <div>
            <label className="block text-lg font-semibold mb-2">
              Community/Organization
            </label>
            <input
              type="text"
              value={community}
              onChange={(e) => setCommunity(e.target.value)}
              className="w-full p-3 border border-gray-300 rounded-lg text-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Enter community or organization name"
            />
          </div>
          
          <div>
            <h2 className="text-xl font-bold text-blue-600 mb-4">
              Consent & Privacy Settings
            </h2>
            <div className="space-y-3">
              <label className="flex items-center space-x-3">
                <input
                  type="checkbox"
                  checked={consent.audio}
                  onChange={(e) => setConsent({...consent, audio: e.target.checked})}
                  className="w-5 h-5 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                />
                <span className="text-lg">Record audio during the interview</span>
              </label>
              
              <label className="flex items-center space-x-3">
                <input
                  type="checkbox"
                  checked={consent.transcribe}
                  onChange={(e) => setConsent({...consent, transcribe: e.target.checked})}
                  className="w-5 h-5 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                />
                <span className="text-lg">Transcribe speech to text</span>
              </label>
              
              <label className="flex items-center space-x-3">
                <input
                  type="checkbox"
                  checked={consent.aiQuestions}
                  onChange={(e) => setConsent({...consent, aiQuestions: e.target.checked})}
                  className="w-5 h-5 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                />
                <span className="text-lg">Use AI to suggest follow-up questions</span>
              </label>
              
              <label className="flex items-center space-x-3">
                <input
                  type="checkbox"
                  checked={consent.keepFiles}
                  onChange={(e) => setConsent({...consent, keepFiles: e.target.checked})}
                  className="w-5 h-5 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                />
                <span className="text-lg">Keep interview files for later use</span>
              </label>
            </div>
          </div>
          
          <div>
            <h2 className="text-xl font-bold text-blue-600 mb-2">
              Privacy Notice:
            </h2>
            <p className="text-sm text-gray-600 leading-relaxed">
              All data is processed locally on this device. Audio and transcripts are not sent to external servers unless you explicitly enable cloud question suggestions. You can change these settings at any time.
            </p>
          </div>
          
          <button
            type="submit"
            className="w-full bg-blue-600 text-white py-4 px-6 rounded-lg text-xl font-semibold hover:bg-blue-700 focus:ring-4 focus:ring-blue-300 transition-colors"
          >
            Start Interview
          </button>
        </form>
      </div>
    </div>
  );
};

export default ConsentDialog;
