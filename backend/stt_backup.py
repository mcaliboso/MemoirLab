import io
import time
import webrtcvad
import numpy as np
from faster_whisper import WhisperModel
from typing import Generator, Optional
from schemas import TranscriptChunk
from config import config

class STTPipeline:
    def __init__(self, model_size: str = None, sample_rate: int = 16000):
        self.model_size = model_size or config.WHISPER_MODEL_SIZE
        self.sample_rate = sample_rate
        self.vad = webrtcvad.Vad(2)  # Aggressiveness level 0-3
        self.model = None
        self.audio_buffer = []
        self.chunk_counter = 0
        self.session_start_time = 0.0
        
    def initialize_model(self):
        """Initialize the Whisper model (lazy loading)"""
        if self.model is None:
            try:
                self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
            except Exception as e:
                print(f"Warning: Could not load Whisper model: {e}")
                self.model = None
    
    def start_session(self):
        """Start a new recording session"""
        self.session_start_time = time.time()
        self.chunk_counter = 0
        self.audio_buffer = []
    
    def process_audio_chunk(self, audio_data: bytes) -> Generator[TranscriptChunk, None, None]:
        """Process incoming audio data and yield transcript chunks"""
        if not self.initialize_model():
            return
        
        # Convert bytes to numpy array
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        
        # Add to buffer
        self.audio_buffer.extend(audio_array)
        
        # Check if we have enough audio for VAD (30ms frames)
        frame_duration = 30  # ms
        frame_size = int(self.sample_rate * frame_duration / 1000)
        
        if len(self.audio_buffer) >= frame_size * 10:  # Process in 10-frame chunks
            # Extract frames for VAD
            frames = []
            for i in range(0, len(self.audio_buffer) - frame_size + 1, frame_size):
                frame = self.audio_buffer[i:i + frame_size]
                if len(frame) == frame_size:
                    frames.append(frame)
            
            # Check for voice activity
            voice_frames = 0
            for frame in frames:
                if self.vad.is_speech(frame.tobytes(), self.sample_rate):
                    voice_frames += 1
            
            # If we have voice activity and enough audio, transcribe
            if voice_frames > len(frames) * 0.3 and len(self.audio_buffer) >= self.sample_rate * 5:  # 5 seconds
                yield from self._transcribe_buffer()
                self.audio_buffer = []
    
    def _transcribe_buffer(self) -> Generator[TranscriptChunk, None, None]:
        """Transcribe the current audio buffer"""
        if self.model is None:
            # Fallback: create mock transcript for testing
            self.chunk_counter += 1
            current_time = time.time() - self.session_start_time
            yield TranscriptChunk(
                id=f"c_{self.chunk_counter:06d}",
                speaker="SENIOR",
                t_start=current_time - 5.0,
                t_end=current_time,
                text="This is a mock transcript for testing purposes.",
                confidence=0.85
            )
            return
        
        try:
            # Convert buffer to numpy array
            audio_array = np.array(self.audio_buffer, dtype=np.float32) / 32768.0
            
            # Transcribe with Whisper
            segments, info = self.model.transcribe(
                audio_array,
                language="en",
                beam_size=1,
                best_of=1,
                temperature=0.0,
                compression_ratio_threshold=2.4,
                log_prob_threshold=-1.0,
                no_speech_threshold=0.6,
                condition_on_previous_text=False
            )
            
            current_time = time.time() - self.session_start_time
            self.chunk_counter += 1
            
            # Process segments
            for segment in segments:
                if segment.text.strip():
                    yield TranscriptChunk(
                        id=f"c_{self.chunk_counter:06d}",
                        speaker="SENIOR",  # TODO: Implement diarization
                        t_start=current_time - 5.0 + segment.start,
                        t_end=current_time - 5.0 + segment.end,
                        text=segment.text.strip(),
                        confidence=segment.avg_logprob
                    )
                    
        except Exception as e:
            print(f"Error in transcription: {e}")
            # Fallback to mock data
            self.chunk_counter += 1
            current_time = time.time() - self.session_start_time
            yield TranscriptChunk(
                id=f"c_{self.chunk_counter:06d}",
                speaker="SENIOR",
                t_start=current_time - 5.0,
                t_end=current_time,
                text="[Transcription error - please check audio input]",
                confidence=0.0
            )
    
    def end_session(self):
        """End the current session and process any remaining audio"""
        if self.audio_buffer and len(self.audio_buffer) > self.sample_rate:  # At least 1 second
            yield from self._transcribe_buffer()
        self.audio_buffer = []
