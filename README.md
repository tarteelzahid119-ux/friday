# F.R.I.D.A.Y - Your Personal AI Assistant

A CLI assistant that runs on your PC and uses cloud-hosted LLM APIs to understand natural language commands and execute real actions through Python functions.

## Quick Start

### 1. Install Python 3.11+
Download from [python.org](https://www.python.org/downloads/) and make sure to check "Add Python to PATH" during installation.

### 2. Install Dependencies
```bash
cd friday
pip install -r requirements.txt
```

### 3. Configure Your LLM Provider
Edit `.env` and set your API key. Choose one provider:

**Option A: OpenRouter (Recommended for testing)**
```
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=your_key_here
MODEL_NAME=openai/gpt-4-turbo
```
Get free credits at https://openrouter.ai/

**Option B: Groq (Free tier available)**
```
LLM_PROVIDER=groq
GROQ_API_KEY=your_key_here
MODEL_NAME=mixtral-8x7b-32768
```

**Option C: Gemini (Free tier)**
```
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_here
MODEL_NAME=gemini-1.5-flash
```

### 4. Run Friday

**Interactive mode** (drops into chat):
```bash
python -m friday
```

**One-shot mode** (run command and exit):
```bash
python -m friday "organize my downloads"
```

## Architecture Explained

### The "Brain" (config.py + brain.py)
- Connects to your chosen LLM provider via OpenAI-compatible API
- Takes your natural language request
- Decides which tool to call (organize files, set reminder, etc.)
- Handles the reasoning loop

### The "Hands" (tools.py)
Three available tools:

1. **organize_files** - Group files by extension or type
   ```
   "organize my downloads folder by type"
   ```

2. **set_reminder** - Schedule reminders with natural language
   ```
   "remind me to call mom tomorrow at 5pm"
   ```

3. **delete_files** - Safely delete files (preview + confirm)
   ```
   "clean up all .tmp files"
   ```

### The "Memory" (database.py)
- SQLite database stores reminders and action logs
- Every tool call is recorded with timestamp, arguments, and result
- Reminders are checked on startup

### The "Interface" (cli.py)
- Interactive chat loop with `Prompt.ask()`
- Rich formatting (colors, panels, tables)
- Handles one-shot and interactive modes

## How Tool Calling Works

Here's the flow when you ask "organize my downloads":

```
1. You: "organize my downloads"
   ↓
2. Brain: Sends message + list of available tools to LLM
   ↓
3. LLM: "I should call organize_files(folder_path='~/Downloads', by='type')"
   ↓
4. Brain: Calls tools.organize_files(...) locally
   ↓
5. Tool: Moves files into subfolders, returns "✓ Organized 42 files"
   ↓
6. Brain: Sends result back to LLM for context
   ↓
7. LLM: "Done! I organized 42 files in your Downloads folder..."
   ↓
8. You: [sees response]
```

The LLM **never runs shell commands directly**. It can only request one of these predefined tools.

## Files Overview

```
friday/
├── .env                 # Your API keys and config (ignored by git)
├── friday.db           # SQLite database (auto-created)
├── config.py           # Load .env and validate settings
├── database.py         # Reminders + action log storage
├── cli.py              # The user interface
├── brain.py            # LLM connector + tool orchestrator
├── tools.py            # Actual file system operations
├── __main__.py         # Entry point for `python -m friday`
├── setup.py            # Install script
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Tech Stack Explained

| Component | Why? |
|-----------|------|
| **openai** | Works with OpenRouter, Groq, Ollama Cloud, Gemini via OpenAI-compatible API |
| **typer** | Simple, clean CLI framework with built-in help |
| **rich** | Colors, tables, progress bars, and fancy formatting |
| **python-dotenv** | Securely load API keys from .env (not hardcoded) |
| **send2trash** | Delete to recycle bin instead of permanent deletion |
| **pydantic** | Validate tool arguments (optional here, used for safety) |
| **dateparser** | Convert "tomorrow at 5pm" into real datetime |
| **sqlite3** | Built-in, no extra setup needed for reminders + logs |

## Example Conversations

### Example 1: Organize Downloads
```
You: organize my downloads by file type
F.R.I.D.A.Y: → Calling tool: organize_files
F.R.I.D.A.Y: ✓ Organized 42 files in ~/Downloads (grouped by type)
              Done! I've organized your Downloads folder into these folders:
              - images/ (15 files)
              - documents/ (12 files)
              - archives/ (8 files)
              - other/ (7 files)
```

### Example 2: Set Reminder
```
You: remind me to call dentist in 2 days at 10am
F.R.I.D.A.Y: → Calling tool: set_reminder
F.R.I.D.A.Y: ✓ Reminder set (#1): call dentist at 2026-07-06 10:00
              Your reminder is scheduled!
```

### Example 3: Clean Up Files
```
You: delete all .tmp files
F.R.I.D.A.Y: → Calling tool: delete_files
              Files to delete (matching '*.tmp')
              ┌──────────────────────────────────────────┐
              │ File                          │ Size     │
              ├───────────────────────────────┼──────────┤
              │ temp1.tmp                     │ 2.5 MB   │
              │ temp2.tmp                     │ 1.2 MB   │
              │ temp3.tmp                     │ 890 KB   │
              └───────────────────────────────┴──────────┘
              Total files: 3, Total size: 4.6 MB
              Delete these files? [y/n]: y
F.R.I.D.A.Y: ✓ Deleted 3 files matching '*.tmp' (sent to trash)
              Done! I've cleaned up your temporary files.
```

## Important Notes

### Safety First
- **Deletions are never permanent** - files go to Recycle Bin/Trash
- **Previews for bulk operations** - if deleting >5 files, you see a table first
- **Confirmation required** - unless you pass `--yes` flag
- **Everything is logged** - action_log table has timestamp + arguments + result

### Security
- **API keys in .env** - never commit this to git (it's in .gitignore)
- **No shell access** - the LLM can't run `rm -rf` or any shell commands
- **Structured arguments** - tools receive validated arguments, not raw strings

### Limitations
- The LLM is **not local** - requires internet connection to cloud API
- Free tier quotas vary by provider
- LLM quality depends on your chosen model

## Troubleshooting

**"No API key found"**
→ Check that you edited `.env` and set `OPENROUTER_API_KEY` (or your provider's key)

**"Module not found: openai"**
→ Run `pip install -r requirements.txt`

**Python not in PATH**
→ Reinstall Python and check "Add Python to PATH"

**Reminder not showing on startup**
→ Reminders are only shown if they're due **right now**. Use "remind me in 1 second" to test.

## Next Steps / Ideas

- Add more tools: weather, time tracking, quick file search
- Implement persistent conversation context (chat history)
- Add a --history flag to review past actions
- Integration with calendar/calendar events
- Screenshot annotation tool
- System monitoring (CPU, RAM, disk space)

## License

MIT - feel free to modify!
