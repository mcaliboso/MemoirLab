from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import time
import json
from typing import Dict, List
from schemas import *
from storage import SessionStore
from stt import STTPipeline
from extractor import Extractor
from question_engine import QuestionEngine
from config import config

# Initialize FastAPI app
app = FastAPI(title="Live Interview Copilot", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
store = SessionStore()
stt_pipeline = STTPipeline()
extractor = Extractor()
question_engine = QuestionEngine()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket

    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]

    async def send_personal_message(self, message: dict, session_id: str):
        if session_id in self.active_connections:
            websocket = self.active_connections[session_id]
            await websocket.send_text(json.dumps(message))

manager = ConnectionManager()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await manager.connect(websocket, session_id)
    
    # Start a new session
    session = store.start(session_id, "Unknown", "Unknown")
    stt_pipeline.start_session()
    
    try:
        while True:
            # Receive audio data from client
            data = await websocket.receive_bytes()
            
            # Process audio through STT pipeline
            for chunk in stt_pipeline.process_audio_chunk(data):
                # Log the transcript chunk
                session.write_event(chunk.model_dump())
                
                # Extract entities and topics
                extraction = extractor.update(chunk.text, chunk.id)
                session.write_event(extraction)
                
                # Update coverage
                coverage = session.coverage.update(extraction)
                session.write_event(coverage)
                
                # Send UI update
                ui_update = UIUpdate(
                    type="ui_update",
                    chunk=chunk,
                    coverage=coverage
                )
                await manager.send_personal_message(ui_update.model_dump(), session_id)
                
                # Check if we should suggest a question
                state = {
                    "recent_chunks": [chunk.model_dump()],
                    "entities": extraction["entities"],
                    "coverage": coverage
                }
                
                suggestion = question_engine.suggest(state)
                if suggestion:
                    session.write_event(suggestion.model_dump())
                    suggestion_update = UIUpdate(
                        type="ui_update",
                        suggestion=suggestion
                    )
                    await manager.send_personal_message(suggestion_update.model_dump(), session_id)
    
    except WebSocketDisconnect:
        manager.disconnect(session_id)
        store.end(session_id)
        print(f"Session {session_id} ended")

@app.post("/api/suggest-question/{session_id}")
async def suggest_question(session_id: str):
    """Manually trigger a question suggestion"""
    # Check if session exists in active sessions
    if session_id not in store.sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get the session object (not the config)
    session_config = store.sessions[session_id]
    # We need to create a Session object to access get_events
    session = Session(session_id, session_config, store.data_dir)
    events = session.get_events()
    
    # Build state from recent events
    recent_chunks = []
    entities = {"people": [], "places": [], "years": []}
    coverage = {"covered": {}, "gaps": []}
    
    for event in events[-10:]:  # Last 10 events
        event_data = event.get("event", {})
        if event_data.get("type") == "transcript_chunk":
            recent_chunks.append(event_data)
        elif event_data.get("type") == "extraction_update":
            # Merge entities
            for key, values in event_data.get("entities", {}).items():
                entities[key].extend(values)
        elif event_data.get("type") == "coverage_state":
            coverage = event_data
    
    # Generate suggestion
    state = {
        "recent_chunks": recent_chunks,
        "entities": entities,
        "coverage": coverage
    }
    
    suggestion = question_engine.suggest(state)
    if suggestion:
        session.write_event(suggestion.model_dump())
        return suggestion.model_dump()
    else:
        return {"message": "No suggestion available at this time"}

@app.post("/api/highlight/{session_id}")
async def highlight_chunk(session_id: str, chunk_id: str):
    """Highlight a specific transcript chunk"""
    if session_id not in store.sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get the session object
    session_config = store.sessions[session_id]
    session = Session(session_id, session_config, store.data_dir)
    
    # Add highlight to the chunk
    highlight_event = {
        "type": "highlight",
        "chunk_id": chunk_id,
        "timestamp": time.time()
    }
    
    session.write_event(highlight_event)
    
    return {"message": "Chunk highlighted", "chunk_id": chunk_id}

@app.get("/api/session/{session_id}/events")
async def get_session_events(session_id: str):
    """Get all events for a session"""
    if session_id not in store.sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get the session object
    session_config = store.sessions[session_id]
    session = Session(session_id, session_config, store.data_dir)
    events = session.get_events()
    return {"events": events, "count": len(events)}

# Import transcript generator
from transcript_generator import TranscriptGenerator
from fastapi.responses import FileResponse
import os

# Initialize transcript generator
transcript_gen = TranscriptGenerator()

@app.get("/api/sessions")
async def list_sessions():
    """List all available sessions"""
    session_files = transcript_gen.get_session_files()
    sessions = []
    
    for session_file in session_files:
        session_data = transcript_gen.load_session_data(session_file)
        sessions.append({
            "session_id": session_data["session_id"],
            "created_at": session_data["created_at"],
            "event_count": len(session_data["events"])
        })
    
    # Sort by creation time (newest first)
    sessions.sort(key=lambda x: x["created_at"] or "", reverse=True)
    return {"sessions": sessions}

@app.get("/api/session/{session_id}/transcript")
async def get_transcript(session_id: str):
    """Get transcript for a specific session"""
    try:
        # Generate transcript file
        result = transcript_gen.generate_transcript_file(session_id)
        
        if result.startswith("No session") or result.startswith("Session"):
            raise HTTPException(status_code=404, detail=result)
        
        # Return the file
        return FileResponse(
            path=result,
            filename=f"transcript-{session_id}.md",
            media_type="text/markdown"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating transcript: {str(e)}")

@app.get("/api/session/{session_id}/transcript/text")
async def get_transcript_text(session_id: str):
    """Get transcript as plain text (for preview)"""
    try:
        session_file = transcript_gen.data_dir / f"session-{session_id}.jsonl"
        if not session_file.exists():
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        session_data = transcript_gen.load_session_data(session_file)
        transcript_chunks = transcript_gen.extract_transcript(session_data)
        transcript_text = transcript_gen.generate_transcript_text(session_data, transcript_chunks)
        
        return {"transcript": transcript_text, "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating transcript: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host=config.HOST, port=config.PORT)
