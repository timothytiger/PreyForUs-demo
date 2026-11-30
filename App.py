import os
import anthropic
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

if not ANTHROPIC_API_KEY:
    raise ValueError("ANTHROPIC_API_KEY not found. Please set it in your .env file.")

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def get_text_from_response(resp):
    """Safely extract all text from a Claude response.

    Claude can return multiple content blocks, e.g. text, tool_use,
    thinking, etc. Only text blocks have a .text attribute, so we
    need to filter for those instead of assuming content[0].text.
    """
    texts = []
    content = getattr(resp, "content", None) or []

    for block in content:
        # SDK object style: block.type == "text" and block.text exists
        if getattr(block, "type", None) == "text":
            texts.append(getattr(block, "text", "") or "")
        # Dict style (just in case): {"type": "text", "text": "..."}
        elif isinstance(block, dict) and block.get("type") == "text":
            texts.append(block.get("text", "") or "")

    return "".join(texts)


def ask_anna(prompt):
    try:
        resp = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            system="You are Anna, a friendly and thoughtful assistant.",
            messages=[
                {"role": "user", "content": prompt}
            ],
        )

        reply = get_text_from_response(resp)

        if not reply.strip():
            # Helpful fallback if Claude returned no text
            # e.g. it returned only a tool_use / thinking block
            stop_reason = getattr(resp, "stop_reason", "unknown")
            content_types = [
                getattr(b, "type", type(b).__name__)
                for b in (getattr(resp, "content", None) or [])
            ]
            print(f"Anna returned no text (stop_reason={stop_reason}, blocks={content_types})")
            return

        print(f"Anna: {reply}")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    print("Anna is ready. Type 'exit' to quit.")
    while True:
        prompt = input("You: ").strip()

        if prompt.lower() in ("exit", "quit"):
            print("Anna: Goodbye!")
            break

        if not prompt:
            continue

        ask_anna(prompt)
