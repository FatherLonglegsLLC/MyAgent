from os.path import abspath, join, isfile, getsize, sep
from os import listdir
from config import MAX_CHARS

from google.genai import types


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Returns the contents of a file as a string (limited to 10,000 characters), constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Pulls the contents of a file that is within the working directory.",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    try:
        abs_root = abspath(working_directory)
        abs_target = abspath(join(working_directory, file_path))

        if not (abs_target == abs_root or abs_target.startswith(abs_root + sep)):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not isfile(abs_target):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        file_content_string = ""
        with open(abs_target, "r") as f:
            file_content_string = f.read(MAX_CHARS + 1)
            if len(file_content_string) <= MAX_CHARS:
                return file_content_string
            else: file_content_string = file_content_string[:MAX_CHARS] + f'[...File "{file_path}" truncated at 10000 characters]'

        return file_content_string

    except Exception as e:
        return f"Error: {e}"