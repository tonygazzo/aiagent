import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import sys
from functions.get_files_info import *
from functions.get_file_content import *
from functions.run_python_file import *
from functions.write_file import *

def main():
    if len(sys.argv) <= 1:
        print("No argument provided")
        sys.exit(1)
    user_prompt = sys.argv[1]
    verbose = False
    if len(sys.argv) >= 3:
        if sys.argv[2] == "--verbose": verbose = True

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )


    model_name = "gemini-2.0-flash-001"
    system_prompt = system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    counter = 0
    while True:
        counter += 1
        response = client.models.generate_content(
            model=model_name,
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            ),
        )

        for rc in response.candidates:
            messages.append(rc.content)

        if response.function_calls != None and len(response.function_calls) > 0:
            for fc in response.function_calls:
                print(f"Calling function: {fc.name}({fc.args})")
                result = call_function(fc)
                try:
                    r = result.parts[0].function_response.response
                    if verbose:
                        print(f"-> {r}")
                    next_prompt = f"Here's the result of {fc.name}: {r}"
                    messages.append(
                        types.Content(role="user", parts=[types.Part(text=next_prompt)])
                    )
                except Exception as e:
                    raise e
                    break
        else:
            print(response.text)
            if verbose:
                print(f"User prompt: {user_prompt}")
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
            break
        if counter > 20:
            break


def call_function(function_call_part, verbose=False):
    functions = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file
    }

    function_name = function_call_part.name
    function_args = function_call_part.args
    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    working_directory = "./calculator/"
    fn = functions.get(function_name, None)
    if fn is None:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    function_result = fn(working_directory, **function_args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )

if __name__ == "__main__":
    main()
