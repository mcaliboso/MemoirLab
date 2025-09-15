import json
import time
import random
from typing import Dict, List, Optional
from schemas import QuestionSuggestion
from config import config

class QuestionEngine:
    def __init__(self):
        self.last_question_time = 0.0
        self.question_counter = 0
        self.safety_keywords = [kw.lower() for kw in config.SAFETY_KEYWORDS]
    
    def should_suggest_question(self) -> bool:
        """Check if enough time has passed since last question"""
        current_time = time.time()
        return (current_time - self.last_question_time) >= config.MAX_QUESTION_INTERVAL_SEC
    
    def check_safety(self, text: str) -> bool:
        """Check if text contains safety-sensitive keywords"""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.safety_keywords)
    
    def suggest(self, state: Dict) -> Optional[QuestionSuggestion]:
        """Generate a question suggestion based on current state"""
        if not self.should_suggest_question():
            return None
        
        # Check for safety issues in recent text
        recent_text = ""
        for chunk in state.get("recent_chunks", [])[-3:]:  # Last 3 chunks
            recent_text += chunk.get("text", "") + " "
        
        if self.check_safety(recent_text):
            return self._create_safety_fallback()
        
        # Generate contextual question
        if config.USE_CLOUD_QA:
            return self._call_cloud_llm(state)
        else:
            return self._call_local_llm(state)
    
    def _create_safety_fallback(self) -> QuestionSuggestion:
        """Create a safety fallback question"""
        self.question_counter += 1
        self.last_question_time = time.time()
        
        return QuestionSuggestion(
            id=f"q_{self.question_counter:04d}",
            primary="Would you like to skip this topic or share something lighter?",
            gentle_alt="What music or place brings you comfort when times are hard?",
            rationale="Safety fallback",
            safety="fallback"
        )
    
    def _call_cloud_llm(self, state: Dict) -> QuestionSuggestion:
        """Call cloud LLM for question generation"""
        # TODO: Implement cloud LLM calls
        # For now, fall back to local generation
        return self._call_local_llm(state)
    
    def _call_local_llm(self, state: Dict) -> QuestionSuggestion:
        """Generate question using local logic (fallback when no LLM available)"""
        self.question_counter += 1
        self.last_question_time = time.time()
        
        # Extract context from state
        recent_chunks = state.get("recent_chunks", [])
        coverage = state.get("coverage", {})
        entities = state.get("entities", {})
        
        # Find gaps in coverage
        gaps = coverage.get("gaps", [])
        
        # Generate question based on context
        if gaps:
            topic = gaps[0]  # Focus on first gap
            question = self._generate_topic_question(topic, entities)
        else:
            # Deepen existing topics
            question = self._generate_deepening_question(recent_chunks, entities)
        
        return QuestionSuggestion(
            id=f"q_{self.question_counter:04d}",
            primary=question["primary"],
            gentle_alt=question["gentle_alt"],
            rationale=question["rationale"],
            safety="ok"
        )
    
    def _generate_topic_question(self, topic: str, entities: Dict) -> Dict:
        """Generate a question for a specific topic"""
        topic_questions = {
            "Childhood": {
                "primary": "What was your favorite thing about growing up?",
                "gentle_alt": "What games did you play as a child?",
                "rationale": f"Exploring {topic} topic"
            },
            "Family": {
                "primary": "Tell me about your family growing up.",
                "gentle_alt": "Who was most important to you in your family?",
                "rationale": f"Exploring {topic} topic"
            },
            "WorkService": {
                "primary": "What kind of work did you do?",
                "gentle_alt": "What was your first job like?",
                "rationale": f"Exploring {topic} topic"
            },
            "Places": {
                "primary": "What places have been most important in your life?",
                "gentle_alt": "Where did you grow up?",
                "rationale": f"Exploring {topic} topic"
            },
            "TurningPoints": {
                "primary": "What was a turning point in your life?",
                "gentle_alt": "When did you realize something important?",
                "rationale": f"Exploring {topic} topic"
            },
            "Favorites": {
                "primary": "What are some of your favorite things?",
                "gentle_alt": "What brings you joy?",
                "rationale": f"Exploring {topic} topic"
            },
            "Advice": {
                "primary": "What advice would you give to young people?",
                "gentle_alt": "What have you learned that's important?",
                "rationale": f"Exploring {topic} topic"
            }
        }
        
        return topic_questions.get(topic, {
            "primary": "What else would you like to share?",
            "gentle_alt": "Is there anything else you'd like to tell me?",
            "rationale": "General follow-up"
        })
    
    def _generate_deepening_question(self, recent_chunks: List, entities: Dict) -> Dict:
        """Generate a question to deepen recent topics"""
        people = entities.get("people", [])
        places = entities.get("places", [])
        years = entities.get("years", [])
        
        if people:
            person = people[0]
            return {
                "primary": f"Tell me more about {person}.",
                "gentle_alt": f"What was {person} like?",
                "rationale": "Deepening person mentioned"
            }
        elif places:
            place = places[0]
            return {
                "primary": f"What was it like living in {place}?",
                "gentle_alt": f"How did you end up in {place}?",
                "rationale": "Deepening place mentioned"
            }
        elif years:
            year = years[0]
            return {
                "primary": f"What was happening in your life around {year}?",
                "gentle_alt": f"What do you remember about {year}?",
                "rationale": "Deepening year mentioned"
            }
        else:
            return {
                "primary": "Can you tell me more about that?",
                "gentle_alt": "What else happened?",
                "rationale": "General deepening"
            }
    
    def render_question_prompt(self, state: Dict) -> str:
        """Render the LLM prompt for question generation"""
        recent_chunks = state.get("recent_chunks", [])
        entities = state.get("entities", {})
        coverage = state.get("coverage", {})
        
        # Build context
        context_lines = []
        for chunk in recent_chunks[-3:]:  # Last 3 chunks
            speaker = chunk.get("speaker", "UNKNOWN")
            text = chunk.get("text", "")
            timestamp = chunk.get("t_start", 0)
            context_lines.append(f"{speaker} ({timestamp:.1f}s): {text}")
        
        context = "\n".join(context_lines)
        
        # Build entities
        people = ", ".join(entities.get("people", []))
        places = ", ".join(entities.get("places", []))
        years = ", ".join(map(str, entities.get("years", [])))
        
        # Build coverage
        covered = coverage.get("covered", {})
        coverage_lines = []
        for topic, is_covered in covered.items():
            status = "✓" if is_covered else "✗"
            coverage_lines.append(f"{status} {topic}")
        coverage_text = "\n".join(coverage_lines)
        
        prompt = f"""Context (last 2–3 chunks with speakers & timestamps):
{context}

Entities so far:
People: {people}
Places: {places}
Years: {years}

Coverage board (✓ covered, ✗ missing):
{coverage_text}

Constraints:
- Prioritize filling one missing topic OR deepening just‑mentioned specifics.
- One sentence per question.
- Return JSON with keys {{"primary","gentle_alt","rationale"}} only.
"""
        return prompt
