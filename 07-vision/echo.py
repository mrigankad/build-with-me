"""Build with Me 07: Echo gets eyes.

Concepts: multimodal input. An image goes into the same messages list as text,
as a data URL. Ask questions about screenshots, photos, receipts and charts.
Needs a vision model: set VISION_MODEL in .env (falls back to MODEL).
Run: uv run 07-vision/echo.py 07-vision/receipt.png "Turn this receipt into a table"
"""
import base64, mimetypes, os, sys
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("VISION_MODEL") or os.getenv("MODEL")


def as_data_url(path: str) -> str:
    """Images travel as text: base64 inside a data URL."""
    mime = mimetypes.guess_type(path)[0] or "image/png"
    data = base64.b64encode(open(path, "rb").read()).decode()
    return f"data:{mime};base64,{data}"


def look(image: str, question: str) -> str:
    url = image if image.startswith("http") else as_data_url(image)
    reply = client.chat.completions.create(model=MODEL, messages=[
        {"role": "system", "content": "You are Echo. Describe only what you can actually see. "
                                      "If something is unreadable, say so instead of guessing."},
        {"role": "user", "content": [                  # one message, two parts: text + image
            {"type": "text", "text": question},
            {"type": "image_url", "image_url": {"url": url}},
        ]},
    ])
    return reply.choices[0].message.content


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit('usage: uv run 07-vision/echo.py <image path or URL> "your question"')
    print("Echo:", look(sys.argv[1], " ".join(sys.argv[2:])))
