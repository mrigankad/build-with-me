# Day 8 · Echo gets eyes
**Concept:** multimodal input (images in the same messages list as text)

Show Echo a screenshot, photo, receipt or chart and ask about it.

```bash
# needs a model that can see images; set VISION_MODEL in .env
uv run 07-vision/echo.py 07-vision/receipt.png "Turn this receipt into a table"
uv run 07-vision/echo.py 07-vision/receipt.png "What's the customer's phone number?"
```
The second question is a trap: there is no phone number, and Echo should say so.

**Try this:** screenshot an error message on your screen and ask Echo to explain it.
