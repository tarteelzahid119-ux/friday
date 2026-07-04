# F.R.I.D.A.Y Architecture Guide

This document explains how each part works and why it's designed this way.

## The Core Concept

F.R.I.D.A.Y is a **split-brain system**:
- **Brain**: Cloud LLM (understands language, makes decisions)
- **Hands**: Local Python functions (executes actions on your PC)

The LLM **never** runs code directly. It only calls predefined tools with structured arguments.

---

## File-by-File Walkthrough

### 1. `.env` - Configuration Storage

```env
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=sk-...
MODEL_NAME=openai/gpt-4-turbo
```

**Why this approach?**
- Secrets aren't hardcoded
- Easy to swap providers without changing code
- Works with OpenRouter, Groq, Ollama Cloud, Gemini via OpenAI API compatibility

**How it works:**
- `python-dotenv` loads these into `os.environ` on startup
- Never commit `.env` to git (it's in `.gitignore`)

---

### 2. `config.py` - Settings Management

```python
class Config:
    LLM_PROVIDER = "openrouter"  # Read from .env
    MODEL_NAME = "openai/gpt-4-turbo"
    
    @classmethod
    def get_llm_base_url(cls):
        # Returns: https://openrouter.ai/api/v1
        # This URL is where we send requests
```

**Key insight:** All three LLM providers speak the "OpenAI language":
```
OpenRouter.ai/api/v1     ← OpenRouter (wraps multiple LLMs)
Groq.com/openai/v1       ← Groq (fast inference)
Ollama.cloud/v1          ← Ollama Cloud
gemini...openai/         ← Gemini (Google's LLM)
```

They all accept the same `POST /chat/completions` request with `tools` parameter.

**Why not use local LLMs?** They're slower and need more PC resources. Cloud APIs are fast, free tier exists, and you control what model to use.

---

### 3. `database.py` - Memory (Reminders + Action Log)

```python
db.add_reminder("Call mom", datetime(2026, 7, 5, 17, 0))
# ↓ Stored in reminders table

db.get_due_reminders()
# ↓ Returns reminders where due_at <= now()

db.log_tool_call("organize_files", {"folder": "..."}, "Done!")
# ↓ Stored in action_log for audit trail
```

**Tables:**

| Table | Purpose |
|-------|---------|
| `reminders` | text, due_at, completed |
| `action_log` | tool_name, arguments, result, error |

**Why SQLite?** Built-in to Python, no server needed, works perfectly for local storage.

---

### 4. `tools.py` - The "Hands"

These are plain Python functions. No LLM involved.

```python
def organize_files(folder_path: str, by: str) -> str:
    """Move files into subfolders by type or extension."""
    # Pure Python - uses pathlib, shutil
    # Returns a string describing what happened

def set_reminder(text: str, when: str) -> str:
    """Parse natural language time, save to database."""
    # Uses dateparser to turn "tomorrow at 5pm" into datetime
    # Returns confirmation string

def delete_files(pattern: str, folder: str) -> str:
    """Delete files matching pattern."""
    # Uses send2trash (NOT permanent delete)
    # Shows preview + asks for confirmation if >5 files
    # Returns what was deleted
```

**Key design:**
- Each tool takes **simple string arguments** (not complex objects)
- Each tool **returns a string** (what happened)
- Tools can call `Prompt.ask()` for user confirmation
- Tools call `db.log_tool_call()` (done in brain.py actually)

**Why send2trash?** Windows Recycle Bin, macOS Trash, Linux trash-cli. Never permanent deletion.

---

### 5. `brain.py` - The "Thinking" Loop

This is where the magic happens. The brain:
1. Takes user input
2. Sends to LLM with list of available tools
3. Parses LLM's tool call request
4. Executes the tool locally
5. Sends result back to LLM for final response

```python
class Brain:
    def chat(self, user_message: str) -> str:
        # 1. Add message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # 2. Call LLM with tools
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.conversation_history,
            tools=self._get_tools_schema(),  # ← Tell LLM what it can call
            tool_choice="auto"  # ← Let LLM decide if it needs a tool
        )
        
        # 3. Check if LLM wants to call a tool
        if response.stop_reason == "tool_calls":
            # Parse tool_calls from response
            # Execute locally
            # Add tool_result back to history
        else:
            # LLM gave final response (no tools needed)
            return response
```

**How the LLM knows about tools:**

```python
{
    "type": "function",
    "function": {
        "name": "organize_files",
        "description": "Organize files in a folder",
        "parameters": {
            "type": "object",
            "properties": {
                "folder_path": {"type": "string", "description": "..."},
                "by": {"type": "string", "enum": ["extension", "type"]}
            },
            "required": ["folder_path", "by"]
        }
    }
}
```

The LLM uses this schema to decide:
- When to call a tool
- Which tool to call
- What arguments to pass

---

### 6. `cli.py` - The Interface

Two modes:

**Interactive Mode:**
```bash
$ python -m friday

You: organize my downloads
→ Calls brain.chat()
→ Displays response
You: remind me tomorrow at 5pm
→ Calls brain.chat()
→ Displays response
You: quit
$ [exit]
```

**One-Shot Mode:**
```bash
$ python -m friday "organize my downloads"
[outputs response and exits]
```

Both modes:
1. Show due reminders on startup (from database)
2. Use `rich` for colored output

---

## The Full Message Flow

Here's what happens when you ask "organize my downloads":

### Step 1: User Input
```
You: "organize my downloads"
```

### Step 2: Brain prepares request
```python
messages = [
    {"role": "user", "content": "organize my downloads"}
]
tools = [
    {name: "organize_files", ...},
    {name: "set_reminder", ...},
    {name: "delete_files", ...}
]
```

### Step 3: Send to LLM
```python
response = openai_client.chat.completions.create(
    model="openai/gpt-4-turbo",
    messages=messages,
    tools=tools,
    tool_choice="auto"
)
```

### Step 4: LLM responds with tool call
```json
{
    "id": "chatcmpl-...",
    "choices": [{
        "message": {
            "tool_calls": [{
                "id": "call_...",
                "function": {
                    "name": "organize_files",
                    "arguments": "{\"folder_path\": \"~/Downloads\", \"by\": \"type\"}"
                }
            }]
        },
        "stop_reason": "tool_calls"
    }]
}
```

### Step 5: Brain executes tool
```python
arguments = json.loads(tool_call.function.arguments)
result = tools.organize_files(
    folder_path="~/Downloads",
    by="type"
)
# → "✓ Organized 42 files"
```

### Step 6: Brain adds tool result to conversation
```python
conversation_history.append({
    "role": "user",
    "content": [{
        "type": "tool_result",
        "tool_use_id": "call_...",
        "content": "✓ Organized 42 files into: images/, documents/, audio/, archives/"
    }]
})
```

### Step 7: Brain asks LLM for final response
```python
response = openai_client.chat.completions.create(
    model="openai/gpt-4-turbo",
    messages=conversation_history,  # Now includes tool result
    tools=tools,
    tool_choice="auto"
)
# stop_reason is now "end_turn" (not "tool_calls")
```

### Step 8: LLM provides final answer
```
"Done! I've organized your Downloads folder into:
- images/ (15 files): photos, screenshots
- documents/ (12 files): PDFs, Word docs
- archives/ (8 files): ZIP files
- other/ (7 files): miscellaneous

Everything is neatly organized now!"
```

### Step 9: Show to user
```
F.R.I.D.A.Y: Done! I've organized your Downloads...
```

---

## Why This Architecture?

### ✓ Safety
- **No shell access**: LLM can't run `rm -rf /`
- **Validation**: Arguments are checked before execution
- **Audit trail**: Every tool call is logged with timestamp

### ✓ Flexibility
- **Swap LLM providers**: Change `.env`, no code changes
- **Add tools**: Just add a function and schema
- **Offline possible**: You could replace LLM with local model later

### ✓ Simplicity
- **Single responsibility**: Each file does one thing
- **Testable**: Tools are pure functions
- **Debuggable**: Each step can be logged

### ✓ Cost Effective
- **Cloud LLM**: Free tier available, cheap at scale
- **No local GPU needed**: Laptop/PC just runs tools
- **No model training**: Use existing LLMs

---

## Adding New Tools

Example: Add a "weather" tool.

### Step 1: Create the function (`tools.py`)
```python
def get_weather(city: str) -> str:
    """Get weather for a city."""
    # Call weather API or something
    return "It's 75°F and sunny in Seattle"
```

### Step 2: Add to schema (`brain.py`)
```python
def _get_tools_schema(self):
    return [
        # ... existing tools ...
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get current weather for a city",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "City name"
                        }
                    },
                    "required": ["city"]
                }
            }
        }
    ]
```

### Step 3: Handle in executor (`brain.py`)
```python
def _execute_tool(self, tool_name: str, arguments: dict) -> str:
    if tool_name == "organize_files":
        # ... existing ...
    elif tool_name == "get_weather":
        return tools_module.get_weather(city=arguments["city"])
    else:
        raise ValueError(f"Unknown tool: {tool_name}")
```

### Step 4: Test
```
You: What's the weather in Seattle?
F.R.I.D.A.Y: → Calling tool: get_weather
F.R.I.D.A.Y: It's 75°F and sunny in Seattle
```

---

## Debugging

### See what the LLM sees
Add to `brain.py`:
```python
print("Tools available to LLM:")
for tool in self._get_tools_schema():
    print(f"  - {tool['function']['name']}")
```

### See what the LLM is doing
Add to `brain.py`:
```python
if response.stop_reason == "tool_calls":
    print(f"LLM wants to call: {tool_call.function.name}")
    print(f"Arguments: {tool_call.function.arguments}")
```

### Check action log
```python
from database import db
import sqlite3
with sqlite3.connect("friday.db") as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM action_log ORDER BY timestamp DESC")
    for row in cursor.fetchall():
        print(row)
```

---

## Common Questions

**Q: Can the LLM run arbitrary code?**
A: No. It can only call one of the three predefined tools.

**Q: What if the LLM tries to call a tool with wrong arguments?**
A: The JSON parse will fail and return an error. The LLM will try again.

**Q: Does this work offline?**
A: No, cloud LLM requires internet. You could replace with Ollama local model.

**Q: Can I add more tools later?**
A: Yes! Just add the function and schema. No changes needed elsewhere.

**Q: Is my API key secure?**
A: It's in `.env` (git-ignored). Only loaded into memory at startup.

**Q: How do I know what the LLM did?**
A: Check `friday.db` `action_log` table. Every tool call is logged.
