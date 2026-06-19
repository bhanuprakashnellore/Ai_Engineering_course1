"""
Streaming demo — words appear one by one like ChatGPT.
Run: python stream_demo.py
"""

from openai import OpenAI

client = OpenAI()

stream = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Explain how WiFi works in 3 sentences."}],
    stream=True,  # This is the magic flag
)

print("AI: ", end="")
for chunk in stream:
    content = chunk.choices[0].delta.content
    if content:  # content is None for some chunks (important!)
        print(content, end="", flush=True)
print()  # Newline at end
