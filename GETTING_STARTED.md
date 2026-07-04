# Getting Started with F.R.I.D.A.Y - Step by Step

This guide is for beginners. If you're new to Python/CLI, start here!

## What You'll Need

1. **Python 3.11 or higher** (free, installed on your PC)
2. **An API key** from one LLM provider (free tier available)
3. **Git** (optional, but helpful for version control)

## Step 1: Install Python

### Windows:
1. Go to https://www.python.org/downloads/
2. Click the yellow "Download Python 3.12" button
3. **IMPORTANT**: During installation, check the box that says **"Add Python to PATH"**
4. Click Install Now
5. After installation, open PowerShell and type:
   ```
   python --version
   ```
   You should see: `Python 3.12.x` or similar

### macOS:
```bash
brew install python@3.11
```

### Linux:
```bash
sudo apt install python3.11 python3.11-venv
```

## Step 2: Get the Code

### Option A: Download (No Git needed)
1. Click the green "Code" button on GitHub
2. Select "Download ZIP"
3. Extract the ZIP file
4. Open PowerShell/Terminal in that folder

### Option B: Clone with Git
```bash
git clone <github-url> friday
cd friday
```

## Step 3: Install Dependencies

Open PowerShell/Terminal in the `friday` folder and run:

```bash
pip install -r requirements.txt
```

This installs:
- `openai` (LLM client)
- `typer` (CLI framework)
- `rich` (fancy colored output)
- `python-dotenv` (.env loading)
- `send2trash` (safe delete)
- `dateparser` (parse "tomorrow at 5pm")

Wait for it to finish (takes ~30 seconds).

## Step 4: Get an API Key

Choose ONE of these providers (all have free tiers):

### 🔷 Option A: OpenRouter (Recommended for testing)

**Why?** Free $5 credits, works with GPT-4, Claude, Llama, etc.

1. Go to https://openrouter.ai/
2. Click "Sign Up" (you can use Google/GitHub account)
3. Click your username → API Keys
4. Copy the API key (starts with `sk-or-`)

### 🔶 Option B: Groq (Fastest free option)

**Why?** Super fast, free, unlimited requests

1. Go to https://console.groq.com
2. Sign up with Google/GitHub
3. Create API key
4. Copy the key

### 🔵 Option C: Google Gemini

**Why?** From Google, free tier available

1. Go to https://aistudio.google.com/app/apikeys
2. Click "Create API Key"
3. Copy the key

### 🟢 Option D: Ollama Cloud

**Why?** Open source models, privacy-focused

1. Go to https://ollama.ai
2. Sign up
3. Create API key

## Step 5: Configure .env

1. Open the `friday` folder
2. Find the `.env` file (it's already there!)
3. Open it with a text editor (Notepad, VS Code, etc.)
4. Fill in your API key

### Example (for OpenRouter):
```env
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=sk-or-abc123xyz...
MODEL_NAME=openai/gpt-4-turbo
DB_PATH=friday.db
LOG_LEVEL=INFO
```

### Example (for Groq):
```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk_abc123...
MODEL_NAME=mixtral-8x7b-32768
DB_PATH=friday.db
LOG_LEVEL=INFO
```

**Important:** Never share your API key! Keep `.env` private.

## Step 6: Test It

Before running the interactive chat, let's test that everything is configured:

```bash
python test_friday.py
```

You should see:
```
============================================================
F.R.I.D.A.Y - Component Test & Demo
============================================================

[1] CONFIG LOADING
✓ LLM Provider: openrouter
✓ Model: openai/gpt-4-turbo
✓ Base URL: https://openrouter.ai/api/v1
...
```

If you see errors about API keys, go back to Step 5 and check your `.env` file.

## Step 7: Run F.R.I.D.A.Y

### Interactive Mode (Chat Loop)

```bash
python -m friday
```

You should see:
```
╭─ F.R.I.D.A.Y ─ Personal AI Assistant ╮
│ Type 'quit' to exit                   │
╰───────────────────────────────────────╯

You: hello
[connects to LLM...]
F.R.I.D.A.Y: Hi! How can I help you today?

You: organize my downloads
→ Calling tool: organize_files
F.R.I.D.A.Y: ✓ Organized 42 files...

You: quit
Goodbye!
```

### One-Shot Mode (Run Command and Exit)

```bash
python -m friday "organize my downloads"
```

Outputs the response and exits immediately.

## Step 8: Try These Commands

```
"organize my downloads by type"
→ Groups files into images/, documents/, audio/, etc.

"remind me in 10 seconds"
→ Creates a test reminder (you'll see a notification when it's due)

"show me my reminders"
→ Lists all upcoming reminders

"delete all .tmp files"
→ Shows a preview and asks for confirmation
```

## Troubleshooting

### Error: "API key not found"
**Solution:** Check your `.env` file has the correct API key

### Error: "Module not found: openai"
**Solution:** Run `pip install -r requirements.txt` again

### Nothing happens when I type a command
**Solution:** Wait a few seconds (LLM is thinking). If it hangs, Ctrl+C to interrupt.

### Reminders not showing
**Solution:** Reminders only show if they're due **right now**. Use "in 10 seconds" to test.

### "Connection refused"
**Solution:** Check your internet connection

## Understanding What's Happening

When you type "organize my downloads":

```
1. You type → Goes to brain.py
2. brain.py → Sends to LLM API (in cloud)
3. LLM decides → "I should call organize_files"
4. brain.py → Calls tools.organize_files() locally
5. tools.py → Actually moves files
6. brain.py → Sends result back to LLM
7. LLM → Generates final response
8. cli.py → Shows response to you
```

**Key idea:** The LLM never runs code directly. It only calls predefined tools with arguments you control.

## Next Steps

- Read `ARCHITECTURE.md` for the full technical breakdown
- Check `PROJECT_STRUCTURE.txt` to see all files
- Look at `tools.py` to see how tools work
- Add your own tool by following the pattern

## Getting Help

1. Check if you have an internet connection (LLM is cloud-based)
2. Verify your API key in `.env`
3. Run `python test_friday.py` to see if config is loaded
4. Read the error messages carefully
5. Look at action logs: `friday.db`

---

**Congratulations!** You now have a personal AI assistant running on your PC! 🎉

Next time you can just run:
```bash
python -m friday
```

And start chatting!
