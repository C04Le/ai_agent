import os
import sys
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python import schema_run_python_file
from functions.write_file import schema_write_file
from functions.call_function import call_function

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file
    ]
)

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

def main():
    load_dotenv()

    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I fix the calculator?"')
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)

    if verbose:
        print(f"User prompt: {user_prompt}\n")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]
    # python
    for _ in range(20):
        try:
            response = generate_content(client, messages, verbose)

            # append model messages
            for cand in response.candidates:
                if cand.content:
                    messages.append(cand.content)

            # if the model requested tools, don't finish yet
            if response.function_calls:
                continue  # next loop: model will see tool_msg we appended

            # otherwise, we have final text
            if response.text:
                print(response.text)
                break
        except Exception as e:
            print(f"Error encountered: {e}")
            break


def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )
    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)

    cand = response.candidates[0] if response.candidates else None
    content = cand.content if cand and cand.content else None

    if content and content.parts:
        for part in content.parts:
            if part.function_call:
                fn = part.function_call
                print(f"- Calling function: {fn.name}")
                function_call_result = call_function(function_call_part=fn, verbose=verbose)

                def to_json_safe(x):
                    if isinstance(x, tuple):
                        return [to_json_safe(i) for i in x]
                    if isinstance(x, list):
                        return [to_json_safe(i) for i in x]
                    if isinstance(x, dict):
                        return {str(k): to_json_safe(v) for k, v in x.items()}
                    if isinstance(x, (str, int, float, bool)) or x is None:
                        return x
                    return str(x)

                payload = function_call_result.parts[0].function_response.response  #type: ignore

                # unwrap {"..._response": {...}}
                if isinstance(payload, dict) and len(payload) == 1:
                    k = next(iter(payload))
                    if k.endswith("_response"):
                        payload = payload[k]

                # unwrap {"result": [ { ... } ]} -> { ... } when it's a single item
                if isinstance(payload, dict) and "result" in payload and isinstance(payload["result"], list) and len(payload["result"]) == 1 and isinstance(payload["result"][0], dict):
                    payload = payload["result"][0]

                tool_msg = types.Content(
                    role="user",
                    parts=[types.Part(function_response=types.FunctionResponse(
                        name=fn.name,
                        id=getattr(fn, "id", None),
                        response=payload,
                    ))],
                )
                messages.append(tool_msg)
    return response

if __name__ == "__main__":
    main()