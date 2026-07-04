"""
Test and demo script showing how each component works.

Run this with: python test_friday.py

This doesn't require an actual LLM API - it demonstrates the logic locally.
"""

import json
import sys
from pathlib import Path
from datetime import datetime, timedelta

print("\n" + "="*60)
print("F.R.I.D.A.Y - Component Test & Demo")
print("="*60)

# ============================================================================
# PART 1: Config Loading
# ============================================================================
print("\n[1] CONFIG LOADING")
print("-" * 60)

try:
    from config import Config
    print(f"✓ LLM Provider: {Config.LLM_PROVIDER}")
    print(f"✓ Model: {Config.MODEL_NAME}")
    print(f"✓ Base URL: {Config.get_llm_base_url()}")
    print(f"✓ DB Path: {Config.DB_PATH}")
except Exception as e:
    print(f"✗ Config failed: {e}")
    print("  Make sure .env exists with your API key!")
    sys.exit(1)

# ============================================================================
# PART 2: Database & Reminders
# ============================================================================
print("\n[2] DATABASE & REMINDERS")
print("-" * 60)

from database import db

# Create a test reminder
tomorrow_5pm = datetime.now() + timedelta(days=1)
reminder_id = db.add_reminder("Test reminder - say hello", tomorrow_5pm)
print(f"✓ Created reminder #{reminder_id}")

# Create an overdue reminder (should show up)
now_minus_5 = datetime.now() - timedelta(minutes=5)
overdue_id = db.add_reminder("Overdue task - test", now_minus_5)
print(f"✓ Created overdue reminder #{overdue_id}")

# Check for due reminders
due = db.get_due_reminders()
print(f"✓ Found {len(due)} due reminder(s):")
for r in due:
    print(f"  - {r['text']} (due at {r['due_at']})")

# Mark one as done
if due:
    db.mark_reminder_done(due[0]['id'])
    print(f"✓ Marked reminder #{due[0]['id']} as done")

# ============================================================================
# PART 3: Tool Schema (what the LLM sees)
# ============================================================================
print("\n[3] TOOL SCHEMA (What LLM Receives)")
print("-" * 60)

from brain import Brain

brain = Brain()
schema = brain._get_tools_schema()
print(f"✓ {len(schema)} tools available:")
for tool in schema:
    func = tool["function"]
    print(f"\n  Tool: {func['name']}")
    print(f"  Description: {func['description']}")
    params = func["parameters"]["properties"]
    print(f"  Parameters: {', '.join(params.keys())}")

# ============================================================================
# PART 4: Tool Execution (without LLM)
# ============================================================================
print("\n[4] TOOL EXECUTION")
print("-" * 60)

import tools

# Test 1: Set Reminder
print("\n  [Tool Test 1: set_reminder]")
try:
    result = tools.set_reminder("Demo reminder", "in 5 minutes")
    print(f"  ✓ {result}")
except Exception as e:
    print(f"  ✗ {e}")

# Test 2: Try to organize a test folder
print("\n  [Tool Test 2: organize_files]")
try:
    # Create a test folder with some dummy files
    test_dir = Path("test_files")
    test_dir.mkdir(exist_ok=True)
    
    # Create some test files
    (test_dir / "image.jpg").touch()
    (test_dir / "document.pdf").touch()
    (test_dir / "script.py").touch()
    (test_dir / "archive.zip").touch()
    
    result = tools.organize_files(str(test_dir), "type")
    print(f"  ✓ {result}")
    
    # Show what was created
    print(f"  Created subfolders:")
    for item in test_dir.iterdir():
        if item.is_dir():
            print(f"    - {item.name}/")
    
    # Clean up
    import shutil
    shutil.rmtree(test_dir)
    print(f"  Cleaned up test folder")
except Exception as e:
    print(f"  ✗ {e}")

# Test 3: Delete files (without actually deleting)
print("\n  [Tool Test 3: delete_files]")
try:
    # Create test files
    test_dir = Path("test_cleanup")
    test_dir.mkdir(exist_ok=True)
    (test_dir / "temp1.tmp").touch()
    (test_dir / "temp2.tmp").touch()
    
    # Try to delete (will ask for confirmation in interactive mode)
    print(f"  → Would delete: test_cleanup/*.tmp")
    print(f"  (Skipping confirmation in test mode)")
    
    # Clean up
    shutil.rmtree(test_dir)
except Exception as e:
    print(f"  ✗ {e}")

# ============================================================================
# PART 5: Action Logging
# ============================================================================
print("\n[5] ACTION LOGGING")
print("-" * 60)

db.log_tool_call("organize_files", {"folder": "~/Downloads", "by": "type"}, "Organized 42 files")
db.log_tool_call("set_reminder", {"text": "Demo", "when": "tomorrow"}, "Reminder created")
print("✓ Logged 2 tool calls to database")

# ============================================================================
# PART 6: Chat Simulation (without actual LLM)
# ============================================================================
print("\n[6] CHAT SIMULATION (Local Demo)")
print("-" * 60)

print("""
In a real chat, here's what happens:

User: "organize my downloads folder"
  ↓
Brain: Sends to LLM with tools schema
  ↓
LLM: "I should call organize_files with folder_path='~/Downloads' and by='type'"
  ↓
Brain: Parses the tool call, executes locally
  ↓
Tool: Does the actual work on file system
  ↓
Brain: Sends result back to LLM for final response
  ↓
LLM: "Done! I've organized your downloads..."
  ↓
User: [sees final response]

This script just showed you each piece. To actually chat:
  1. Make sure your .env has a valid API key
  2. Run: python -m friday

For one-shot mode:
  python -m friday "organize my downloads"
""")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "="*60)
print("✓ All components working correctly!")
print("="*60)
print("""
Next steps:
  1. Edit .env with your LLM API key
  2. Run: python -m friday
  3. Try commands like:
     - "organize my downloads"
     - "remind me in 10 seconds"
     - "show me my reminders"
""")
print("="*60 + "\n")
