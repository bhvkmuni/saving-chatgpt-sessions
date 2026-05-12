import json
import os

INPUT_DIR = "raw_conversations"
OUTPUT_FILE = "chatgpt_memory.jsonl"


def extract_messages(conv_json):
    mapping = conv_json.get("mapping", {})
    messages = []

    for node in mapping.values():
        msg = node.get("message")
        if not msg:
            continue

        role = msg.get("author", {}).get("role")
        content = msg.get("content", {}).get("parts", [])

        if not content or not isinstance(content, list):
            continue

        text = " ".join([c for c in content if isinstance(c, str)]).strip()

        if not text:
            continue

        messages.append({
            "role": role,
            "text": text,
            "create_time": msg.get("create_time")
        })

    # sort by time
    messages = sorted(messages, key=lambda x: x["create_time"] or 0)
    return messages


if not os.path.isdir(INPUT_DIR):
    raise SystemExit(
        f"Folder '{INPUT_DIR}' not found. "
        f"Run download_all_conversations.py first (Step 2 in the README)."
    )

with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
    pair_count = 0
    for filename in os.listdir(INPUT_DIR):
        # Skip non-JSON files (e.g. .DS_Store on macOS)
        if not filename.endswith(".json"):
            continue

        path = os.path.join(INPUT_DIR, filename)

        try:
            with open(path, "r", encoding="utf-8") as f:
                conv = json.load(f)
        except json.JSONDecodeError:
            print(f"Skipping (invalid JSON): {filename}")
            continue

        conv_id = filename.replace(".json", "")
        title = conv.get("title", "")

        messages = extract_messages(conv)

        # pair user + assistant
        for i in range(len(messages) - 1):
            if messages[i]["role"] == "user" and messages[i+1]["role"] == "assistant":
                chunk = {
                    "text": f"User: {messages[i]['text']}\nAssistant: {messages[i+1]['text']}",
                    "metadata": {
                        "conversation_id": conv_id,
                        "title": title,
                        "timestamp": messages[i]["create_time"]
                    }
                }
                out.write(json.dumps(chunk) + "\n")
                pair_count += 1

print(f"Done. Wrote {pair_count} Q&A pairs to: {OUTPUT_FILE}")