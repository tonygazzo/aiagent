from google.genai import types
import os

def write_file(working_directory, file_path, content):
    try: 
        working_directory = os.path.abspath(working_directory)
        full_path = os.path.join(working_directory, file_path)
        full_path = os.path.abspath(full_path)
        if not full_path.startswith(working_directory):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if not os.path.exists(full_path):
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w") as f: 
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {e}"

schema_write_file = types.FunctionDeclaration(
    name="write_file", description="Writes the vanlue of the argument 'content' to the file specified by the argument 'file_path'",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Specifies the file where the 'content' argument's value will be written",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="This value passed by this argument will be written into the file specified by the 'file_path' argument"
            ),
        },
    ),
)
