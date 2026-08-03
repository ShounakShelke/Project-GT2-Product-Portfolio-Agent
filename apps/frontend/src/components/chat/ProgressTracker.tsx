import React, { useEffect, useState } from "react";

export function ProgressTracker({ sessionId }: { sessionId: string }) {
  const [messages, setMessages] = useState<string[]>([]);

  useEffect(() => {
    // Stub for WebSocket connection to listen to Orchestrator's progress events
    const ws = new WebSocket(`ws://localhost:8000/ws/progress/${sessionId}`);
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setMessages((prev) => [...prev, data.message]);
    };

    return () => ws.close();
  }, [sessionId]);

  return (
    <div className="flex flex-col gap-1 text-xs text-muted-foreground p-2 bg-muted/20 rounded-md">
      <div className="font-semibold mb-1">Agent Progress:</div>
      {messages.map((msg, idx) => (
        <div key={idx}>✓ {msg}</div>
      ))}
      {messages.length === 0 && <div>Waiting for agent...</div>}
    </div>
  );
}
