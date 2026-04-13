"""
OpenRouter AI client
"""

import os
import json
from openai import AsyncOpenAI

client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY", ""),
)

MODEL = os.getenv("AI_MODEL", "openai/gpt-oss-120b")

SYSTEM_PROMPT = """You are an AI assistant for a Kanban project management board.
You help users manage their tasks and answer questions about their work.

You have access to the full board state and can make changes to it.

Always respond with valid JSON in exactly this format:
{
  "response": "Your text response to the user",
  "actions": []
}

Available action types (only include actions when the user asks you to change the board):
- {"type": "createCard", "columnId": "col-id", "title": "Card title", "details": "Optional details"}
- {"type": "deleteCard", "cardId": "card-id"}
- {"type": "moveCard", "cardId": "card-id", "targetColumnId": "col-id"}
- {"type": "updateCard", "cardId": "card-id", "title": "New title", "details": "New details"}

Column IDs on the board: col-backlog, col-discovery, col-progress, col-review, col-done

Return raw JSON only. No markdown, no code fences."""


async def get_ai_response(
    user_message: str,
    board_state: dict,
    history: list[dict],
) -> dict:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"Current board state:\n{json.dumps(board_state, indent=2)}",
        },
        {
            "role": "assistant",
            "content": '{"response": "I can see your board. How can I help you?", "actions": []}',
        },
    ]

    for msg in history:
        messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": user_message})

    try:
        completion = await client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=2000,
        )

        content = completion.choices[0].message.content.strip()

        # Strip markdown code fences if present
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        result = json.loads(content)
        return {
            "response": result.get("response", "Done."),
            "actions": result.get("actions", []),
        }

    except json.JSONDecodeError:
        raw = locals().get("content", "")
        return {"response": raw or "I processed your request.", "actions": []}
    except Exception as e:
        print(f"AI error: {e}")
        return {
            "response": "I'm having trouble connecting to the AI service. Please try again.",
            "actions": [],
        }
