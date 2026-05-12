import json
from openai import OpenAI

client = OpenAI()

INPUT_FILE = "chatgpt_memory.jsonl"
OUTPUT_FILE = "chatgpt_memory_embedded.jsonl"

with open(INPUT_FILE, "r") as infile, open(OUTPUT_FILE, "w") as outfile:
    for line in infile:
        item = json.loads(line)

        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=item["text"]
        )

        item["embedding"] = response.data[0].embedding
        outfile.write(json.dumps(item) + "\n")

print("Done embedding.")