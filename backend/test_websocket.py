import asyncio
import websockets
import json
import numpy as np

async def test_websocket():
    uri = "ws://localhost:8000/ws/test_session_123"
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connected successfully")
            
            # Send some mock audio data
            mock_audio = np.random.randint(-1000, 1000, 16000, dtype=np.int16)  # 1 second
            audio_bytes = mock_audio.tobytes()
            
            print("Sending mock audio data...")
            await websocket.send(audio_bytes)
            
            # Wait for response
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=10.0)
                data = json.loads(response)
                print(f"✅ Received response: {data}")
            except asyncio.TimeoutError:
                print("❌ No response received within 10 seconds")
            
    except Exception as e:
        print(f"❌ WebSocket connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_websocket())
