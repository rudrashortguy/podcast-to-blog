import pytest
from httpx import AsyncClient, ASGITransport
import sys
sys.path.insert(0, "backend")
from main import app, generate_blog_post, transcribe_with_ollama


@pytest.mark.asyncio
async def test_health():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_transcribe_placeholder():
    result = transcribe_with_ollama("Hello world")
    assert "Transcript" in result
    assert "Hello world" in result


def test_generate_blog_fallback_no_ollama():
    result = generate_blog_post("Short transcript content")
    assert result is not None
    assert len(result) > 0


@pytest.mark.asyncio
async def test_convert_invalid_rss():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.post("/api/convert", json={"rss_url": "not-a-url"})
    assert r.status_code == 400
