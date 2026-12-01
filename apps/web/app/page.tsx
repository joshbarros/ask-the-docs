"use client";

import { useState } from "react";
import "./globals.css";

type Source = { id: string; source: string };
type Message = { role: "user" | "assistant"; text: string; sources?: Source[]; mode?: string };
type StreamEvent = { type?: string; text?: string; sources?: Source[]; mode?: string };

const suggestions = [
  "Why does naive RAG fail?",
  "What is hybrid search?",
  "What is an approval gate in agents?",
  "How do I evaluate an LLM system?",
];

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  async function ask(q: string) {
    const question = q.trim();
    if (!question || loading) return;
    setMessages((m) => [
      ...m,
      { role: "user", text: question },
      { role: "assistant", text: "", mode: "streaming" },
    ]);
    setInput("");
    setLoading(true);

    const patchLast = (fn: (msg: Message) => Message) =>
      setMessages((m) => {
        if (!m.length) return m;
        const copy = [...m];
        copy[copy.length - 1] = fn(copy[copy.length - 1]);
        return copy;
      });

    try {
      const res = await fetch("/api/chat/stream", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ question }),
      });
      if (!res.body) throw new Error("no response body");

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const parts = buffer.split("\n\n");
        buffer = parts.pop() ?? "";
        for (const part of parts) {
          const line = part.trim();
          if (!line.startsWith("data:")) continue;
          const payload = line.slice(5).trim();
          if (!payload) continue;
          let ev: StreamEvent;
          try {
            ev = JSON.parse(payload) as StreamEvent;
          } catch {
            continue;
          }
          const delta = ev.text;
          if (ev.type === "delta" && delta) {
            patchLast((x) => ({ ...x, text: x.text + delta }));
          } else if (ev.type === "done") {
            const sources = ev.sources;
            const mode = ev.mode;
            patchLast((x) => ({ ...x, sources, mode }));
          }
        }
      }
    } catch (e) {
      patchLast((x) => ({ ...x, text: `Error: ${(e as Error).message}` }));
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ maxWidth: 760, margin: "0 auto", padding: "48px 20px" }}>
      <header style={{ marginBottom: 24 }}>
        <div style={{ fontSize: 12, letterSpacing: 2, textTransform: "uppercase", color: "#8a93a6" }}>
          Production RAG · hybrid retrieval · evals · guardrails · streaming
        </div>
        <h1 style={{ fontSize: 32, margin: "8px 0 4px" }}>
          Ask the Docs <span style={{ color: "#7c5cff" }}>—</span> grounded answers with citations
        </h1>
        <p style={{ color: "#8a93a6", margin: 0 }}>
          Streaming answers, citation-grounded, with input guardrails and PII redaction.
        </p>
      </header>

      <div
        style={{
          border: "1px solid rgba(255,255,255,0.08)",
          borderRadius: 16,
          background: "rgba(255,255,255,0.03)",
          padding: 20,
          minHeight: 300,
        }}
      >
        {messages.length === 0 ? (
          <div>
            <div style={{ color: "#8a93a6", fontSize: 13, marginBottom: 12 }}>Try one:</div>
            {suggestions.map((s) => (
              <button
                key={s}
                onClick={() => ask(s)}
                style={{
                  display: "block",
                  marginBottom: 8,
                  background: "rgba(255,255,255,0.04)",
                  border: "1px solid rgba(255,255,255,0.08)",
                  color: "#e8ecf5",
                  borderRadius: 999,
                  padding: "8px 14px",
                  cursor: "pointer",
                }}
              >
                {s}
              </button>
            ))}
          </div>
        ) : (
          messages.map((m, i) => (
            <div key={i} style={{ marginBottom: 16 }}>
              <div style={{ fontSize: 12, color: "#8a93a6", marginBottom: 4 }}>
                {m.role === "user" ? "You" : "Assistant"}
                {m.mode === "llm" ? " · llm" : m.mode === "fallback" ? " · fallback" : m.mode === "guardrail" ? " · guardrail" : ""}
              </div>
              <div style={{ whiteSpace: "pre-wrap", lineHeight: 1.6 }}>{m.text}</div>
              {m.sources?.length ? (
                <div style={{ marginTop: 8, display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {m.sources.map((s) => (
                    <span
                      key={s.id}
                      style={{
                        fontSize: 11,
                        fontFamily: "monospace",
                        background: "rgba(34,211,238,0.08)",
                        color: "#22d3ee",
                        borderRadius: 6,
                        padding: "2px 8px",
                      }}
                    >
                      {s.id}
                    </span>
                  ))}
                </div>
              ) : null}
            </div>
          ))
        )}
        {loading ? <div style={{ color: "#8a93a6", fontSize: 13 }}>Thinking…</div> : null}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          ask(input);
        }}
        style={{ display: "flex", gap: 8, marginTop: 16 }}
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question about the docs…"
          style={{
            flex: 1,
            background: "#0a0c14",
            border: "1px solid rgba(255,255,255,0.1)",
            color: "#e8ecf5",
            borderRadius: 12,
            padding: "12px 16px",
          }}
        />
        <button
          type="submit"
          disabled={loading}
          style={{
            background: "#e8ecf5",
            color: "#05060a",
            border: "none",
            borderRadius: 12,
            padding: "12px 20px",
            fontWeight: 600,
            cursor: "pointer",
          }}
        >
          Send
        </button>
      </form>
    </main>
  );
}
