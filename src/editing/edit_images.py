"""
Image editing module for generating AI-powered editing suggestions.

This module uses LLMs with vision capabilities to analyze images and 
suggest editing improvements.
"""

import requests
import os
import pandas as pd
import json
import json5
from dotenv import load_dotenv
from src.generate_prompts import clean_and_parse_output, safe_load_template 
import base64
import mimetypes
import re
from pathlib import Path

# Load environment variables
load_dotenv()

# LLM API configuration (for vision models)
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_API_URL = os.getenv("LLM_API_URL")

# Models evaluated for image editing suggestions
models = [
    "openai/gpt-4o",
    "openai/gpt-4o-mini",
    "google/gemini-pro-1.5",
    "anthropic/claude-3-5-sonnet-20241022",
    "meta-llama/llama-3.1-70b-instruct"
]


def encode_image_as_data_url(image_path):
    """Convert image file to base64 data URL for API transmission."""
    mime_type, _ = mimetypes.guess_type(image_path)
    if not mime_type:
        raise ValueError("Unsupported image type")

    with open(image_path, "rb") as f:
        image_bytes = f.read()
        base64_str = base64.b64encode(image_bytes).decode("utf-8")
        return f"data:{mime_type};base64,{base64_str}"


def generate_editing_suggestions(instruction_path, image_url, model):
    """
    Generate image editing suggestions using an LLM with vision capabilities.
    
    TODO: Implement your vision LLM API call here
    (GPT-4 Vision, Claude with vision, Gemini with vision, etc.)
    """
    
    with open(instruction_path, "r", encoding="utf-8") as f:
        instruction = f.read().strip()

    print(f"[CALL] model={model} prompt_len={len(instruction)}")
    
    # TODO: Replace with your vision LLM API
    # Example for GPT-4 Vision:
    # import openai
    # client = openai.OpenAI(api_key=LLM_API_KEY)
    # response = client.chat.completions.create(
    #     model="gpt-4-vision-preview",
    #     messages=[
    #         {
    #             "role": "user",
    #             "content": [
    #                 {"type": "text", "text": instruction},
    #                 {"type": "image_url", "image_url": {"url": image_url}}
    #             ]
    #         }
    #     ]
    # )
    # return {"output": response.choices[0].message.content}
    
    print("⚠️  Vision LLM API not implemented")
    return {"error": "Vision API integration required"}


def run_image_editing(image_dir, instruction_path, output_dir, output_filename):
    """
    Generate editing suggestions for all images using various LLMs.
    
    Args:
        image_dir: Directory containing input images
        instruction_path: Path to prompt template file
        output_dir: Output directory for results CSV
        output_filename: Name of output CSV file
    """
    os.makedirs(output_dir, exist_ok=True)

    # Group images by base name
    groups = {}
    for filename in os.listdir(image_dir):
        if not filename.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            continue
        name, _ = os.path.splitext(filename)
        m = re.match(r"(.+?)_pair\d+$", name)
        group_name = m.group(1) if m else name
        groups.setdefault(group_name, []).append(os.path.join(image_dir, filename))

    results = []
    for group_name, filepaths in groups.items():
        filepaths.sort()
        encoded_images = [encode_image_as_data_url(p) for p in filepaths]

        for model in models:
            retry_limit = 10
            for attempt in range(retry_limit + 1):
                try:
                    print(f"Generating: Group: {group_name} | Model: {model} | Attempt: {attempt+1}")
                    response = generate_editing_suggestions(
                        instruction_path, 
                        encoded_images[0], 
                        model
                    )

                    raw_output = response.get("output", "")
                    raw_reasoning = response.get("reasoning", "")
                    prompts = clean_and_parse_output(raw_output, "suggestions")

                    result_row = {
                        "Image_ID": group_name,
                        "Model": model,
                        "Reasoning": raw_reasoning,
                        "Attempt": attempt + 1
                    }
                    for idx, prompt in enumerate(prompts):
                        result_row[f"Prompt_{idx+1}"] = prompt.get("edit", "")
                        result_row[f"Type_{idx+1}"] = prompt.get("type", "")
                    results.append(result_row)
                    break
                    
                except Exception as e:
                    log_editing_error(group_name, model, attempt, e)
                    if attempt == retry_limit:
                        print(f"❌ {group_name} | {model} failed after {retry_limit+1} attempts.")

    df = pd.DataFrame(results)
    os.makedirs(output_dir, exist_ok=True)
    df.to_csv(os.path.join(output_dir, output_filename), index=False)

    print("✅ Done!")


def log_editing_error(group_name, model, attempt, error_message):
    """Log errors to file for debugging."""
    with open("error_log.txt", "a", encoding="utf-8") as log_file:
        log_file.write(
            f"Image group: {group_name} | Model: {model} | "
            f"Attempt: {attempt} | Error: {error_message}\n"
        )


if __name__ == "__main__":
    # Example usage
    run_image_editing(
        image_dir="inputs/images",
        instruction_path="instructions/image_editing_prompt.txt",
        output_dir="outputs",
        output_filename="editing_suggestions.csv"
    )