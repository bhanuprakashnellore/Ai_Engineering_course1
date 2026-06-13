from openai import OpenAI

# Automatically reads OPENAI_API_KEY from environment
client = OpenAI()

response = client.chat.completions.create(
    model="gpt-4o-mini",  # Cheapest model, great for learning ($0.15/1M input tokens)
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Explain what an API is in one sentence."},
    ],
    temperature=0.7,
    max_tokens=100,  # Limit response length to control costs
)

# Print the AI's response
print(response.choices[0].message.content)

# Print token usage (important for cost tracking)
print(f"\nTokens used: {response.usage.total_tokens}")
print(f"  Input:  {response.usage.prompt_tokens}")
print(f"  Output: {response.usage.completion_tokens}")
