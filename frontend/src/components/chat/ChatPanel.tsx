import { useRef, useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import { Send, Trash2, Sparkles } from "lucide-react";
import { useChat } from "../../hooks/useChat";

const suggestions = [
  "What is the main objective of this paper?",
  "Explain the proposed methodology.",
  "Which dataset was used?",
  "What are the main experimental results?",
];

export function ChatPanel({ paperId }: { paperId: string }) {
  const { messages, loading, error, send, clear } = useChat(paperId);
  const [question, setQuestion] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const submit = () => {
    if (!question.trim()) return;
    void send(question);
    setQuestion("");
  };

  return (
    <div className="chat-panel">
      <div className="chat-toolbar">
        <div><Sparkles size={16} /><span>Ask this paper</span></div>
        <button className="text-button" onClick={clear} disabled={!messages.length}><Trash2 size={14} /> Clear</button>
      </div>
      <div className="messages">
        {messages.length === 0 && (
          <div className="suggestions">
            <p>Start with a question</p>
            {suggestions.map((suggestion) => (
              <button key={suggestion} onClick={() => { setQuestion(suggestion); void send(suggestion); }}>{suggestion}</button>
            ))}
          </div>
        )}
        {messages.map((message, index) => (
          <div className={`message ${message.role}`} key={index}>
            <div className="message-avatar">{message.role === "user" ? "Y" : <Sparkles size={14} />}</div>
            <div className="message-body">
              <ReactMarkdown>{message.content}</ReactMarkdown>
              {message.sources && message.sources.length > 0 && (
                <div className="source-chips">
                  {message.sources.map((source, sourceIndex) => (
                    <button key={sourceIndex} title={source.snippet}>
                      {source.page ? `p. ${source.page}` : source.section || "Source"}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && <div className="message assistant"><div className="message-avatar"><Sparkles size={14} /></div><div className="typing"><span /><span /><span /></div></div>}
        {error && <p className="error-banner">{error}</p>}
        <div ref={bottomRef} />
      </div>
      <div className="chat-input">
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          onKeyDown={(event) => { if (event.key === "Enter") submit(); }}
          placeholder="Ask about this research paper..."
        />
        <button onClick={submit} disabled={loading || !question.trim()} aria-label="Send question"><Send size={18} /></button>
      </div>
    </div>
  );
}
