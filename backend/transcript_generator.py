import json
import os
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

class TranscriptGenerator:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
    
    def get_session_files(self) -> List[Path]:
        """Get all session files in the data directory"""
        return list(self.data_dir.glob("session-*.jsonl"))
    
    def load_session_data(self, session_file: Path) -> Dict[str, Any]:
        """Load and parse session data from JSONL file"""
        events = []
        session_info = {
            "session_id": session_file.stem.replace("session-", ""),
            "created_at": None,
            "events": []
        }
        
        with open(session_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    event = json.loads(line)
                    events.append(event)
                    
                    # Extract session metadata from first event
                    if not session_info["created_at"] and "timestamp" in event:
                        session_info["created_at"] = event["timestamp"]
        
        session_info["events"] = events
        return session_info
    
    def extract_transcript(self, session_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract transcript chunks from session data"""
        transcript_chunks = []
        
        for event in session_data["events"]:
            if event.get("event", {}).get("type") == "transcript_chunk":
                chunk_data = event["event"]
                transcript_chunks.append({
                    "id": chunk_data.get("id", ""),
                    "speaker": chunk_data.get("speaker", "SENIOR"),
                    "t_start": chunk_data.get("t_start", 0),
                    "t_end": chunk_data.get("t_end", 0),
                    "text": chunk_data.get("text", ""),
                    "confidence": chunk_data.get("confidence", 0),
                    "highlights": chunk_data.get("highlights", [])
                })
        
        return transcript_chunks
    
    def format_time(self, seconds: float) -> str:
        """Format time in seconds to MM:SS format"""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"
    
    def generate_transcript_text(self, session_data: Dict[str, Any], transcript_chunks: List[Dict[str, Any]]) -> str:
        """Generate formatted transcript text"""
        session_id = session_data["session_id"]
        created_at = session_data["created_at"]
        
        # Format timestamp
        if created_at:
            try:
                dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                formatted_date = dt.strftime("%B %d, %Y at %I:%M %p")
            except:
                formatted_date = created_at
        else:
            formatted_date = "Unknown date"
        
        # Start building transcript
        lines = []
        lines.append("# Interview Transcript")
        lines.append(f"**Session ID:** {session_id}")
        lines.append(f"**Date:** {formatted_date}")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        if not transcript_chunks:
            lines.append("*No transcript data available.*")
            return "\n".join(lines)
        
        # Group chunks by speaker for better formatting
        current_speaker = None
        current_text = []
        
        for chunk in transcript_chunks:
            speaker = chunk["speaker"]
            text = chunk["text"].strip()
            time_str = self.format_time(chunk["t_start"])
            
            if not text or text in ["[No speech detected]", "[Transcription error - please check audio input]"]:
                continue
            
            # If speaker changed, flush current text
            if current_speaker and current_speaker != speaker:
                if current_text:
                    lines.append(f"**{current_speaker}:** {' '.join(current_text)}")
                    current_text = []
            
            current_speaker = speaker
            current_text.append(text)
        
        # Flush remaining text
        if current_speaker and current_text:
            lines.append(f"**{current_speaker}:** {' '.join(current_text)}")
        
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("*This transcript was generated automatically from audio recording.*")
        lines.append("*Please review for accuracy and completeness.*")
        
        return "\n".join(lines)
    
    def generate_transcript_file(self, session_id: str = None) -> str:
        """Generate transcript file for a specific session or the most recent one"""
        session_files = self.get_session_files()
        
        if not session_files:
            return "No session files found."
        
        # If no session_id provided, use the most recent
        if not session_id:
            session_file = max(session_files, key=lambda f: f.stat().st_mtime)
        else:
            session_file = self.data_dir / f"session-{session_id}.jsonl"
            if not session_file.exists():
                return f"Session {session_id} not found."
        
        # Load session data
        session_data = self.load_session_data(session_file)
        transcript_chunks = self.extract_transcript(session_data)
        
        # Generate transcript text
        transcript_text = self.generate_transcript_text(session_data, transcript_chunks)
        
        # Save to file
        output_file = self.data_dir / f"transcript-{session_data['session_id']}.md"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(transcript_text)
        
        return str(output_file)

if __name__ == "__main__":
    generator = TranscriptGenerator()
    result = generator.generate_transcript_file()
    print(f"Generated transcript: {result}")
