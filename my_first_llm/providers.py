"""
Multi-provider LLM abstraction. Swap providers with one argument.
Usage: python providers.py
"""

import os
from dataclasses import dataclass
from openai import OpenAI
import anthropic
import google.genai as genai


@dataclass
class LLMResponse:
    content: str
    model: str
    input_tokens: int
    output_tokens: int


def chat_openai(messages: list, model="gpt-4o-mini", temperature=0.7) -> LLMResponse:
    client = OpenAI()
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    return LLMResponse(
        content=response.choices[0].message.content,
        model=model,
        input_tokens=response.usage.prompt_tokens,
        output_tokens=response.usage.completion_tokens,
    )


def chat_anthropic(
    messages: list, model="claude-sonnet-4-6", temperature=0.7
) -> LLMResponse:
    client = anthropic.Anthropic()
    # Anthropic separates system message from the conversation
    system = next((m["content"] for m in messages if m["role"] == "system"), "")
    user_messages = [m for m in messages if m["role"] != "system"]

    response = client.messages.create(
        model=model,
        max_tokens=1024,
        system=system,
        messages=user_messages,
        temperature=temperature,
    )
    return LLMResponse(
        content=response.content[0].text,
        model=model,
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
    )


def chat_google(
    messages: list, model="gemini-2.5-flash", temperature=0.7
) -> LLMResponse:
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    gmodel = genai.GenerativeModel(model)

    # Convert messages to Gemini format
    prompt = "\n".join(f"{m['role']}: {m['content']}" for m in messages)
    response = gmodel.generate_content(
        prompt, generation_config={"temperature": temperature}
    )

    return LLMResponse(
        content=response.text,
        model=model,
        input_tokens=response.usage_metadata.prompt_token_count,
        output_tokens=response.usage_metadata.candidates_token_count,
    )


def chat_groq(
    messages: list, model="llama-3.3-70b-versatile", temperature=0.7
) -> LLMResponse:
    # OpenAI-compatible — same SDK, different base_url.
    client = OpenAI(
        base_url="https://api.groq.com/openai/v1", api_key=os.getenv("GROQ_API_KEY")
    )
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    return LLMResponse(
        content=response.choices[0].message.content,
        model=model,
        input_tokens=response.usage.prompt_tokens,
        output_tokens=response.usage.completion_tokens,
    )


def chat_ollama(
    messages: list,
    model="llama3.1",
    temperature=0.7,
    base_url="http://localhost:11434/v1",
) -> LLMResponse:
    # Ollama also ships an OpenAI-compatible endpoint — no key needed for local.
    client = OpenAI(base_url=base_url, api_key="ollama-local")
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    # Ollama reports usage only in newer versions; fall back to 0 if missing.
    usage = getattr(response, "usage", None)
    return LLMResponse(
        content=response.choices[0].message.content,
        model=model,
        input_tokens=getattr(usage, "prompt_tokens", 0) or 0,
        output_tokens=getattr(usage, "completion_tokens", 0) or 0,
    )


# Universal function — just change the provider name
def chat(provider: str, messages: list, **kwargs) -> LLMResponse:
    providers = {
        "openai": chat_openai,
        "anthropic": chat_anthropic,
        "google": chat_google,
        "groq": chat_groq,
        "ollama": chat_ollama,
    }
    if provider not in providers:
        raise ValueError(
            f"Unknown provider: {provider}. Choose from: {list(providers.keys())}"
        )
    return providers[provider](messages, **kwargs)


# --- Try it ---
if __name__ == "__main__":
    messages = [
        {"role": "system", "content": "You are a helpful assistant. Be concise."},
        {"role": "user", "content": "What is Python in one sentence?"},
    ]

    # Switch provider by changing this one string:
    for provider in ("openai", "anthropic", "google", "groq", "ollama"):
        try:
            result = chat(provider, messages)
            print(f"[{result.model}] {result.content}")
            print(f"  Tokens: {result.input_tokens} in / {result.output_tokens} out\n")
        except Exception as e:
            print(f"[{provider}] skipped: {e}\n")
