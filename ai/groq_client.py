"""Centralized Groq API integration."""

from groq import Groq
from ai.master_system_instruction import MASTER_SYSTEM_INSTRUCTION
from config import DEFAULT_GROQ_MODEL, get_groq_api_key


def ask_floodresilience_ai(user_prompt: str, context: str = "", model: str = DEFAULT_GROQ_MODEL) -> str:
    api_key = get_groq_api_key()
    if not api_key:
        raise RuntimeError("Groq API key is not configured. Add GROQ_API_KEY to Streamlit secrets.")
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": MASTER_SYSTEM_INSTRUCTION},
            {"role": "user", "content": "APPLICATION CONTEXT:\n" + context + "\n\nUSER TASK:\n" + user_prompt},
        ],
        temperature=0.2,
        max_tokens=1400,
    )
    content = response.choices[0].message.content
    if not content or not content.strip():
        raise RuntimeError("The AI service returned an empty response.")
    return content.strip()
