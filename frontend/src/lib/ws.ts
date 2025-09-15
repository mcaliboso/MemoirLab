import { UIUpdate } from './types';

export class WebSocketManager {
  private ws: WebSocket | null = null;
  private sessionId: string = '';
  private onMessage: ((data: UIUpdate) => void) | null = null;
  private onConnect: (() => void) | null = null;
  private onDisconnect: (() => void) | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;

  connect(sessionId: string, onMessage: (data: UIUpdate) => void, onConnect?: () => void, onDisconnect?: () => void) {
    this.sessionId = sessionId;
    this.onMessage = onMessage;
    this.onConnect = onConnect || null;
    this.onDisconnect = onDisconnect || null;
    
    this.ws = new WebSocket(`ws://localhost:8000/ws/${sessionId}`);
    
    this.ws.onopen = () => {
      console.log('WebSocket connected');
      this.reconnectAttempts = 0;
      this.onConnect?.();
    };
    
    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        this.onMessage?.(data);
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };
    
    this.ws.onclose = () => {
      console.log('WebSocket disconnected');
      this.onDisconnect?.();
      this.attemptReconnect();
    };
    
    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
  }

  private attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`Attempting to reconnect... (${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
      
      setTimeout(() => {
        if (this.sessionId && this.onMessage) {
          this.connect(this.sessionId, this.onMessage, this.onConnect || undefined, this.onDisconnect || undefined);
        }
      }, this.reconnectDelay * this.reconnectAttempts);
    } else {
      console.error('Max reconnection attempts reached');
    }
  }

  sendAudio(audioData: ArrayBuffer) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(audioData);
    }
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.sessionId = '';
    this.onMessage = null;
    this.onConnect = null;
    this.onDisconnect = null;
    this.reconnectAttempts = 0;
  }
}

export const wsManager = new WebSocketManager();
