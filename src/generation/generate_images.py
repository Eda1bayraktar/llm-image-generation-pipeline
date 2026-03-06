import os
import pandas as pd
import requests
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional, Dict, Any

load_dotenv()

# Image generation API configuration
IMAGE_API_KEY = os.getenv("IMAGE_API_KEY")
IMAGE_API_URL = os.getenv("IMAGE_API_URL")

def generate_image_api_call(
    prompt: str,
    aspect_ratio: str = "1:1",
    output_format: str = "png"
) -> Dict[str, Any]:
    """ Generate an image using your image generation API.
     TODO: Replace this with your actual API integration
    (DALL-E, Stable Diffusion, Midjourney, etc.)"""
    
    # Example for DALL-E (uncomment and modify):
    # import openai
    # size_map = {"1:1": "1024x1024", "16:9": "1792x1024", "3:4": "1024x1792"}
    # client = openai.OpenAI(api_key=IMAGE_API_KEY)
    # response = client.images.generate(
    #     model="dall-e-3",
    #     prompt=prompt,
    #     size=size_map.get(aspect_ratio, "1024x1024"),
    #     n=1
    # )
    # return {"image_url": response.data[0].url}
    
    print(f"⚠️  Image generation API not implemented")
    print(f"    Prompt: {prompt[:100]}...")
    return {"error": "Image API integration required"}



def run_image_generation(output_dir):
    input_csv = os.path.join(output_dir, "llm_generated_prompts.csv")
    df = pd.read_csv(input_csv)

    image_results = []
    aspect_ratios = ["1:1", "16:9", "3:4"]

    for _, row in df.iterrows():
        brand = row["Brand"]
        model = row["Model"]

        for i in range(1, 5):
            prompt_text = row.get(f"Prompt_{i}", "")
            if not isinstance(prompt_text, str) or not prompt_text.strip():
                continue

            for ratio in aspect_ratios:
                try:
                    print(f"🔄Generating image: {brand} | {model} | Prompt_{i} | Oran: {ratio}")
                    result = generate_image_api_call(
                        prompt=prompt_text,
                        aspect_ratio=ratio,
                        output_format="png"
                    )

                    image_url = None
                    if "image_url" in result:
                        image_url = result["image_url"]
                    elif "images" in result and isinstance(result["images"], list):
                        image_entry = result["images"][0]
                        if isinstance(image_entry, dict) and "url" in image_entry:
                            image_url = image_entry["url"]

                    if image_url:
                        folder_path = Path(output_dir) / "images" / brand.replace(" ", "_")
                        folder_path.mkdir(parents=True, exist_ok=True)

                        file_name = f"prompt{i}_{model.replace('/', '-')}_ratio_{ratio.replace(':', 'x')}.png"
                        file_path = folder_path / file_name

                        img_data = requests.get(image_url).content
                        with open(file_path, "wb") as f:
                            f.write(img_data)

                    image_results.append({
                        "Brand": brand,
                        "Model": model,
                        "Prompt_Number": i,
                        "Aspect_Ratio": ratio,
                        "Prompt": prompt_text,
                        "Image_URL": image_url,
                        "Saved_To": str(file_path) if image_url else ""
                    })

                except Exception as e:
                    print(f"❌ Error: {e}")
                    with open(os.path.join(output_dir, "image_generation_errors.txt"), "a", encoding="utf-8") as log_file:
                        log_file.write(f"{brand} | {model} | Prompt_{i} | Ratio: {ratio} | Error: {str(e)}\n")


    df_images = pd.DataFrame(image_results)
    df_images.to_csv(os.path.join(output_dir, "llm_generated_images.csv"), index=False)

    print("✅ All images generated and saved.")
