import requests
import os
import pandas as pd
import json
import json5
from dotenv import load_dotenv
from data.brand_info import brand_info
from data.persona_info import persona_info


try:
    # Load environment variables
    load_dotenv()
    
    API_KEY = os.getenv("LLM_API_KEY")
    API_URL = os.getenv("LLM_API_URL")
    
  

except ImportError:
    print("Warning")

# Models evaluated in the benchmarking pipeline
# Accessed via API providers (e.g. OpenRouter, OpenAI, Anthropic)
models = [
    "openai/gpt-4o",
    "openai/gpt-4o-mini",
    "google/gemini-pro-1.5",
    "deepseek/deepseek-r1",
    "anthropic/claude-3.5-sonnet",
    "meta-llama/llama-3.1-70b-instruct"
]


def safe_load_template(path):
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read()
    for field in [
        "brand_name", "brand_description", "brand_language",
        "persona_segment", "persona_description", "persona_average_age",
        "persona_gender", "persona_location", "persona_top_interests",
        "history", "editingImage"
    ]:
        raw = raw.replace("{" + field + "}", f"@@{field}@@")
    raw = raw.replace("{", "{{").replace("}", "}}")
    for field in [
        "brand_name", "brand_description", "brand_language",
        "persona_segment", "persona_description", "persona_average_age",
        "persona_gender", "persona_location", "persona_top_interests",
        "history", "editingImage"
    ]:
        raw = raw.replace(f"@@{field}@@", "{" + field + "}")
    return raw




def generate_prompts(brand_data, persona_data, model):

    template_instruction = safe_load_template("instructions/stock_image_persona_example_prompt_v4.txt")
    instruction = template_instruction.format(
        brand_name=brand_data.get('BrandName', ''),
        brand_description=brand_data.get('BrandDescription', ''),
        brand_language=brand_data.get('Language', 'English'),
        persona_segment=persona_data.get('segment', ''),
        persona_description=persona_data.get('description', ''),
        persona_average_age=str(persona_data.get('averageAge', '')),
        persona_gender=persona_data.get('gender', ''),
        persona_location=persona_data.get('location', ''),
        persona_top_interests=', '.join(persona_data.get('topInterests', []))
    )

    print(instruction)


    # TODO: Replace with your LLM API call
    # Example for OpenRouter or similar:
    # import requests
    # headers = {"Authorization": f"Bearer {API_KEY}"}
    # payload = {"model": model, "messages": [{"role": "user", "content": instruction}]}
    # response = requests.post(API_URL, headers=headers, json=payload)
    # return {"output": response.json()["choices"][0]["message"]["content"]}
    
    print("API not implemented yet! - add your LLM integration here")
    return {"error": "API integration required"}

def log_error(brand_name, model, error_message):
    with open("error_log.txt", "a", encoding="utf-8") as log_file:
        log_file.write(f"Brand: {brand_name} | Model: {model} | Error: {error_message}\n")
 


def clean_and_parse_output(output_str, prompts_field=None):
    if output_str is None or not str(output_str).strip():
        raise ValueError("Model returned empty output")

    cleaned = str(output_str).strip()

    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()
    if not cleaned:
        raise ValueError("Output became empty after fence stripping")

    try:
        data = json5.loads(cleaned)
    except Exception as e:
        raise ValueError(f"JSON parse error: {e}") from e

    if isinstance(data, list):
        if not data:
            raise ValueError("Parsed list is empty")
        return data

    if isinstance(data, dict):
        if prompts_field and prompts_field in data:
            prompts = data[prompts_field]
            if not isinstance(prompts, list) or not prompts:
                raise ValueError(f"Field '{prompts_field}' not a non-empty list")
            return prompts
        
        return data

    raise ValueError("Unexpected JSON structure: expected list or dict")


    
def is_empty_or_invalid_response(response, prompts_field):
    if not response or not isinstance(response, dict):
        return True
    output = response.get("output", "")
    if not output.strip():
        return True
    prompts = clean_and_parse_output(output, prompts_field)
    return not prompts  # if empty True 


def get_persona_for_brand(brand_name):
    for key in persona_info.keys():
        if key == brand_name:
            return persona_info[key]
    return None


def run_prompt_generation(output_dir):

    results = []

    for brand in brand_info:
        brand_name = brand["BrandName"]
        persona = get_persona_for_brand(brand_name)

        if persona is None:
            print(f"⚠️ Persona not found: {brand_name}")
            continue

        for model in models:
            retry = 10
            for attempt in range(retry + 1):
                try:
                    print(f"Generating: {brand['BrandName']} | Model: {model} | Attempt: {attempt+1}")
                    response = generate_prompts(brand, persona, model)

                    if is_empty_or_invalid_response(response, "prompts"):
                        raise ValueError("Empty or invalid response from model.")

                    raw_output = response.get("output", "")
                    raw_reasoning = response.get("reasoning", "")
                    prompts = clean_and_parse_output(raw_output, 'prompts')

                    result_row = {
                        "Brand": brand["BrandName"],
                        "Model": model,
                        "Reasoning": raw_reasoning
                    }
                    for idx, prompt in enumerate(prompts):
                        result_row[f"Prompt_{idx+1}"] = prompt.get("prompt", "")
                        result_row[f"PreviewText_{idx+1}"] = prompt.get("previewText", "")
                    results.append(result_row)
                    break  
                except Exception as e:
                    log_error(brand["BrandName"], model, f"[Attempt {attempt+1}] {str(e)}")
                    if attempt == retry:
                        print(f"{brand['BrandName']} | {model} failed after {retry+1} attempts.")


    df = pd.DataFrame(results)
    os.makedirs(output_dir, exist_ok=True)
    df.to_csv(os.path.join(output_dir, "llm_generated_prompts.csv"), index=False)

    print("Done")