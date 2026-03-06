import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
#import matplotlib.image as mpimg
from PIL import Image
import os

# Every PDF is a brand, every column ia a prompt, every cell has 3 different aspect ratio images.

def combine_images_with_spacing(images, spacing=20, bg_color=255):
    valid_images = [img for img in images if img is not None]
    if not valid_images:
        return None

    max_height = max(img.shape[0] for img in valid_images)
    total_width = sum(img.shape[1] for img in valid_images) + spacing * (len(valid_images) - 1)
    combined = np.ones((max_height, total_width, 3), dtype=np.uint8) * bg_color

    center_of_canvas = total_width // 2
    widths = [img.shape[1] for img in valid_images]
    total_image_width = sum(widths) + spacing * (len(widths) - 1)
    start_x = center_of_canvas - (total_image_width // 2)

    current_x = start_x
    for img in valid_images:
        h, w = img.shape[:2]
        y_offset = (max_height - h) // 2
        combined[y_offset:y_offset + h, current_x:current_x + w] = img
        current_x += w + spacing

    return combined


def run_compare_tables(output_dir):
    input_csv = os.path.join(output_dir, "llm_generated_images.csv")
    file = pd.read_csv(input_csv)

    models = file["Model"].unique()[:10]
    prompts = [1, 2, 3, 4]
    aspect_ratios = ["1:1", "16:9", "3:4"]
    brands = file["Brand"].unique()


    output_dir_tables = os.path.join(output_dir, "comparison_tables", "original_tables") 
    os.makedirs(output_dir_tables, exist_ok=True)

    for brand in brands:
        fig, axes = plt.subplots(len(models), len(prompts) + 1, figsize=((len(prompts)+1) * 5, len(models) * 4))
        
        fig.suptitle(f"{brand} – LLM Image Comparison", fontsize=18)

        for row_idx, model in enumerate(models):
            for col_idx, prompt_num in enumerate(prompts):
                ax = axes[row_idx, col_idx] if len(models) > 1 else axes[col_idx]
                ax.axis("off")

                subset = file[
                    (file["Brand"] == brand) &
                    (file["Model"] == model) &
                    (file["Prompt_Number"] == prompt_num)
                ]

                images = []
                for ratio in aspect_ratios:
                    img_row = subset[subset["Aspect_Ratio"] == ratio]
                    if not img_row.empty:
                        path = img_row.iloc[0]["Saved_To"]
                        full_path = os.path.join(os.getcwd(), path)

                        

                        if isinstance(full_path, str) and os.path.exists(full_path):
                            img = Image.open(full_path).convert("RGB")
                            img_array = np.array(img)
                            images.append(img_array)
                        else:
                            images.append(None)
                    else:
                        images.append(None)

                combined = combine_images_with_spacing(images, spacing=20)

                if combined is None:
                    ax.text(0.5, 0.5, "No images", ha="center", va="center")
                    continue

                ax.imshow(combined)
                if row_idx == 0 and col_idx == 0:
                    axes[0, 0].set_title("MODELS", fontsize=12)
                if row_idx == 0:
                    ax.set_title(f"Prompt {prompt_num}", fontsize=10)

                if col_idx == 0:
                    axes[row_idx, col_idx].text(0.5, 0.5, model, ha='center', va='center', fontsize=11)
                    axes[row_idx, col_idx].axis("off")
                    continue

        plt.tight_layout(rect=[0, 0, 1, 0.95])
        output_path = os.path.join(output_dir_tables, f"{brand.replace(' ', '_')}.pdf")
        plt.savefig(output_path, dpi=1000)
        plt.close()
        print(f"✅ PDF saved: {output_path}")
