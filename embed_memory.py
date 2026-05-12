import json
import os
import sys

INPUT_FILE = "chatgpt_memory.jsonl"
OUTPUT_FILE = "chatgpt_memory_embedded.jsonl"

# Sanity checks before doing any work
if not os.path.exists(INPUT_FILE):
    sys.exit(
        f"\nERROR: '{INPUT_FILE}' not found.\n"
        f"Run transform_to_jsonl.py first (Step 3 in the README).\n"
    )

if not os.environ.get("OPENAI_API_KEY"):
    sys.exit(
        "\nERROR: OPENAI_API_KEY environment variable is not set.\n\n"
        "Set it before running this script:\n"
        '  export OPENAI_API_KEY="sk-..."\n\n'
        "Get an API key at: https://platform.openai.com/api-keys\n"
    )

try:
    from openai import OpenAI
except ImportError:
    sys.exit(
        "\nERROR: The 'openai' Python package is not installed.\n\n"
        "Install it with:\n"
        "  pip install openai\n"
    )

client = OpenAI()

print(f"Embedding chunks from {INPUT_FILE} → {OUTPUT_FILE}")
count = 0
with open(INPUT_FILE, "r") as infile, open(OUTPUT_FILE, "w") as outfile:
    for line in infile:
        item = json.loads(line)

        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=item["text"]
        )

        item["embedding"] = response.data[0].embedding
        outfile.write(json.dumps(item) + "\n")
        count += 1
        if count % 50 == 0:
            print(f"  Embedded {count} chunks...")

print(f"Done. Embedded {count} chunks → {OUTPUT_FILE}")
