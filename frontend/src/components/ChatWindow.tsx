import { useState, useRef, useEffect } from "react";
import { createChatSession, sendChatMessage, getChatMessages, saveChatAsPresentacion } from "../api/client";
import type { ChatMessage } from "../api/client";

interface Props {
  caseId: number;
}

export default function ChatWindow({ caseId }: Props) {
  const [sessionId, setSessionId] = useState<number | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamingText, setStreamingText] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Crear sesión al montar
  useEffect(() => {
    createChatSession(caseId).then((s) => {
      setSessionId(s.id);
      getChatMessages(s.id).then(setMessages).catch(() => {});
    });
  }, [caseId]);

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streamingText]);

  const handleSend = async () => {
    if (!input.trim() || !sessionId || isStreaming) return;

    const userMsg: ChatMessage = {
      id: Date.now(),
      session_id: sessionId,
      role: "user",
      content: input,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setIsStreaming(true);
    setStreamingText("");

    await sendChatMessage(sessionId, userMsg.content, (token) => {
      setStreamingText((prev) => prev + token);
    });

    // Refrescar historial
    const updated = await getChatMessages(sessionId);
    setMessages(updated);
    setIsStreaming(false);
    setStreamingText("");
  };

  const handleSave = async () => {
    if (!sessionId) return;
    try {
      const result = await saveChatAsPresentacion(sessionId);
      alert(`Guardado como presentación: ${result.title} (ID: ${result.presentacion_id})`);
    } catch (e: any) {
      alert(`Error: ${e.message}`);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", border: "1px solid #e5e7eb", borderRadius: 8, overflow: "hidden" }}>
      {/* Header */}
      <div style={{ padding: "8px 12px", background: "#f8fafc", borderBottom: "1px solid #e5e7eb", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <span style={{ fontSize: 12, fontWeight: 600 }}>Chat — gemma4:12b</span>
        <button
          onClick={handleSave}
          disabled={isStreaming || messages.length === 0}
          style={{
            padding: "4px 10px",
            border: "1px solid #16a34a",
            borderRadius: 4,
            background: "#16a34a",
            color: "#fff",
            cursor: "pointer",
            fontSize: 11,
            opacity: isStreaming || messages.length === 0 ? 0.5 : 1,
          }}
        >
          Guardar como presentacion
        </button>
      </div>

      {/* Messages */}
      <div style={{ flex: 1, overflow: "auto", padding: 12, minHeight: 200, maxHeight: 400, background: "#fff" }}>
        {messages.length === 0 && !isStreaming && (
          <p style={{ color: "#999", textAlign: "center", fontSize: 12 }}>
            Pedile al asistente que redacte una presentacion...
          </p>
        )}
        {messages.map((m) => (
          <div
            key={m.id}
            style={{
              marginBottom: 10,
              padding: "8px 12px",
              borderRadius: 8,
              background: m.role === "user" ? "#eff6ff" : "#f0fdf4",
              fontSize: 13,
              whiteSpace: "pre-wrap",
              lineHeight: 1.5,
            }}
          >
            <strong style={{ fontSize: 11, color: m.role === "user" ? "#3b82f6" : "#16a34a" }}>
              {m.role === "user" ? "Vos" : "Asistente"}:
            </strong>
            {" "}
            {m.content}
          </div>
        ))}
        {isStreaming && streamingText && (
          <div style={{ marginBottom: 10, padding: "8px 12px", borderRadius: 8, background: "#f0fdf4", fontSize: 13, whiteSpace: "pre-wrap", lineHeight: 1.5 }}>
            <strong style={{ fontSize: 11, color: "#16a34a" }}>Asistente:</strong> {streamingText}
            <span style={{ animation: "blink 1s infinite" }}>|</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div style={{ display: "flex", gap: 8, padding: 8, borderTop: "1px solid #e5e7eb", background: "#f8fafc" }}>
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Escribí tu mensaje..."
          rows={2}
          style={{
            flex: 1,
            padding: 8,
            border: "1px solid #d1d5db",
            borderRadius: 6,
            fontSize: 13,
            resize: "none",
            fontFamily: "inherit",
          }}
        />
        <button
          onClick={handleSend}
          disabled={isStreaming || !input.trim()}
          style={{
            padding: "8px 16px",
            border: "none",
            borderRadius: 6,
            background: "#2563eb",
            color: "#fff",
            cursor: "pointer",
            fontSize: 13,
            fontWeight: 500,
            opacity: isStreaming || !input.trim() ? 0.5 : 1,
          }}
        >
          Enviar
        </button>
      </div>
    </div>
  );
}
