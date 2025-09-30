from os.path import abspath, join, exists, dirname, sep, isdir
from os import makedirs

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Can create a directory and file in the working directory and write content into the file, or overwrite an existing file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Can create a directory and file in the working directory and write content into the file, or overwrite an existing file.",
            ),
        },
    ),
)

def write_file(working_directory, file_path, content):
    try:
        abs_root = abspath(working_directory)
        abs_target = abspath(join(working_directory, file_path))

        if not (abs_target.startswith(abs_root + sep)):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        parent_dir = dirname(abs_target)

        if not exists(parent_dir):
            makedirs(parent_dir, exist_ok=True)

        if isdir(abs_target):
            return "Error: cannot write to a directory"
        
        with open(abs_target, "w") as f:
            f.write(content)

            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {e}"    



