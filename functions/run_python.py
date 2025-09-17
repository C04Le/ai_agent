import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    try:
        # Get absolute path of the working directory
        working_directory_absolute = os.path.abspath(working_directory)
        
        # Get absolute path of the file path
        file_path_absolute = os.path.abspath(os.path.join(working_directory_absolute, file_path))

        # Check if the file_path is an absolute path and if it resides within the working directory
        if os.path.isabs(file_path) and not file_path_absolute.startswith(working_directory_absolute + os.sep):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        # Check if the file path is within the working directory
        if not file_path_absolute.startswith(working_directory_absolute + os.sep):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        # Check if the file exists and is a regular file
        if not os.path.isfile(file_path_absolute):  # type: ignore
            return f'Error: File "{file_path}" not found.'
        
        # Check if the file ends with .py
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'
        
        try:
            completed_process = subprocess.run(["python", file_path_absolute, *args], timeout=30, capture_output=True, text = True)
            stdout = completed_process.stdout
            stderr = completed_process.stderr
            returncode = completed_process.returncode
            
            if returncode != 0:
                return f'STDOUT: {stdout}\nSTDERR: {stderr}\nProcess exited with code {returncode}'
            
            if not stdout and not stderr:
                return 'No output produced'
            return f'STDOUT:\n{stdout}\nSTDERR:\n{stderr}'

        except Exception as e:
            return f'Error: executing Python file: {e}'


    except Exception as exc:
        return f'Error: {exc}'
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a specified puthon file, within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the python file to run, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="Optional arguments to pass to the python script",
            ),
        },
    ),
)