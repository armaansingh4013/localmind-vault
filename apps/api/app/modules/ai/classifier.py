from app.modules.ai.ollama_client import ask_ollama_json


def classify_message(text: str) -> dict:
    prompt = f"""
You are an AI intent classifier.

Classify the user message into ONE type only.

Allowed types:
- memory
- vault
- task
- ignore

Rules:
- vault:
  passwords, usernames, API keys, credentials, secrets

- memory:
  experiences, notes, learnings, project updates,
  events, debugging, thoughts, information to remember

- task:
  reminders, todos, future actions

- ignore:
  greetings, random chatter, meaningless text

Return ONLY valid JSON:

{{
  "type": "memory"
}}

Message:
{text}
"""

    result = ask_ollama_json(prompt)

    return result