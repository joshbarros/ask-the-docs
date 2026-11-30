# Architecture — Ask the Docs MCP

Expose a RAG system as **Model Context Protocol** tools, usable from any MCP client.

## Diagram

```mermaid
sequenceDiagram
  participant C as MCP client (Claude/Cursor)
  participant S as ask-the-docs-mcp
  participant R as retriever (BM25)
  participant L as OpenRouter
  C->>S: tools/call ask(question)
  S->>R: search(question)
  R-->>S: top chunks + ids
  S->>L: grounded prompt (context)
  L-->>S: cited answer
  S-->>C: { answer, sources }
```

## Tools

| Tool | Purpose |
|------|---------|
| `search_docs(query, k)` | BM25 retrieval over the corpus |
| `ask(question)` | Grounded, cited answer (OpenRouter) |
| `list_sources()` | Indexed sources + chunk count |

## Key decisions

- **MCP over a custom API** — one protocol, every agent client can use it.
- **Stdio transport** — trivial to wire into Claude Desktop / Claude Code / Cursor.
- **Fallback** — without a key, `ask` returns the top chunk; the server never dead-ends.
