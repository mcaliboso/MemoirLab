from stt import STTPipeline
import numpy as np
import time

print("Testing STT Pipeline with debug...")
stt = STTPipeline()
stt.start_session()

print(f"Initial state: buffer={len(stt.audio_buffer)}, last_time={stt.last_transcription_time}")

# Send multiple chunks
for i in range(5):
    print(f"\n--- Chunk {i+1} ---")
    mock_audio = np.random.randint(-1000, 1000, 16000, dtype=np.int16)
    audio_bytes = mock_audio.tobytes()
    
    chunks = list(stt.process_audio_chunk(audio_bytes))
    print(f"Generated {len(chunks)} chunks")
    for chunk in chunks:
        print(f"  - {chunk.text}")
    
    print(f"Buffer size after: {len(stt.audio_buffer)}")
    print(f"Last transcription time: {stt.last_transcription_time}")
    
    time.sleep(1)

print("\n--- Final test with longer audio ---")
# Send 3 seconds of audio
mock_audio_long = np.random.randint(-1000, 1000, 48000, dtype=np.int16)  # 3 seconds
audio_bytes_long = mock_audio_long.tobytes()

chunks = list(stt.process_audio_chunk(audio_bytes_long))
print(f"Generated {len(chunks)} chunks")
for chunk in chunks:
    print(f"  - {chunk.text}")
