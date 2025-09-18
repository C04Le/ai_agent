import os
from google.genai import types

def get_files_info(working_directory, directory=None):
    try:
        working_directory_absolute = os.path.abspath(working_directory)

        directory = directory or "."  # default to working dir
        joined_directory = os.path.join(working_directory_absolute, directory)
        directory_absolute = os.path.abspath(joined_directory)

        if not directory_absolute.startswith(working_directory_absolute):
            return {"directory": directory, "error": f'Error: Cannot list "{directory}" as it is outside the permitted working directory'}

        if not os.path.isdir(directory_absolute):
            return {"directory": directory, "error": f'Error: "{directory}" is not a directory'}

        entries = []
        for name in os.listdir(directory_absolute):
            p = os.path.join(directory_absolute, name)
            entries.append({
                "name": name,
                "is_dir": os.path.isdir(p),
                "size": os.path.getsize(p) if os.path.isfile(p) else 0,
            })

        return {"directory": directory, "entries": entries}

    except Exception as exc:
        return {"directory": directory or ".", "error": f"Error: {exc}"}
    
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