import os
import sys
import subprocess

def write_file(content:str, file_name: str) -> str:
    #Pretty unsafe because it doesnt check if the file already exists.
    try:
        with open(file_name, "w") as f:
            f.write(content)
            return "write_file Success"
    except Exception as e:
        return f"write_file Fail, error: {e}"

def read_file(file_name) -> str:
    try:
        if not os.path.exists(file_name):
            return "File doesnt exist"
        else:
            data = None
            with open(file_name, "r") as f:
                data = f.read()
                if data == None:
                    return "read_file Empty file"
                return data
    except Exception as e:
        return f"read_file Fail, error: {e}"

def execute_shell_command(command: str) -> str:
    try:
        result = subprocess.run(
            ["powershell", "-Command", command],
            capture_output = True,
            text = True
        )
        output = f"""
    Output:{result.stdout.strip()}
    Errors: {result.stderr.strip()}
    Exit code: {result.returncode}"""
        return output
    except Exception as e:
        return f"execute_shell_command Fail, error{e}"

def create_folder(name: str):
    if os.path.exists(name):
        return "Already exists"
    else:
        try:
            os.mkdir(name)
        except Exception as e:
            return f"create_folder Fail, error {e}"