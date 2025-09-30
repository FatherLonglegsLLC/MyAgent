from os.path import abspath, join, isdir, getsize, sep
from os import listdir
import os

from google.genai import types


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    try:
        abs_root = abspath(working_directory)
        abs_target = abspath(join(working_directory, directory))

        if not (abs_target == abs_root or abs_target.startswith(abs_root + sep)):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not isdir(abs_target):
            return f'Error: "{directory}" is not a directory'

        lines = []
        for item in listdir(abs_target):
            item_path = join(abs_target, item)
            try:
                size = getsize(item_path)
                dir_flag = isdir(item_path)
                lines.append(f"- {item}: file_size={size} bytes, is_dir={dir_flag}")
            except Exception as e:
                return f"Error: {e}"

        return "\n".join(lines)
    except Exception as e:
        return f"Error: {e}"