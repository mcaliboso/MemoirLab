# Live Interview Copilot

A privacy-first, offline-capable FastAPI + React tool that assists with on-site oral-history interviews with seniors by suggesting gentle follow-up questions, tracking topic coverage, and generating post-session deliverables.

## Features

- **Live Speech-to-Text**: Real-time transcription with 5-10 second chunks
- **Coverage Board**: Visual tracking of interview topics (Childhood, Family, Work, etc.)
- **Smart Question Suggestions**: AI-powered follow-up questions every 15-30 seconds
- **Highlight System**: Bookmark important quotes with ⭐ button
- **Privacy-First**: All data processed locally, no cloud dependency
- **Senior-Friendly UI**: Large fonts, high contrast, accessible design
- **Printable Outputs**: Story maps, chapter cards, and QR audio cards

## Quick Start

### Backend Setup

1. **Create Python virtual environment:**
   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download spaCy model:**
   ```bash
   python -m spacy download en_core_web_sm
   ```

4. **Set up environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your preferences
   ```

5. **Run the backend:**
   ```bash
   python app.py
   ```

### Frontend Setup

1. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Run the frontend:**
   ```bash
   npm run dev
   ```

3. **Open in browser:**
   Navigate to `http://localhost:3000`

## Usage

1. **Start a Session**: Enter resident name and consent preferences
2. **Begin Recording**: Click "Start Recording" to begin audio capture
3. **Follow Suggestions**: Use the AI-generated questions in the right panel
4. **Track Coverage**: Monitor the coverage board to ensure all topics are covered
5. **Highlight Quotes**: Click ⭐ to bookmark important moments
6. **End Session**: Click "End & Save" to finish and generate outputs

## Configuration

### Environment Variables

Create a `.env` file in the `backend` directory:

```env
# Whisper model size (tiny, base, small, medium, large)
WHISPER_MODEL_SIZE=base

# Question generation
USE_CLOUD_QA=false
MAX_QUESTION_INTERVAL_SEC=30

# Safety keywords (comma-separated)
SAFETY_KEYWORDS="diagnosis, medication, bank, password, SSN, abuse"

# Data management
DATA_DIR=../data
RETENTION_DAYS=90
```

### Keyboard Shortcuts

- `Ctrl/Cmd + H`: Highlight current quote
- `Ctrl/Cmd + Q`: Request question suggestion
- `Ctrl/Cmd + M`: Toggle microphone mute

## Architecture

### Backend (FastAPI)
- **WebSocket Server**: Real-time audio processing
- **STT Pipeline**: Voice Activity Detection + Whisper transcription
- **Extractor**: Named Entity Recognition + topic classification
- **Question Engine**: LLM-powered question generation
- **Storage**: JSONL event logging with retention policies

### Frontend (React + TypeScript)
- **Audio Capture**: WebRTC microphone access
- **Real-time UI**: Live transcript, coverage board, suggestions
- **Accessibility**: Large fonts, high contrast, keyboard navigation
- **State Management**: Zustand store for session state

## Data Privacy

- **Local Processing**: All audio and text processed on-device
- **No Cloud Dependency**: Works completely offline
- **Consent Management**: Granular privacy controls
- **Data Retention**: Configurable cleanup policies
- **Provenance Tracking**: Clear attribution on all outputs

## Output Formats

### Archive Package (Path A)
- Full transcript with timestamps
- Show notes with entities and quotes
- 1-page printable summary

### Story Map (Path B)
- Decade-by-decade timeline
- Topic coverage overview
- Chapter cards for writing prompts

### Mini-Narrative (Path C)
- 600-900 word narrative
- Resident-approved content only
- Printable booklet format

## Development

### Backend Development
```bash
cd backend
source .venv/bin/activate
python app.py
```

### Frontend Development
```bash
cd frontend
npm run dev
```

### Testing
```bash
# Backend tests
cd backend
python -m pytest

# Frontend tests
cd frontend
npm test
```

## Troubleshooting

### Common Issues

1. **Audio not working**: Check microphone permissions in browser
2. **Transcription errors**: Ensure Whisper model is downloaded
3. **WebSocket connection failed**: Verify backend is running on port 8000
4. **spaCy model missing**: Run `python -m spacy download en_core_web_sm`

### Performance Tips

- Use a headset microphone for better audio quality
- Close other applications to free up system resources
- Consider using a smaller Whisper model for faster processing

## License

This project is designed for oral history and memory preservation work. Please respect privacy and consent requirements when using with seniors.

## Support

For technical issues or feature requests, please refer to the project documentation or contact the development team.
