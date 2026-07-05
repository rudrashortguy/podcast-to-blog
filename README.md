# Podcast to Blog

Converts podcast RSS feeds into blog posts by fetching the latest episode audio, transcribing it, and generating a written article.

## How It Works

1. **RSS Fetch** — `feedparser` reads the RSS feed, finds the latest entry with an audio enclosure.
2. **Audio Download** — `httpx` streams the audio file (supports redirects, 5 min timeout).
3. **Transcription** — By default uses a placeholder. For real transcription, integrate [Whisper](https://github.com/openai/whisper):
   ```bash
   pip install openai-whisper
   ffmpeg -i episode.mp3 episode.wav  # Whisper works best with 16kHz WAV
   whisper episode.wav --model small
   ```
4. **Blog Generation** — The transcript is sent to Ollama (`llama3.2`) with a prompt to convert it into a structured blog post.

## API

### `POST /api/convert`
Body: `{"rss_url": "https://example.com/feed.xml"}`
Returns:
```json
{
  "episode_title": "...",
  "audio_url": "...",
  "transcript": "...",
  "blog_post": "..."
}
```

## ffmpeg / Whisper Setup

```bash
# macOS
brew install ffmpeg
pip install openai-whisper

# Then modify main.py to call whisper instead of the placeholder
```

## Run

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8003
```
