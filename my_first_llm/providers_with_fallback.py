def chat_with_fallback(messages: list, preference=("openai", "anthropic", "groq")):
    last_error = None
    for provider in preference:
        try:
            return chat(provider, messages)
        except Exception as e:
            print(f"  [{provider}] failed: {e} — trying next")
            last_error = e
    raise RuntimeError(f"All providers failed. Last error: {last_error}")


# In production: instrument this with a circuit breaker so you stop calling
# a degraded provider for ~30s after N consecutive failures. Libraries like
# pybreaker or tenacity handle this cleanly.
