import os
from google.genai import types

def write_file(working_directory, file_path, content):
    try:
        # Get absolute path of the working directory
        working_directory_absolute = os.path.abspath(working_directory)
        
        # Get absolute path of the file path
        file_path_absolute = os.path.abspath(os.path.join(working_directory_absolute, file_path))

        # Check if the file_path is an absolute path and if it resides within the working directory
        if os.path.isabs(file_path) and not file_path_absolute.startswith(working_directory_absolute + os.sep):
            return {"path": file_path, "error": f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'}
        
        # Check if the file path is within the working directory
        if not file_path_absolute.startswith(working_directory_absolute + os.sep):
            return {"path": file_path, "error": f'Cannot write to "{file_path}" outside working directory'}
        
        # Check if the directory exists, if not create it
        directory_path = os.path.dirname(file_path_absolute)
        if not os.path.exists(directory_path):
            try:
                os.makedirs(directory_path)
            except Exception as e:
                return {"path": file_path, "error": f'Error creating directory: {e}'}

        # Write content to the file
        with open(file_path_absolute, 'w') as file:
            n = file.write(content)
        return {"path": file_path, "bytes_written": int(n)}
            
    except Exception as exc:
        return {"path": file_path, "error": f'Error: {exc}'}
    
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrites the contents of a file, in the working directory, with new specified content. If file doesn't exist creates the appropriate directory/file and writes the contents",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to write/overwrite, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The new content to write to the file.",
            ),
        },
    ),
)