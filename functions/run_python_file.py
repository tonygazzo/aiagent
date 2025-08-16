from google.genai import types
import os
import subprocess

def run_python_file(working_directory, file_path, args=[]):
    try:
        working_directory = os.path.abspath(working_directory)
        full_path = os.path.join(working_directory, file_path)
        full_path = os.path.abspath(full_path)
        if not full_path.startswith(working_directory):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(full_path):
            return f'Error: File "{file_path}" not found'
        if file_path.split(".")[-1] != "py":
            return f'Error: "{file_path}" is not a Python file'
        target_directory = os.path.dirname(full_path)
        print(f"**** {full_path} ****")
        result = subprocess.run([full_path, *args], text=True, cwd=target_directory, timeout=30, capture_output=True)
        output_string = f'STDOUT:\n{result.stdout}STDERR: {result.stderr}'
        if result.stdout == None and result.stderr == None:
            output_string = "No output produced."
        return_code = result.returncode
        if result.returncode != 0:
            output_string += f"\nProcess exited with code {result.returncode}"
        return output_string
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs the python file specified by file_path with the arguments given as args",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Specifies the python file that will be executed",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="List of the arguments that will be passed to the python file that will be executed"
            ),
        },
    ),
)
