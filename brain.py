"""Brain module - the LLM connector and tool orchestrator.

This is where the "thinking" happens:
1. Takes user input
2. Calls the LLM with available tools
3. Parses which tool to call and with what arguments
4. Executes the tool
5. Feeds the result back to the LLM for a final response

Think of it as the assistant's reasoning loop.
"""

import json
from typing import Optional
from openai import OpenAI
from pydantic import BaseModel, ValidationError
from rich.console import Console

from config import Config
from database import db
import tools as tools_module


console = Console()


class Brain:
    """The LLM-powered reasoning engine."""
    
    def __init__(self):
        """Initialize the LLM client pointing to the chosen provider."""
        # Create OpenAI client but point it at our chosen LLM provider
        # This works because OpenRouter, Groq, Ollama Cloud, and Gemini
        # all expose OpenAI-compatible APIs
        self.client = OpenAI(
            api_key=Config.get_api_key(),
            base_url=Config.get_llm_base_url()
        )
        self.model = Config.MODEL_NAME
        self.conversation_history = []
    
    def _get_tools_schema(self) -> list[dict]:
        """Build the tool schema that we send to the LLM.
        
        This tells the LLM what tools are available and what arguments they expect.
        The LLM can then choose to call one of these tools.
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": "organize_files",
                    "description": "Organize files in a folder by type (e.g., group .txt files, images, etc.)",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "folder_path": {
                                "type": "string",
                                "description": "Path to the folder to organize"
                            },
                            "by": {
                                "type": "string",
                                "enum": ["extension", "type"],
                                "description": "How to organize: by file extension or by general type (images, documents, etc)"
                            }
                        },
                        "required": ["folder_path", "by"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "set_reminder",
                    "description": "Set a reminder for a specific time. Understands natural language like 'tomorrow at 5pm' or 'in 2 hours'",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "What to remind about (e.g., 'Call mom')"
                            },
                            "when": {
                                "type": "string",
                                "description": "When to remind (e.g., 'tomorrow at 5pm', 'in 2 hours', '2024-01-15 14:00')"
                            }
                        },
                        "required": ["text", "when"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_files",
                    "description": "Delete files matching a pattern. Always shows a preview first and asks for confirmation.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "pattern": {
                                "type": "string",
                                "description": "File pattern to match (e.g., '*.tmp', 'test_*.py', or full paths)"
                            },
                            "folder": {
                                "type": "string",
                                "description": "Folder to search in (optional, defaults to current directory)"
                            }
                        },
                        "required": ["pattern"]
                    }
                }
            }
        ]
    
    def chat(self, user_message: str) -> str:
        """Main chat method: send message to LLM, handle tool calls, return final response."""
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # Call LLM with tools available
        while True:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation_history,
                tools=self._get_tools_schema(),
                tool_choice="auto"  # Let LLM decide if it needs to call a tool
            )
            
            # Check what the LLM chose to do
            if response.stop_reason == "tool_calls":
                # The LLM wants to call a tool
                assistant_message = response.choices[0].message
                
                # Add the assistant's response to history
                self.conversation_history.append({
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in assistant_message.tool_calls
                    ]
                })
                
                # Process each tool call
                tool_results = []
                for tool_call in assistant_message.tool_calls:
                    tool_name = tool_call.function.name
                    tool_args = json.loads(tool_call.function.arguments)
                    
                    console.print(f"[dim]→ Calling tool: {tool_name}[/dim]")
                    
                    try:
                        # Execute the tool
                        result = self._execute_tool(tool_name, tool_args)
                        
                        # Log it
                        db.log_tool_call(tool_name, tool_args, result)
                        
                        tool_results.append({
                            "tool_call_id": tool_call.id,
                            "result": result
                        })
                    except Exception as e:
                        error_msg = str(e)
                        db.log_tool_call(tool_name, tool_args, "", error=error_msg)
                        tool_results.append({
                            "tool_call_id": tool_call.id,
                            "result": f"Error: {error_msg}"
                        })
                
                # Add tool results to history
                self.conversation_history.append({
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": tr["tool_call_id"],
                            "content": tr["result"]
                        }
                        for tr in tool_results
                    ]
                })
                
                # Loop back to get LLM's final response with the tool results
            else:
                # LLM gave a final response (no more tool calls)
                final_response = response.choices[0].message.content
                self.conversation_history.append({
                    "role": "assistant",
                    "content": final_response
                })
                return final_response
    
    def _execute_tool(self, tool_name: str, arguments: dict) -> str:
        """Execute a tool by name with the given arguments."""
        if tool_name == "organize_files":
            return tools_module.organize_files(
                folder_path=arguments["folder_path"],
                by=arguments["by"]
            )
        elif tool_name == "set_reminder":
            return tools_module.set_reminder(
                text=arguments["text"],
                when=arguments["when"]
            )
        elif tool_name == "delete_files":
            return tools_module.delete_files(
                pattern=arguments["pattern"],
                folder=arguments.get("folder", ".")
            )
        else:
            raise ValueError(f"Unknown tool: {tool_name}")
