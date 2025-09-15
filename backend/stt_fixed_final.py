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
        self.vad = webrtcvad.Vad(1)  # Less aggressive VAD
        self.model = None
        self.audio_buffer = []
        self.chunk_counter = 0
        self.session_start_time = 0.0
        self.last_transcription_time = 0.0
        
    def initialize_model(self):
        """Initialize the Whisper model (lazy loading)"""
        if self.model is None:
            try:
                self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
                print("✅ Whisper model loaded successfully")
            except Exception as e:
                print(f"❌ Could not load Whisper model: {e}")
                self.model = None
    
    def start_session(self):
        """Start a new recording session"""
        self.session_start_time = time.time()
        self.chunk_counter = 0
        self.audio_buffer = []
        self.last_transcription_time = time.time()  # Initialize with current time
    
    def process_audio_chunk(self, audio_data: bytes) -> Generator[TranscriptChunk, None, None]:
        """Process incoming audio data and yield transcript chunks"""
        if not self.initialize_model():
            return
        
        # Convert bytes to numpy array
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        
        # Add to buffer
        self.audio_buffer.extend(audio_array)
        
        current_time = time.time()
        
        # Debug logging
        print(f"Audio chunk: {len(audio_array)} samples, buffer: {len(self.audio_buffer)}, time_diff: {current_time - self.last_transcription_time}")
        
        # Simple approach: transcribe every 3 seconds if we have enough audio
        if (current_time - self.last_transcription_time) >= 3.0 and len(self.audio_buffer) >= self.sample_rate * 2:
            print(f"Triggering transcription: {len(self.audio_buffer)} samples")
            yield from self._transcribe_buffer()
            # Don't clear buffer here - let _transcribe_buffer handle it
            self.last_transcription_time = current_time
            return
        
        # Also check VAD for more responsive transcription
        frame_duration = 30  # ms
        frame_size = int(self.sample_rate * frame_duration / 1000)
        
        if len(self.audio_buffer) >= frame_size * 5:  # Process in 5-frame chunks
            # Extract frames for VAD
            frames = []
            for i in range(0, len(self.audio_buffer) - frame_size + 1, frame_size):
                frame = self.audio_buffer[i:i + frame_size]
                if len(frame) == frame_size:
                    frames.append(frame)
            
            # Check for voice activity with lower threshold
            voice_frames = 0
            for frame in frames:
                try:
                    if self.vad.is_speech(frame.tobytes(), self.sample_rate):
                        voice_frames += 1
                except:
                    # If VAD fails, assume speech
                    voice_frames += 1
            
            # More lenient voice detection
            if voice_frames > len(frames) * 0.1 and len(self.audio_buffer) >= self.sample_rate * 3:
                print(f"VAD triggered transcription: {len(self.audio_buffer)} samples")
                yield from self._transcribe_buffer()
                # Don't clear buffer here - let _transcribe_buffer handle it
                self.last_transcription_time = current_time
    
    def _transcribe_buffer(self) -> Generator[TranscriptChunk, None, None]:
        """Transcribe the current audio buffer"""
        if self.model is None:
            # Fallback: create mock transcript for testing
            self.chunk_counter += 1
            current_time = time.time() - self.session_start_time
            yield TranscriptChunk(
                id=f"c_{self.chunk_counter:06d}",
                speaker="SENIOR",
                t_start=current_time - 3.0,
                t_end=current_time,
                text="[Audio detected - Whisper model not available]",
                confidence=0.5
            )
            # Clear buffer after transcription
            self.audio_buffer = []
            return
        
        try:
            # Convert buffer to numpy array
            audio_array = np.array(self.audio_buffer, dtype=np.float32) / 32768.0
            
            print(f"Transcribing {len(audio_array)} samples...")
            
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
            segments_processed = 0
            for segment in segments:
                if segment.text.strip():
                    segments_processed += 1
                    yield TranscriptChunk(
                        id=f"c_{self.chunk_counter:06d}",
                        speaker="SENIOR",  # TODO: Implement diarization
                        t_start=current_time - 3.0 + segment.start,
                        t_end=current_time - 3.0 + segment.end,
                        text=segment.text.strip(),
                        confidence=segment.avg_logprob
                    )
            
            if segments_processed == 0:
                # No speech detected, create a placeholder
                yield TranscriptChunk(
                    id=f"c_{self.chunk_counter:06d}",
                    speaker="SENIOR",
                    t_start=current_time - 3.0,
                    t_end=current_time,
                    text="[No speech detected]",
                    confidence=0.0
                )
            
            # Clear buffer after transcription
            self.audio_buffer = []
                    
        except Exception as e:
            print(f"Error in transcription: {e}")
            # Fallback to mock data
            self.chunk_counter += 1
            current_time = time.time() - self.session_start_time
            yield TranscriptChunk(
                id=f"c_{self.chunk_counter:06d}",
                speaker="SENIOR",
                t_start=current_time - 3.0,
                t_end=current_time,
                text="[Transcription error - please check audio input]",
                confidence=0.0
            )
            # Clear buffer after transcription
            self.audio_buffer = []
    
    def end_session(self):
        """End the current session and process any remaining audio"""
        if self.audio_buffer and len(self.audio_buffer) > self.sample_rate:  # At least 1 second
            yield from self._transcribe_buffer()
        self.audio_buffer = []
