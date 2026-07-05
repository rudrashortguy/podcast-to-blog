import tempfile
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import feedparser

app = FastAPI(title="podcast-to-blog")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


class ConvertRequest(BaseModel):
    rss_url: str

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2"


async def download_audio(url: str) -> bytes:
    async with httpx.AsyncClient(follow_redirects=True) as client:
        resp = await client.get(url, timeout=300)
        resp.raise_for_status()
        return resp.content


def transcribe_with_ollama(audio_text_hint: str) -> str:
    """Placeholder: real Whisper integration requires local ffmpeg+whisper.
    Returns a hint so the pipeline works end-to-end for testing."""
    return f"[Transcript would be generated from audio by Whisper. Raw hint: {audio_text_hint[:200]}]"


def generate_blog_post(transcript: str) -> str:
    import json
    prompt = f"Convert this podcast transcript into a well-structured blog post with headings, key takeaways, and a conclusion.\n\nTranscript:\n{transcript}"
    try:
        import httpx as _httpx
        resp = _httpx.post(OLLAMA_URL, json={"model": MODEL, "prompt": prompt, "stream": False}, timeout=120)
        resp.raise_for_status()
        return resp.json()["response"]
    except Exception as e:
        return f"Blog post generation failed (Ollama not running?): {e}"


@app.get("/health")
async def health():
    return {"status": "ok", "project": "podcast-to-blog"}


@app.post("/api/convert")
async def convert(req: ConvertRequest):
    rss_url = req.rss_url
    try:
        feed = feedparser.parse(rss_url)
    except Exception as e:
        raise HTTPException(400, f"Failed to parse RSS feed: {e}")

    if not feed.entries:
        raise HTTPException(400, "No entries found in RSS feed")

    latest = feed.entries[0]
    title = latest.get("title", "Untitled Episode")
    audio_url = None
    for link in latest.get("links", []):
        if link.get("type", "").startswith("audio/"):
            audio_url = link["href"]
            break
    if not audio_url:
        for encl in latest.get("enclosures", []):
            if encl.get("type", "").startswith("audio/"):
                audio_url = encl["href"]
                break
    if not audio_url:
        raise HTTPException(400, "No audio enclosure found in latest episode")

    audio_bytes = await download_audio(audio_url)
    transcript = transcribe_with_ollama(f"Episode: {title}, length: {len(audio_bytes)} bytes")
    blog = generate_blog_post(transcript)

    return {
        "episode_title": title,
        "audio_url": audio_url,
        "transcript": transcript,
        "blog_post": blog,
    }
