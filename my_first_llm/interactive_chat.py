"""
Interactive CLI Chat App with OpenAI
Run: python interactive_chat.py
Type 'quit' to exit, 'clear' to reset conversation
"""

from openai import OpenAI

client = OpenAI()  # Reads OPENAI_API_KEY from env


def chat():
    system_prompt = "You are a helpful AI assistant. Be concise and practical."
    messages = [{"role": "system", "content": system_prompt}]

    print("🤖 AI Chat (type 'quit' to exit, 'clear' to reset)")
    print("-" * 50)

    while True:
        # Get user input
        user_input = input("\nYou: ").strip()

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("Goodbye!")
            break
        if user_input.lower() == "clear":
            messages = [{"role": "system", "content": system_prompt}]
            print("🔄 Conversation cleared.")
            continue

        # Add user message to history
        messages.append({"role": "user", "content": user_input})

        try:
            # Call the API with full conversation history
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.7,
                max_tokens=500,
            )

            assistant_message = response.choices[0].message.content

            # Add assistant response to history (this is how the AI "remembers")
            messages.append({"role": "assistant", "content": assistant_message})

            print(f"\n🤖 AI: {assistant_message}")
            print(f"   [tokens: {response.usage.total_tokens}]")

        except Exception as e:
            print(f"\n❌ Error: {e}")
            # Remove the failed user message so history stays clean
            messages.pop()


if __name__ == "__main__":
    chat()
