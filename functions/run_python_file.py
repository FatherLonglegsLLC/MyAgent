from os.path import abspath, join, exists, dirname, sep, isdir, isfile
import subprocess
import sys

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a python file from the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Runs a python program.",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):
    try:
        abs_root = abspath(working_directory)
        abs_target = abspath(join(working_directory, file_path))

        if not (abs_target.startswith(abs_root + sep)):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
            
        if not isfile(abs_target):
            return f'Error: File "{file_path}" not found.'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'

        command = [sys.executable, abs_target] + args
        output = subprocess.run(command, capture_output=True, timeout=30, cwd=working_directory, text=True)

        # Check if both stdout and stderr are empty or just whitespace
        if not output.stdout.strip() and not output.stderr.strip():
            return "No output produced."
    
        if output.returncode != 0:
            return f'STDOUT:\n{output.stdout}\nSTDERR:{output.stderr}\nProcess exited with code\n{output.returncode}'
    
        else: return f'STDOUT:\n{output.stdout}\nSTDERR:\n{output.stderr}'

    except Exception as e:
        return f"Error: executing Python file: {e}"   
