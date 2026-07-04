"""Tools - the "hands" that do real work on the file system.

Each tool is a plain Python function that:
1. Validates its arguments (or we validate in brain.py)
2. Does the work
3. Returns a result string

The LLM can only call these tools - it can never run arbitrary shell commands.
"""

import os
import shutil
import glob as glob_module
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
import dateparser
from send2trash import send2trash
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt

from database import db


console = Console()


def organize_files(folder_path: str, by: str = "extension") -> str:
    """
    Organize files in a folder into subfolders.
    
    Args:
        folder_path: Path to the folder to organize
        by: "extension" to group by file type, or "type" to group by category
    
    Returns:
        String describing what was done
    """
    folder = Path(folder_path).expanduser()
    
    if not folder.exists():
        raise ValueError(f"Folder not found: {folder}")
    
    if not folder.is_dir():
        raise ValueError(f"Not a directory: {folder}")
    
    # Get all files (not directories)
    files = [f for f in folder.iterdir() if f.is_file()]
    
    if not files:
        return f"No files to organize in {folder}"
    
    # Map of file extensions to categories
    extension_categories = {
        "images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
        "documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".xls", ".ppt"],
        "audio": [".mp3", ".wav", ".flac", ".aac", ".m4a"],
        "video": [".mp4", ".avi", ".mov", ".mkv", ".wmv"],
        "archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
        "code": [".py", ".js", ".ts", ".java", ".cpp", ".c", ".go", ".rs"],
    }
    
    moved = 0
    
    for file_path in files:
        # Determine target subfolder
        if by == "extension":
            # Create folder named after extension, e.g., "jpg" or "pdf"
            target_folder = folder / file_path.suffix.lstrip(".") or "no_extension"
        else:  # by == "type"
            # Find which category this file belongs to
            target_folder = folder / "other"
            for category, extensions in extension_categories.items():
                if file_path.suffix.lower() in extensions:
                    target_folder = folder / category
                    break
        
        # Create target folder if it doesn't exist
        target_folder.mkdir(exist_ok=True)
        
        # Move file
        target_path = target_folder / file_path.name
        
        # Handle filename conflicts
        if target_path.exists():
            base = target_path.stem
            ext = target_path.suffix
            counter = 1
            while target_path.exists():
                target_path = target_folder / f"{base}_{counter}{ext}"
                counter += 1
        
        shutil.move(str(file_path), str(target_path))
        moved += 1
    
    return f"✓ Organized {moved} files in {folder} (grouped by {by})"


def set_reminder(text: str, when: str) -> str:
    """
    Set a reminder for a specific time.
    
    Args:
        text: What to remind about
        when: When to remind (natural language like "tomorrow at 5pm" or "in 2 hours")
    
    Returns:
        Confirmation string
    """
    # Parse the natural language time
    due_dt = dateparser.parse(when)
    
    if not due_dt:
        raise ValueError(f"Could not parse time: '{when}'. Try 'tomorrow at 5pm' or 'in 2 hours'")
    
    # Add reminder to database
    reminder_id = db.add_reminder(text, due_dt)
    
    return f"✓ Reminder set (#{reminder_id}): {text} at {due_dt.strftime('%Y-%m-%d %H:%M')}"


def delete_files(pattern: str, folder: str = ".") -> str:
    """
    Delete files matching a pattern, with preview and confirmation.
    
    Args:
        pattern: Glob pattern like "*.tmp" or "test_*.py"
        folder: Folder to search in (default: current directory)
    
    Returns:
        String describing what was deleted
    """
    search_path = Path(folder).expanduser()
    
    if not search_path.exists():
        raise ValueError(f"Folder not found: {search_path}")
    
    # Find all matching files
    full_pattern = str(search_path / pattern)
    matching_files = [Path(p) for p in glob_module.glob(full_pattern) if Path(p).is_file()]
    
    if not matching_files:
        return f"No files matching pattern '{pattern}' in {folder}"
    
    # If more than 5 files, show preview and ask for confirmation
    if len(matching_files) > 5:
        table = Table(title=f"Files to delete (matching '{pattern}')")
        table.add_column("File", style="red")
        table.add_column("Size")
        
        total_size = 0
        for file_path in matching_files[:10]:  # Show first 10
            size = file_path.stat().st_size
            total_size += size
            size_str = _format_size(size)
            table.add_row(str(file_path.relative_to(search_path)), size_str)
        
        if len(matching_files) > 10:
            table.add_row(f"... and {len(matching_files) - 10} more files", "")
        
        console.print(table)
        console.print(f"[yellow]Total files: {len(matching_files)}, Total size: {_format_size(total_size)}[/yellow]")
        
        # Ask for confirmation
        confirm = Prompt.ask("[red]Delete these files?[/red]", choices=["y", "n"])
        if confirm != "y":
            return f"Cancelled. No files deleted."
    
    # Delete files (send to trash, not permanent delete)
    deleted = 0
    for file_path in matching_files:
        try:
            send2trash(str(file_path))
            deleted += 1
        except Exception as e:
            console.print(f"[red]Failed to delete {file_path}: {e}[/red]")
    
    return f"✓ Deleted {deleted} files matching '{pattern}' (sent to trash)"


def _format_size(bytes_size: int) -> str:
    """Format bytes into human-readable size."""
    for unit in ["B", "KB", "MB", "GB"]:
        if bytes_size < 1024:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024
    return f"{bytes_size:.1f} TB"
