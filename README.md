# Saving ChatGPT Sessions

A simple toolkit to **back up every ChatGPT conversation you've ever had** to your local computer, then transform them into a searchable knowledge base.

## What this does

1. **Downloads** all your ChatGPT conversations from chatgpt.com (paginated, no 500-cap)
2. **Cleans** them into a structured Q&A format (JSONL)
3. **(Optional)** Adds AI embeddings so you can search them by meaning

## What you get

```
raw_conversations/         ← One JSON file per conversation (full history)
chatgpt_memory.jsonl       ← One line per Q&A pair (clean, searchable)
chatgpt_memory_embedded.jsonl  ← Same as above, with AI embeddings (optional)
```

---

## Prerequisites

- macOS or Linux (Windows works via WSL)
- Python 3.8+
- A ChatGPT account (Free, Plus, Team, or Enterprise — all work)
- Google Chrome (or any Chromium-based browser with DevTools)

---

## Setup

### 1. Clone the repo

```bash
git clone <this-repo-url>
cd "Saving ChatGPT Sessions_ND"
```

### 2. (Optional) Install Python dependency for embeddings step

Only needed if you want Step 5 (semantic search embeddings):

```bash
pip install openai
```

---

## Step 1: Capture your ChatGPT auth credentials

The scripts call ChatGPT's private API the same way your browser does. You need to copy two requests from your browser's DevTools.

### A) Capture the "list conversations" request

1. Open **chatgpt.com** in Chrome and log in
2. Open DevTools: `Cmd + Option + I` (Mac) or `Ctrl + Shift + I` (Win/Linux)
3. Click the **Network** tab
4. Check the **Preserve log** checkbox
5. In the filter box, type `conversations`
6. Refresh the page or click any conversation
7. Find a request to `backend-api/conversations?offset=0&limit=...`
8. **Right-click → Copy → Copy as cURL (bash)**

Open `chatgpt_conversations.sh` in a text editor and **replace its contents** with what you copied. Then make these two edits to the very first line:

- Change `offset=0` → `offset=${1:-0}`
- Change `limit=28` (or whatever number is there) → `limit=100`
- Wrap the URL in double quotes `"..."` instead of single quotes `'...'`

The first line should end up looking like:

```bash
curl "https://chatgpt.com/backend-api/conversations?offset=${1:-0}&limit=100&order=updated&is_archived=false&is_starred=false" \
```

> ⚠️ The max page size accepted by ChatGPT is **100**. Anything higher returns an error.

### B) Capture the "single conversation" request

1. Still in the Network tab, clear the filter
2. Type `backend-api/conversation/` (no trailing "s")
3. Click any conversation in the ChatGPT sidebar
4. Find a request to `backend-api/conversation/<some-id>`
5. **Right-click → Copy → Copy as cURL (bash)**

Open `chatgpt_single_conversation.sh`, replace its contents, then make these edits:

- In the URL, replace the conversation ID with `$1` and wrap in double quotes:
  ```bash
  curl "https://chatgpt.com/backend-api/conversation/$1" \
  ```
- Find the `x-openai-target-path` header near the bottom and do the same:
  ```bash
  -H "x-openai-target-path: /backend-api/conversation/$1" \
  ```

> 💡 **Auth tokens expire after ~24 hours.** If you get auth errors later, just repeat this step to grab fresh credentials.

---

## Step 2: Download all your conversations

```bash
python3 download_all_conversations.py
```

You'll see output like:

```
Fetching conversation list: offset=0 ...
  Got 100 conversations (total so far: 100)
Fetching conversation list: offset=100 ...
  Got 100 conversations (total so far: 200)
Fetching conversation list: offset=200 ...
  Got 47 conversations (total so far: 247)

Total conversations found: 247
[1/247] Downloading: Power BI Dashboard...
[2/247] Downloading: SQL Snowflake query...
...
Done.
```

The script:
- Pages through your entire conversation history automatically
- Saves each conversation as a JSON file in `raw_conversations/`
- **Skips conversations already downloaded** — safe to re-run anytime

---

## Step 3: Transform to clean Q&A format

```bash
python3 transform_to_jsonl.py
```

This produces `chatgpt_memory.jsonl` — one line per user/assistant Q&A pair:

```json
{"text": "User: How do I write a SQL JOIN?\nAssistant: A SQL JOIN combines rows...", "metadata": {"conversation_id": "abc-123", "title": "SQL Help", "timestamp": 1739123456}}
```

Perfect for feeding into other tools, full-text search, or LLMs.

---

## Step 4 (Optional): Add embeddings for semantic search

If you want to search your conversations **by meaning** (not just keywords):

1. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY="sk-..."
   ```
2. Run:
   ```bash
   python3 embed_memory.py
   ```

This creates `chatgpt_memory_embedded.jsonl` with a vector embedding attached to each Q&A pair. You can load this into a vector database (Pinecone, Weaviate, Chroma, etc.) for semantic search.

> 💰 Cost: ~$0.02 per 1,000 conversation chunks (using `text-embedding-3-small`).

---

## File overview

| File | Purpose |
|---|---|
| `chatgpt_conversations.sh` | cURL request to list your conversations (you fill in auth) |
| `chatgpt_single_conversation.sh` | cURL request to download one conversation (you fill in auth) |
| `download_all_conversations.py` | Orchestrates the full download with pagination |
| `transform_to_jsonl.py` | Cleans raw JSON into Q&A pairs |
| `embed_memory.py` | Adds OpenAI embeddings for semantic search |
| `raw_conversations/` | Raw downloaded conversations (one JSON per chat) |
| `chatgpt_memory.jsonl` | Cleaned Q&A output |
| `chatgpt_memory_embedded.jsonl` | Cleaned output with embeddings |

---

## Troubleshooting

**"Got 0 conversations"**
The script will print the raw API response. Common causes:
- `"Input should be less than or equal to 100"` → your `limit=` is too high in the shell script. Set it to 100.
- `"Unauthorized"` or similar → your auth token expired. Re-capture both cURL commands (see Step 1).

**"Failed to fetch list"**
Same as above — usually expired auth. Re-capture the cURL commands.

**Some conversations fail to download**
The script keeps going and just prints a warning. Re-run it later — it skips files already downloaded.

---

## Security note

Your `chatgpt_conversations.sh` and `chatgpt_single_conversation.sh` files contain **session tokens that grant access to your ChatGPT account**. Treat them like passwords:

- ❌ Don't commit them to a public Git repo
- ❌ Don't share them with anyone
- ✅ Add them to `.gitignore` before pushing

Recommended `.gitignore`:

```
chatgpt_conversations.sh
chatgpt_single_conversation.sh
raw_conversations/
chatgpt_memory.jsonl
chatgpt_memory_embedded.jsonl
conversations*.json
.DS_Store
```

---

## License

MIT — do what you want with it.
