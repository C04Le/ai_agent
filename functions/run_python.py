import os
import subprocess
import sys
from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    args = list(args or [])
    try:
        wd_abs = os.path.abspath(working_directory)
        file_abs = os.path.abspath(os.path.join(wd_abs, file_path))

        # must be inside working dir
        if not file_abs.startswith(wd_abs + os.sep):
            return {"path": file_path, "args": args, "error": f'Cannot execute "{file_path}" outside working directory'}

        if not os.path.isfile(file_abs):
            return {"path": file_path, "args": args, "error": f'File "{file_path}" not found'}

        if not file_path.endswith(".py"):
            return {"path": file_path, "args": args, "error": f'"{file_path}" is not a Python file'}

        cp = subprocess.run(
            [sys.executable, file_path, *args],
            cwd=wd_abs,
            timeout=30,
            capture_output=True,
            text=True,
        )
        return {
            "path": file_path,
            "args": args,
            "stdout": cp.stdout,
            "stderr": cp.stderr,
            "exit_code": cp.returncode,
        }

    except Exception as e:
        return {"path": file_path, "args": args, "error": f"{e}"}
        
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a specified puthon file, within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(type=types.Type.STRING),
            "args": types.Schema(type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING)),
        },
    )
)