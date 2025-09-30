import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import get_file_content, schema_get_file_content
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file import write_file, schema_write_file
import time
from google.genai import errors as genai_errors

max_tries = 20
backoff = 0.5
response = None

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

FUNCTIONS = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "run_python_file": run_python_file,
    "write_file": write_file,
}

# python
def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    fn = FUNCTIONS.get(function_name)

    if verbose:
        print(f"Calling function: {function_name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_name}")

    if fn is None:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    raw_args = dict(function_call_part.args or {})
    normalized = raw_args.copy()

    if function_name == "get_file_content":
        if "directory" in normalized:
            normalized["file_path"] = normalized.pop("directory")
    elif function_name == "run_python_file":
        if "directory" in normalized:
            normalized["file_path"] = normalized.pop("directory")
        if "args" not in normalized:
            normalized["args"] = []
    elif function_name == "write_file":
        if "directory" in normalized:
            normalized["file_path"] = normalized.pop("directory")
    # get_files_info: leave "directory" as-is

    kwargs = {**normalized, "working_directory": "./calculator"}
    function_result = fn(**kwargs)

    return types.Content(
        role="user",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info, schema_get_file_content, schema_run_python_file, schema_write_file
    ]
)

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser()
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
parser.add_argument("files", nargs="*")
args = parser.parse_args()

if len(sys.argv) < 2:
    print("Usage: script.py <prompt>")
    sys.exit(1)

user_prompt = sys.argv[1]

messages = [
    types.Content(role="user", parts=[types.Part(text=user_prompt)]),
]

for attempt in range(max_tries):
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash-001",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
            ),
        )

        # 1) append model content
        for cand in response.candidates or []:
            if cand.content:
                messages.append(cand.content)

        # if there are tool calls, execute them now and iterate again
        if response.function_calls:
            for call in response.function_calls:
                tool_msg = call_function(call, verbose=args.verbose)  # prints "- Calling function: ..."
        # tool_msg already has role="user" from your function
                messages.append(tool_msg)
            continue  # go back to top for next generate_content

        # 2) if final text, print and break
        if response.text:
            print(response.text)
            break

        # 3) handle tool calls and append tool results
        for call in response.function_calls or []:
            tool_msg = call_function(call, verbose=args.verbose)
            messages.append(tool_msg)


        # loop continues, calling generate_content again with updated messages

    except genai_errors.ServerError as e:
        if getattr(e, "status_code", None) == 503 and attempt < max_tries - 1:
            time.sleep(backoff)
            backoff *= 2
            continue
        raise

if response is None:
    raise RuntimeError("Failed to get response from model after retries")

prompt_tokens = response.usage_metadata.prompt_token_count
candidate_token_count = response.usage_metadata.candidates_token_count

working_directory = os.getcwd()

def main():
    print("Hello from myagent!")
    if args.verbose:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {candidate_token_count}")

if __name__ == "__main__":
    main()

