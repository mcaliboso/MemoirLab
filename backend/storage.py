import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from schemas import EventLog, SessionConfig
from config import config

class SessionStore:
    def __init__(self):
        self.sessions: Dict[str, SessionConfig] = {}
        self.data_dir = config.DATA_DIR
        os.makedirs(self.data_dir, exist_ok=True)
    
    def start(self, session_id: str, resident_name: str = "Unknown", community: str = "Unknown") -> 'Session':
        """Start a new interview session"""
        session_config = SessionConfig(
            session_id=session_id,
            resident_name=resident_name,
            community=community
        )
        self.sessions[session_id] = session_config
        return Session(session_id, session_config, self.data_dir)
    
    def end(self, session_id: str):
        """End a session and clean up"""
        if session_id in self.sessions:
            del self.sessions[session_id]
    
    def cleanup_old_sessions(self):
        """Remove sessions older than retention period"""
        cutoff = datetime.now() - timedelta(days=config.RETENTION_DAYS)
        for session_id, session_config in list(self.sessions.items()):
            if session_config.created_at < cutoff:
                self.end(session_id)

class Session:
    def __init__(self, session_id: str, config: SessionConfig, data_dir: str):
        self.session_id = session_id
        self.config = config
        self.data_dir = data_dir
        self.log_file = os.path.join(data_dir, f"session-{session_id}.jsonl")
        self.coverage = CoverageTracker()
        
    def write_event(self, event: dict):
        """Write an event to the JSONL log file"""
        log_entry = EventLog(
            timestamp=datetime.now(),
            session_id=self.session_id,
            event=event
        )
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_entry.model_dump_json() + "\n")
    
    def get_events(self) -> List[dict]:
        """Read all events from the log file"""
        events = []
        if os.path.exists(self.log_file):
            with open(self.log_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        events.append(json.loads(line))
        return events

class CoverageTracker:
    def __init__(self):
        self.topics = {
            "Childhood": False,
            "Family": False,
            "WorkService": False,
            "Places": False,
            "TurningPoints": False,
            "Favorites": False,
            "Advice": False
        }
        self.last_mentions = {}
        self.last_update = 0.0
    
    def update(self, extraction: dict) -> dict:
        """Update coverage based on extraction results"""
        current_time = extraction.get("timestamp", 0.0)
        
        # Update topic coverage
        for topic in extraction.get("topics", []):
            if topic in self.topics:
                self.topics[topic] = True
                self.last_mentions[topic] = current_time
        
        # Find gaps
        gaps = [topic for topic, covered in self.topics.items() if not covered]
        
        self.last_update = current_time
        
        return {
            "type": "coverage_state",
            "covered": self.topics.copy(),
            "last_mentions": self.last_mentions.copy(),
            "gaps": gaps
        }
