import os
from google.genai import types

def get_files_info(working_directory, directory=None):
    try:
        working_directory_absolute = os.path.abspath(working_directory)
        joined_directory = os.path.join(working_directory_absolute, directory) # type: ignore
        directory_absolute = os.path.abspath(joined_directory)

        if not directory_absolute.startswith(working_directory_absolute):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(directory_absolute): # type: ignore
            return f'Error: "{directory}" is not a directory'
        
        directory_contents = os.listdir(directory_absolute)
        files_string = ''

        for file in directory_contents:
            file_path = os.path.join(directory_absolute, file)
            file_size = os.path.getsize(file_path)
            is_dir = os.path.isdir(file_path)
            files_string += f'- {file}: file_size={file_size} bytes, is_dir={is_dir}\n'

        return files_string.strip("\n")
    
    except Exception as exc:
        return f'Error: {exc}'
    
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