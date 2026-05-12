import json
import os
import subprocess
import sys

OUTPUT_DIR = "raw_conversations"
FETCH_LIST_SCRIPT = "./chatgpt_conversations.sh"
FETCH_CONV_SCRIPT = "./chatgpt_single_conversation.sh"
PAGE_SIZE = 100

# Sanity check: make sure the user has actually created the auth scripts from the templates
for script in (FETCH_LIST_SCRIPT, FETCH_CONV_SCRIPT):
    if not os.path.exists(script):
        sys.exit(
            f"\nERROR: '{script}' not found.\n\n"
            f"Did you forget Step 0 in the README? Run:\n"
            f"  cp chatgpt_conversations.sh.template chatgpt_conversations.sh\n"
            f"  cp chatgpt_single_conversation.sh.template chatgpt_single_conversation.sh\n\n"
            f"Then fill them in with your captured cURL commands (README Step 1).\n"
        )

# Sanity check: make sure they actually edited the script (not left it as the template comments)
with open(FETCH_LIST_SCRIPT, "r") as f:
    if "TEMPLATE" in f.read()[:200]:
        sys.exit(
            f"\nERROR: '{FETCH_LIST_SCRIPT}' still contains template placeholder text.\n"
            f"You need to paste your captured cURL command into it (README Step 1A).\n"
        )

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Paginate through ALL conversations
all_items = []
offset = 0
while True:
    print(f"Fetching conversation list: offset={offset} ...")
    result = subprocess.run(
        ["bash", FETCH_LIST_SCRIPT, str(offset)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Failed to fetch list at offset {offset}: {result.stderr.strip()}")
        sys.exit(1)

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        print(f"Bad JSON response at offset {offset}. Response was:\n{result.stdout[:1000]}")
        sys.exit(1)

    items = data.get("items", [])
    if not items and offset == 0:
        # First call returned 0 items — show the raw response so the user can diagnose
        # (typically expired auth, or limit too high)
        print(f"  No conversations returned. Raw response (first 1000 chars):")
        print(f"  {result.stdout[:1000]}")
    all_items.extend(items)
    print(f"  Got {len(items)} conversations (total so far: {len(all_items)})")

    if len(items) < PAGE_SIZE:
        break  # Last page
    offset += PAGE_SIZE

print(f"\nTotal conversations found: {len(all_items)}")

# Download each conversation, skipping ones already saved
for i, item in enumerate(all_items, start=1):
    conv_id = item["id"]
    title = item.get("title", "")
    out_path = os.path.join(OUTPUT_DIR, f"{conv_id}.json")

    if os.path.exists(out_path):
        print(f"[{i}/{len(all_items)}] Skipping (already downloaded): {title}")
        continue

    print(f"[{i}/{len(all_items)}] Downloading: {title}")
    with open(out_path, "w", encoding="utf-8") as out_file:
        result = subprocess.run(
            ["bash", FETCH_CONV_SCRIPT, conv_id],
            stdout=out_file,
            stderr=subprocess.PIPE,
            text=True,
        )

    if result.returncode != 0:
        print(f"  Failed: {conv_id} — {result.stderr.strip()}")

print("\nDone.")
