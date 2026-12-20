import requests
import sys
import os
import json
from modules import write_file, read_file, create_folder, execute_shell_command
import prompt_toolkit
from prompt_toolkit import print_formatted_text, HTML
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.styles import Style
from rich import print
import colorama
from colorama import Fore, Style as ColaramaStyle
from rich.prompt import Prompt
from MCP.discord import send_message, read_messages_specific
from MCP.iserv import get_mails


colorama.just_fix_windows_console()
HISTORY = []
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "gemma4:12b"
HOST = "igslilienthal.de"

SYSTEM_PROMPT = """
Respond to the users request. You have multiple tools you can use, here is a list of them by their names and how you should call them:


execute_shell_command = Executes a command in powershell.
create_folder = creates a folder in the current project.
read_file = Read a file.
write_file = writes to a file.

If one of these tools fails, it returns their name + Fails, Error followed by the error/exception.

How to call them:

You use json. Here is how to call them:

{
    "read_file": {
        "file_name": "The_file_name"
    }
}

{
    "write_file": {
        "file_name": "The_file_name"
    }
}

{
    "execute_command": {
        "file_name": "The_command"
    }
}

{
    "create_folder": {
        "file_name": "The_folder_name"
    }
}


Every tool that works with files (e.g. read_file and write_file) also require the file type in the file_name value. So not just example but example.txt for example.
"""

HISTORY.append({
        "role": "system",
        "content": SYSTEM_PROMPT
    })

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "execute_shell_command",
            "description": "Executes a command in PowerShell.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The PowerShell command to execute."
                    }
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_folder",
            "description": "Creates a folder in the current project.",
            "parameters": {
                "type": "object",
                "properties": {
                    "folder_name": {
                        "type": "string",
                        "description": "Name or relative path of the folder to create."
                    }
                },
                "required": ["folder_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Reads the contents of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_name": {
                        "type": "string",
                        "description": "Name of the file, including its extension."
                    }
                },
                "required": ["file_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Writes content to a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_name": {
                        "type": "string",
                        "description": "Name of the file, including its extension."
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to write into the file."
                    }
                },
                "required": ["file_name", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_discord_message",
            "description": "search for messages specific to a user in a channel",
            "parameters": {
                "type": "object",
                "properties": {
                    "channel_id": {
                        "type": "string",
                        "description": "The channel id"
                    },
                    "user_id": {
                        "type": "string",
                        "description": "user id of the user you want to search"
                    }
                },
                "required": ["message_content", "user_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_iserv_mails",
            "description": "get the last 10 mails from iserv",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]



AVAILABLE_FUNCTIONS = {
    "execute_shell_command": execute_shell_command,
    "create_folder": create_folder,
    "read_file": read_file,
    "write_file": write_file,
    "find_discord_messages": read_messages_specific,
    "get_iserv_mails": get_mails
}

style = Style.from_dict(
    {
        "frame.border": "#884444"
    }
)

def check_ollama():
    response = requests.get(OLLAMA_URL)
    if response.status_code != 200:
        return False
    else:
        return True

def ollama_response_and_handle(message: str):
    global HISTORY

    HISTORY.append({
        "role": "user",
        "content": message
    })

    while True:
        response = requests.post(
            OLLAMA_URL,
            json = {
                "model": MODEL,
                "messages": HISTORY,
                "tools": TOOLS,
                "stream": True
            },
            stream=True
        )
        response.raise_for_status()

        content = ""
        tool_calls = []

        for line in response.iter_lines():
            if not line:
                continue

            chunk = json.loads(line)

            msg = chunk.get("message", {})

            text = msg.get("content", "")
            if text:
                content += text
                print(text, end="", flush=True)

            if msg.get("tool_calls"):
                tool_calls.extend(msg["tool_calls"])
        assistant_message = {
            "role": "assistant",
            "content": content
        }

        if tool_calls:
            assistant_message["tool_calls"] = tool_calls

        HISTORY.append(assistant_message)

        if not tool_calls:
            return content

        for call in tool_calls:
            function_name = call["function"]["name"]
            arguments = call["function"]["arguments"]

            function = AVAILABLE_FUNCTIONS.get(function_name)

            if function is None:
                result = "Unknown function"
            else:
                try:
                    result = function(**arguments)
                except Exception as e:
                    result = f"API execution failed: {e}"
            print(f"\n[EXECUTING: {function_name}]")

            HISTORY.append({
                "role": "tool",
                "tool_name": function_name,
                "content": str(result)
            })



def temp_main():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")
    function_complets = WordCompleter(["/exit", "/clear"])
    while True:
        try:
            # Move cursor to bottom-left
            sys.stdout.write("\033[999;1H")
            sys.stdout.write("\033[2K")
            sys.stdout.flush()

            usr_input = prompt(HTML("<style fg='#884444'>@[root]~>    </style>"),completer=function_complets, complete_while_typing=True,style=style, show_frame=True)

            if usr_input.lower() == "/exit":
                print("\n[green]Bye![/green]")
                sys.exit(0)
            if usr_input.lower() == "/clear":
                if os.name == "nt":
                    os.system("cls")
                else:
                    os.system("clear")
                continue

            # Clear the input line
            sys.stdout.write("\033[2K")
            sys.stdout.flush()

            print_formatted_text(HTML(
                '<style fg="#884444"><i>User:</i></style>'
            ))
            print_formatted_text(f"{usr_input}")
            print("\n")
            print_formatted_text(HTML('<violet><i>Assistant: </i></violet>'))

            ollama_response_and_handle(usr_input)

            print("\n")
        except KeyboardInterrupt:
            print("\n[green]Bye![/green]")
            sys.exit(0)
if __name__ == "__main__":
    temp_main()