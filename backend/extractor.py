import re
import spacy
from typing import Dict, List, Set
from datetime import datetime

# Year pattern for extracting years
YEAR_PATTERN = re.compile(r"\b(19|20)\d{2}\b")

# Topic classification rules
TOPIC_RULES = {
    "Childhood": [
        "school", "child", "kid", "playground", "childhood", "growing up",
        "elementary", "grade", "teacher", "classmate", "recess", "homework"
    ],
    "Family": [
        "mother", "father", "sister", "brother", "married", "kids", "family",
        "mom", "dad", "grandmother", "grandfather", "aunt", "uncle", "cousin",
        "spouse", "husband", "wife", "son", "daughter", "grandchild"
    ],
    "WorkService": [
        "job", "work", "factory", "service", "volunteer", "career", "profession",
        "office", "company", "boss", "colleague", "retirement", "pension",
        "military", "army", "navy", "air force", "veteran", "duty"
    ],
    "Places": [
        "moved to", "city", "street", "neighborhood", "house", "apartment",
        "town", "state", "country", "home", "address", "lived", "residence"
    ],
    "TurningPoints": [
        "decided", "changed", "after that", "lost", "first time", "turning point",
        "important", "significant", "moment", "realized", "understood", "learned"
    ],
    "Favorites": [
        "favorite", "love", "music", "movie", "food", "book", "hobby",
        "enjoy", "like", "prefer", "best", "most", "treasure"
    ],
    "Advice": [
        "advice", "lesson", "I would tell", "wish I knew", "learned",
        "important", "remember", "should", "would", "could", "if I were"
    ]
}

class Extractor:
    def __init__(self):
        self.nlp = None
        self._load_model()
    
    def _load_model(self):
        """Load spaCy model with fallback"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Warning: spaCy model 'en_core_web_sm' not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities from text"""
        entities = {
            "people": [],
            "places": [],
            "years": []
        }
        
        # Extract years using regex
        years = [int(year) for year in YEAR_PATTERN.findall(text)]
        entities["years"] = years
        
        if self.nlp is None:
            # Fallback: simple keyword extraction
            return entities
        
        try:
            doc = self.nlp(text)
            
            # Extract people (PERSON entities)
            people = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
            entities["people"] = list(set(people))  # Remove duplicates
            
            # Extract places (GPE and LOC entities)
            places = []
            for ent in doc.ents:
                if ent.label_ in ("GPE", "LOC"):  # Geopolitical entities and locations
                    places.append(ent.text)
            entities["places"] = list(set(places))  # Remove duplicates
            
        except Exception as e:
            print(f"Error in entity extraction: {e}")
        
        return entities
    
    def classify_topics(self, text: str) -> List[str]:
        """Classify text into topic categories"""
        text_lower = text.lower()
        topics = []
        
        for topic, keywords in TOPIC_RULES.items():
            if any(keyword in text_lower for keyword in keywords):
                topics.append(topic)
        
        # If no topics found, mark as unassigned
        if not topics:
            topics = ["Unassigned"]
        
        return topics
    
    def update(self, text: str, chunk_id: str) -> Dict:
        """Process text and return extraction update"""
        entities = self.extract_entities(text)
        topics = self.classify_topics(text)
        
        return {
            "type": "extraction_update",
            "chunk_id": chunk_id,
            "entities": entities,
            "topics": topics,
            "timestamp": datetime.now().timestamp()
        }
    
    def get_topic_keywords(self) -> Dict[str, List[str]]:
        """Get all topic keywords for debugging"""
        return TOPIC_RULES.copy()
