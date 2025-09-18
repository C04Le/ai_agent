import os
from functions.config import MAX_CHARS
from google.genai import types

def get_file_content(working_directory, file_path):
    # Get absolute path of the working directory
    working_directory_absolute = os.path.abspath(working_directory)
    # Get absolute path of the file path
    file_path_absolute = os.path.abspath(os.path.join(working_directory, file_path))

    # Check if the file path is within the working directory
    if not file_path_absolute.startswith(working_directory_absolute):
        return {"path": file_path, "error": f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'}
    
    # Check if the file exists and is a regular file
    if not os.path.isfile(file_path_absolute):  # type: ignore
        return {"path": file_path, "error":f'Error: File not found or is not a regular file: "{file_path}"'}
    
    try:
        # Open the file using the absolute path
        with open(file_path_absolute, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if len(file_content_string) == MAX_CHARS:
                file_content_string += f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters].'  # Updated truncation message
            return {"path": file_path, "content": file_content_string}
    except Exception as e:
        return {"path": file_path, "error": str(e)}

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns a string with the content of a specified file, within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read, relative to the working directory.",
            ),
        },
    ),
)