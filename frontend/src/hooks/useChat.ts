import { useState } from "react";
import { api } from "../services/api";
import type { ChatResponse, Source } from "../types/chat";

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
}

export function useChat(paperId: string) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const send = async (question: string) => {
    const clean = question.trim();
    if (!clean || loading) return;
    setError("");
    setMessages((current) => [...current, { role: "user", content: clean }]);
    setLoading(true);
    try {
      const response: ChatResponse = await api.chat(paperId, clean);
      setMessages((current) => [...current, { role: "assistant", content: response.answer, sources: response.sources }]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to generate an answer");
    } finally {
      setLoading(false);
    }
  };

  const clear = () => setMessages([]);
  return { messages, loading, error, send, clear };
}
