import asyncio
import websockets
import json
import numpy as np
import time

async def test_websocket_with_wait():
    uri = "ws://localhost:8000/ws/test_session_456"
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connected successfully")
            
            # Send multiple chunks of audio data with delays
            for i in range(5):
                print(f"Sending audio chunk {i+1}...")
                mock_audio = np.random.randint(-1000, 1000, 16000, dtype=np.int16)  # 1 second
                audio_bytes = mock_audio.tobytes()
                await websocket.send(audio_bytes)
                
                # Wait a bit between chunks
                await asyncio.sleep(1)
                
                # Try to receive any response
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                    data = json.loads(response)
                    print(f"✅ Received response: {data}")
                except asyncio.TimeoutError:
                    print("⏳ No response yet...")
            
            # Wait a bit more for final processing
            print("Waiting for final processing...")
            await asyncio.sleep(5)
            
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                data = json.loads(response)
                print(f"✅ Final response: {data}")
            except asyncio.TimeoutError:
                print("❌ No final response received")
            
    except Exception as e:
        print(f"❌ WebSocket connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_websocket_with_wait())
