import os

import openai

openai.api_key = os.getenv("OPENAI_API_KEY", "")


def generate_response(prompt: str) -> str:
    if not openai.api_key:
        return "AI is not configured. Please set OPENAI_API_KEY."

    messages = [
        {"role": "system", "content": "You are a helpful voice assistant. Keep responses concise and conversational."},
        {"role": "user", "content": prompt},
    ]

    try:
        completion = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=150,
            temperature=0.7,
        )
        return completion.choices[0].message.content.strip()
    except Exception:
        return "I am sorry, I could not generate a response right now."
