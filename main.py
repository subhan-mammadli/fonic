import argparse
import os
from dotenv import load_dotenv
from sys import exit

from src.ai import generate, openai
from src.search import locate, extract, concatenate


def main():
    args = parse_args()
    if args.init:
        init_token(args.init)
    
    code_file, function_name = args.file, args.name

    try:
        start, end = locate(code_file, function_name)
    except FileNotFoundError:
        exit("File Not Found")
        
    lines = extract(code_file, start, end)
    code = concatenate(lines)
    api_key, prompt = ai()

    try:
        name = generate(api_key, prompt, code)
    except openai.OpenAIError:
        exit("Invalid token. Use: python main.py --init VALID_TOKEN")

    print(name)

def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument("file", nargs="?", help="File to search in")
    parser.add_argument("name", nargs="?", help="Function name")

    parser.add_argument("--init", help="Enter Github OpenAI key", type=str)

    args = parser.parse_args()

    if args.init and (args.file or args.name):
        parser.error("Do not use positional args with --init")

    if not args.init:
        if not args.file or not args.name:
            parser.error("Usage: fonic FILE FUNCTION_NAME")

    return args

def ai():
    load_dotenv()
    api_key = os.getenv("GITHUB_TOKEN")
    if not api_key:
        exit("Github token is not found. Enter one: fonic --init TOKEN_HERE")
    try:
        with open("prompt.txt", "r") as file:
            prompt = file.read()
    except FileNotFoundError:
        exit("Prompt file is not found.")

    return (api_key, prompt)

def init_token(token: str):
    with open(".env", "w") as file:
        file.write(f"GITHUB_TOKEN={token}")
    exit("Token saved to .env")


        
    

if __name__ == "__main__":
    main()