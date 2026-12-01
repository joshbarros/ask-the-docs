export const runtime = "nodejs";

const API_URL = process.env.API_URL || "http://localhost:8000";

export async function POST(req: Request) {
  const body = await req.json().catch(() => ({}));
  try {
    const upstream = await fetch(`${API_URL}/chat/stream`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(body),
    });
    return new Response(upstream.body, {
      status: upstream.status,
      headers: {
        "content-type": "text/event-stream; charset=utf-8",
        "cache-control": "no-cache, no-transform",
        connection: "keep-alive",
        "x-accel-buffering": "no",
      },
    });
  } catch (e) {
    const msg = `data: ${JSON.stringify({ type: "delta", text: `API unavailable (${(e as Error).message}).` })}\n\n`;
    const done = `data: ${JSON.stringify({ type: "done", sources: [], mode: "fallback" })}\n\n`;
    return new Response(msg + done, {
      status: 200,
      headers: { "content-type": "text/event-stream; charset=utf-8" },
    });
  }
}
