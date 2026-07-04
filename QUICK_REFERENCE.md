# F.R.I.D.A.Y Quick Reference Card

## 🚀 Quick Start (30 seconds)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Add your API key to .env (pick one):
# OpenRouter: OPENROUTER_API_KEY=sk-or-...
# Groq:       GROQ_API_KEY=gsk_...
# Gemini:     GEMINI_API_KEY=...

# 3. Run
python -m friday
```

## 💬 Chat Commands

| Command | What it does |
|---------|-------------|
| `organize my downloads` | Group files by type |
| `remind me in 10 seconds` | Create a test reminder |
| `remind me tomorrow at 5pm` | Schedule reminder |
| `show my reminders` | List upcoming reminders |
| `delete all .tmp files` | Safe delete with preview |
| `quit` or `exit` | Leave chat |

## 📋 Operating Modes

```bash
# Interactive (chat loop)
python -m friday

# One-shot (run and exit)
python -m friday "organize my downloads"

# Test (no LLM needed)
python test_friday.py
```

## 🗂 Files & Their Roles

```
config.py      → Load API key from .env
database.py    → Store reminders & logs
brain.py       → Connect to LLM, run tools ⭐
tools.py       → Actually do the work
cli.py         → User interface
```

## 🔧 Three Tools Available

```
1. organize_files(folder, by="type")
   └─ by: "type" or "extension"

2. set_reminder(text, when="tomorrow at 5pm")
   └─ Understands: "in 2 hours", "next monday", etc.

3. delete_files(pattern="*.tmp", folder=".")
   └─ Safe to trash, preview for >5 files
```

## 🧠 How It Works (TL;DR)

```
You: "organize my downloads"
  ↓
brain.py → sends to LLM + tool list
  ↓
LLM decides → "call organize_files(folder=...)"
  ↓
brain.py → runs tools.organize_files() on your PC
  ↓
tools.py → moves files around
  ↓
brain.py → gets result, sends back to LLM
  ↓
LLM → generates final response
  ↓
You: see response
```

## ⚙️ Config (.env)

```env
# Pick ONE provider
LLM_PROVIDER=openrouter  # or: groq, gemini, ollama_cloud

# Set API key (choose matching provider)
OPENROUTER_API_KEY=sk-or-...
# GROQ_API_KEY=gsk_...
# GEMINI_API_KEY=...
# OLLAMA_CLOUD_API_KEY=...

# Pick a model (depends on provider)
MODEL_NAME=openai/gpt-4-turbo

# Paths
DB_PATH=friday.db
LOG_LEVEL=INFO
```

## 🔍 Debugging

```bash
# Check recent tool calls
sqlite3 friday.db "SELECT tool_name, result FROM action_log LIMIT 5"

# Test organize_files
python -c "from tools import organize_files; print(organize_files('.', 'type'))"

# Check config loads
python -c "from config import Config; print(Config.MODEL_NAME)"

# Validate everything
python test_friday.py
```

## 📚 Learn More

- **Beginner?** → Read `GETTING_STARTED.md`
- **Curious about design?** → Read `ARCHITECTURE.md`
- **Need overview?** → Read `README.md`
- **Want full details?** → Read `ARCHITECTURE.md` + `PROJECT_STRUCTURE.txt`
- **Want to build more tools?** → See "Adding New Tools" in `ARCHITECTURE.md`

## ✅ Safety Checklist

- ✓ Never hardcode API keys (use .env)
- ✓ Never delete files permanently (using send2trash)
- ✓ Always preview before deleting >5 files
- ✓ Don't commit .env to git (.gitignore handles this)
- ✓ LLM can only call predefined tools (no shell access)

## 🚨 Common Issues

| Problem | Solution |
|---------|----------|
| "API key not found" | Check .env has correct key for your provider |
| "No module: openai" | Run `pip install -r requirements.txt` |
| Nothing happens | Wait 5-10 seconds (LLM is thinking) |
| Reminders don't show | Reminders only show if due RIGHT NOW |
| Connection refused | Check internet connection |

## 🎯 Next Steps

1. **Get API key** from OpenRouter/Groq/Gemini (free tier exists)
2. **Add to .env** - Copy your API key
3. **Run** `python -m friday`
4. **Try commands** - See what it can do
5. **Check logs** - See what tools were called
6. **Add tools** - Build new functionality

## 📊 Database Queries

```bash
# See all reminders
sqlite3 friday.db "SELECT * FROM reminders"

# See completed reminders
sqlite3 friday.db "SELECT * FROM reminders WHERE completed=1"

# See action history
sqlite3 friday.db "SELECT timestamp, tool_name, result FROM action_log"

# See errors
sqlite3 friday.db "SELECT tool_name, error FROM action_log WHERE error IS NOT NULL"
```

## 🎓 Key Concepts

| Concept | Explanation |
|---------|-------------|
| **Tool Calling** | LLM asks for a tool to be run (it doesn't run code) |
| **OpenAI-compatible** | All LLM providers speak same language |
| **Cloud LLM** | Thinking happens in cloud, actions happen on your PC |
| **Audit Trail** | Every tool call is logged with timestamp |
| **Safe Delete** | Files go to Recycle Bin, not permanently deleted |

## 📱 Command Examples

```
"organize my desktop by file type"
→ Groups files into images/, documents/, etc.

"set a reminder to buy milk in 3 hours"
→ Stored in database, shown when due

"delete all files older than 1 year"
→ Shows preview, asks for confirmation

"what reminders do I have"
→ Lists upcoming reminders from database

"show me what you did today"
→ Reads from action_log in database
```

## 🔑 API Provider Comparison

| Provider | Free Tier | Speed | Models |
|----------|-----------|-------|--------|
| OpenRouter | $5 credits | Medium | 100+ (GPT-4, Claude, etc.) |
| Groq | Unlimited | ⚡ Fast | Mixtral, Llama |
| Gemini | Unlimited | Medium | Gemini models |
| Ollama | Unlimited | Slow | Open source (local) |

## 💡 Pro Tips

1. **Speed up**: Use Groq's `mixtral-8x7b` model (fast, free)
2. **Better outputs**: Use OpenRouter with `gpt-4-turbo` (costs credits)
3. **Test first**: Run `python test_friday.py` before main chat
4. **Check logs**: SQL queries on `friday.db` show what happened
5. **Natural language**: LLM is forgiving with phrasing - try variations

---

**For full documentation, check the .md files in the project folder!**
