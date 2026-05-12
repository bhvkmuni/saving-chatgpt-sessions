# Saving ChatGPT Sessions

A simple toolkit to **back up every ChatGPT conversation you've ever had** to your local computer as raw JSON, then optionally transform them into a searchable knowledge base.

## What this does

1. **Downloads** every one of your ChatGPT conversations from chatgpt.com (paginated — gets *all* of them, not just the last 500)
2. **Cleans** them into a structured Q&A format (JSONL) — optional
3. **Embeds** them for semantic search — optional

## What you'll end up with

```
raw_conversations/             ← One JSON file per conversation (full history)
chatgpt_memory.jsonl           ← One line per Q&A pair (clean, searchable)
chatgpt_memory_embedded.jsonl  ← Same, with AI embeddings (optional)
```

---

## Prerequisites

You need four things. **If you're not technical, don't worry — each one takes a minute to set up:**

| What you need | How to check | If you don't have it |
|---|---|---|
| **A Terminal** | On Mac: press `Cmd + Space`, type "Terminal", press Enter. On Windows: install WSL ([guide](https://learn.microsoft.com/en-us/windows/wsl/install)). | — |
| **Python 3.8+** | In Terminal, type `python3 --version`. You should see something like `Python 3.11.x`. | Mac: install [Homebrew](https://brew.sh) then run `brew install python3`. Or download from [python.org](https://www.python.org/downloads/). |
| **Git** | In Terminal, type `git --version`. | Mac: install [Homebrew](https://brew.sh) then `brew install git`. Or [download here](https://git-scm.com/downloads). |
| **A text editor** | Anything will do. We recommend [VS Code](https://code.visualstudio.com/) (free) because it shows colors and won't mess up your file. | TextEdit (Mac built-in) works but use **Format → Make Plain Text** first or it'll save funky characters. |

Other requirements:
- A ChatGPT account (Free, Plus, Team, or Enterprise — all work)
- Google Chrome, Edge, or Firefox (any browser with DevTools)

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/bhvkmuni/saving-chatgpt-sessions.git
cd saving-chatgpt-sessions
```

### 2. Create your auth script files from the templates

The repo ships with template placeholders (because the real files contain your private auth tokens — they're gitignored). Create the real files:

```bash
cp chatgpt_conversations.sh.template chatgpt_conversations.sh
cp chatgpt_single_conversation.sh.template chatgpt_single_conversation.sh
```

You'll fill these in during Step 1 below.

### 3. (Optional) Install Python dependency for embeddings

Only needed if you want the optional Step 5 (semantic search embeddings):

```bash
pip install openai
```

---

## Step 1: Capture your ChatGPT auth credentials

The scripts call ChatGPT's private API the same way your browser does. You need to capture two requests from your browser's DevTools — the toolkit will reuse those credentials.

### 1A) Capture the "list conversations" request

1. Open **chatgpt.com** in your browser and make sure you're logged in
2. Open DevTools:
   - **Chrome / Edge:** `Cmd + Option + I` (Mac) or `Ctrl + Shift + I` (Windows/Linux)
   - **Firefox:** same shortcuts
   - **Safari:** Enable "Show Develop menu" in Preferences → Advanced first, then `Cmd + Option + I`
3. Click the **Network** tab
4. Check the **Preserve log** checkbox (top of the panel)
5. In the filter box, type `conversations`
6. **Refresh the page** (Cmd/Ctrl + R) — this forces the request to fire
7. You'll see a request like `conversations?offset=0&limit=28&order=updated&...` — click it
8. **Right-click the request → Copy → Copy as cURL**
   - In Chrome/Edge: pick `Copy as cURL (bash)`
   - In Firefox: just `Copy → cURL`
   - In Safari: `Copy as cURL`

Open the file `chatgpt_conversations.sh` in any text editor and **replace its entire contents** with what you copied. Then make these three small edits to the first line (the `curl ...` line):

- Change `offset=0` → `offset=${1:-0}`
- Change `limit=28` (or whatever number is there) → `limit=100`
- Wrap the URL in double quotes `"..."` instead of single quotes `'...'`

The first line should end up looking exactly like this:

```bash
curl "https://chatgpt.com/backend-api/conversations?offset=${1:-0}&limit=100&order=updated&is_archived=false&is_starred=false" \
```

> ⚠️ **Max page size is 100.** ChatGPT's API will reject anything higher with `"Input should be less than or equal to 100"`.

### 1B) Capture the "single conversation" request

1. Still in the Network tab, **clear the filter** and type `backend-api/conversation/` (note: no trailing "s")
2. In the ChatGPT sidebar, **click on any conversation** (preferably a different one than you're currently viewing — that forces a new request)
3. You'll see a request like `conversation/abc123-def456-...` — click it
4. **Right-click → Copy → Copy as cURL** (same as before)

Open `chatgpt_single_conversation.sh`, replace its entire contents, then make these two edits:

- In the URL, replace the long conversation ID with `$1` and switch single quotes to double quotes:
  ```bash
  curl "https://chatgpt.com/backend-api/conversation/$1" \
  ```
- Scroll down to find the `x-openai-target-path` header (near the bottom) and do the same — replace the ID with `$1`, switch to double quotes:
  ```bash
  -H "x-openai-target-path: /backend-api/conversation/$1" \
  ```

> 💡 **The `referer` header keeps its hardcoded ID — that's fine, leave it alone.** Only the URL and `x-openai-target-path` need to be parameterized.

> 🔐 **Auth tokens expire after ~24 hours.** If you get auth errors when re-running later, just repeat Step 1 to grab fresh credentials.

---

### 1C) Sanity check — does your auth actually work?

Before kicking off the full download, test that your `chatgpt_conversations.sh` is set up correctly:

```bash
bash chatgpt_conversations.sh | head -c 200
```

✅ **Good response** — you'll see something like:
```
{"items":[{"id":"abc-123","title":"My first chat",...
```

❌ **Bad responses** and what they mean:
- `{"detail":"Unauthorized"}` → token expired. Re-do Step 1A.
- `{"detail":[{"type":"less_than_equal",...,"le":100}]}` → your `limit=` is higher than 100. Fix it in `chatgpt_conversations.sh`.
- Empty output or HTML → headers got mangled. Re-paste the cURL command from your browser.

Only proceed to Step 2 once you see real JSON with `"items":[...]`.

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
- Pages through your **entire** conversation history (no 500-cap)
- Saves each conversation as a JSON file in `raw_conversations/`
- **Skips conversations already downloaded** — safe to re-run anytime if interrupted

> 💡 If you only want the raw JSON backup, **you can stop here.** Steps 3 and 4 are optional post-processing.

---

## Step 3 (Optional): Transform to clean Q&A format

```bash
python3 transform_to_jsonl.py
```

This produces `chatgpt_memory.jsonl` — one line per user/assistant Q&A pair:

```json
{"text": "User: How do I write a SQL JOIN?\nAssistant: A SQL JOIN combines rows...", "metadata": {"conversation_id": "abc-123", "title": "SQL Help", "timestamp": 1739123456}}
```

Useful for feeding into other tools, full-text search, or LLMs.

---

## Step 4 (Optional): Add embeddings for semantic search

If you want to search your conversations **by meaning** instead of keywords:

1. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY="sk-..."
   ```
2. Run:
   ```bash
   python3 embed_memory.py
   ```

This creates `chatgpt_memory_embedded.jsonl` with a vector embedding attached to each Q&A pair. Load it into a vector database (Pinecone, Weaviate, Chroma, etc.) for semantic search.

> 💰 Cost: ~$0.02 per 1,000 conversation chunks (using `text-embedding-3-small`).

---

## File overview

### Files in this repo (the toolkit):

| File | Purpose |
|---|---|
| `chatgpt_conversations.sh.template` | Template — copy and fill with your auth (Step 1A) |
| `chatgpt_single_conversation.sh.template` | Template — copy and fill with your auth (Step 1B) |
| `download_all_conversations.py` | Orchestrates the full download with pagination |
| `transform_to_jsonl.py` | Cleans raw JSON into Q&A pairs |
| `embed_memory.py` | Adds OpenAI embeddings for semantic search |

### Files you'll generate locally (gitignored — never pushed):

| File | Purpose |
|---|---|
| `chatgpt_conversations.sh` | Your filled-in auth script (contains private tokens!) |
| `chatgpt_single_conversation.sh` | Your filled-in auth script (contains private tokens!) |
| `raw_conversations/` | One JSON file per conversation |
| `chatgpt_memory.jsonl` | Cleaned Q&A pairs |
| `chatgpt_memory_embedded.jsonl` | Q&A pairs with embeddings |

---

## Troubleshooting

**"Got 0 conversations"** — the script prints the raw API response so you can diagnose. Common causes:
- Response says `"Input should be less than or equal to 100"` → your `limit=` is too high. Set it to 100 in `chatgpt_conversations.sh`.
- Response says `"Unauthorized"` / `"Forbidden"` → your auth token expired (>24 hours old). Re-capture both cURL commands from your browser (Step 1).

**"Failed to fetch list"** — usually expired auth. Re-capture the cURL commands.

**Some conversations fail to download** — the script keeps going and just prints a warning per failure. Re-run it later; it skips files already downloaded.

**The cURL right-click menu doesn't show "Copy as cURL"** — make sure you right-clicked the *request row* in the Network tab, not the response body.

---

## Security note

Your `chatgpt_conversations.sh` and `chatgpt_single_conversation.sh` files contain **session tokens that grant full access to your ChatGPT account**. Treat them like passwords:

- ❌ Don't commit them to a public Git repo
- ❌ Don't share them with anyone
- ❌ Don't paste them into ChatGPT itself or any AI tool

The `.gitignore` shipped with this repo uses a **whitelist** approach — it ignores everything by default and only lets the toolkit files through. So even if you `git add .` you won't accidentally commit your tokens or your conversation data.

---

## License

MIT — see [LICENSE](LICENSE).
