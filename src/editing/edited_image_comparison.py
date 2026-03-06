import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
#import matplotlib.image as mpimg
from PIL import Image
import os


# def combine_images_with_spacing(images, spacing=20, bg_color=255):
#     valid_images = [img for img in images if img is not None]
#     if not valid_images:
#         return None

#     max_height = max(img.shape[0] for img in valid_images)
#     total_width = sum(img.shape[1] for img in valid_images) + spacing * (len(valid_images) - 1)
#     combined = np.ones((max_height, total_width, 3), dtype=np.uint8) * bg_color

#     center_of_canvas = total_width // 2
#     widths = [img.shape[1] for img in valid_images]
#     total_image_width = sum(widths) + spacing * (len(widths) - 1)
#     start_x = center_of_canvas - (total_image_width // 2)

#     current_x = start_x
#     for img in valid_images:
#         h, w = img.shape[:2]
#         y_offset = (max_height - h) // 2
#         combined[y_offset:y_offset + h, current_x:current_x + w] = img
#         current_x += w + spacing

#     return combined


def run_editing_compare_tablo(csv_path="editing_stock_image_v1/llm_image_editing_prompts_v1.csv", output_dir="editing_stock_image_v1"):
    print("CORRECT FILE")
    file = pd.read_csv(csv_path)

    models = file["Model"].unique()
    images = file["Image_ID"].unique()
    prompts = ["Prompt_1", "Prompt_2", "Prompt_3", "Prompt_4"]

    output_dir_tables = os.path.join(output_dir, "Tablolar")
    os.makedirs(output_dir_tables, exist_ok=True)

    for image in images:
        fig, axes = plt.subplots(len(models), len(prompts) + 2, figsize=((len(prompts) + 2) * 5, len(models) * 5))
        fig.suptitle(f"{image} – LLM Image Editing Comparison", fontsize=18)

        for row_idx, model in enumerate(models):
            # Leftmost: model name
            model_ax = axes[row_idx, 0]
            model_ax.text(0.5, 0.5, model, ha='center', va='center', fontsize=11)
            model_ax.axis("off")

            # Second column: original image
            original_ax = axes[row_idx, 1]
            original_ax.axis("off")
            original_path = os.path.join(output_dir, "images", f"{image}.png")
            if os.path.exists(original_path):
                img = Image.open(original_path).convert("RGB")
                original_ax.imshow(img)
            else:
                original_ax.text(0.5, 0.5, "Original\nnot found", ha="center", va="center")

            # Next columns: edited images per prompt
            for col_idx, prompt_num in enumerate(prompts):
                ax = axes[row_idx, col_idx + 2]
                ax.axis("off")

                img_filename = f"{image}/{model.replace('/', '-')}_{prompt_num.lower().replace('_', '')}_edited.png"
                full_path = os.path.join(output_dir, "edited_images", img_filename)
                #print(full_path)
                

                # Try to get prompt text
                try:
                    prompt_text = file[
                        (file["Image_ID"] == image) &
                        (file["Model"] == model)
                    ].iloc[0][prompt_num]
                except IndexError:
                    prompt_text = "(Prompt not found)"

                if os.path.exists(full_path):
                    img = Image.open(full_path).convert("RGB")
                    ax.imshow(img)
                    ax.text(0.5, -0.1, prompt_text, ha="center", va="top", fontsize=8, wrap=True, transform=ax.transAxes)
                else:
                    ax.text(0.5, 0.5, "No image", ha="center", va="center")
                    ax.text(0.5, -0.1, prompt_text, ha="center", va="top", fontsize=8, wrap=True, transform=ax.transAxes)

                if row_idx == 0:
                    ax.set_title(f"{prompt_num}", fontsize=10)

            if row_idx == 0:
                model_ax.set_title("MODEL", fontsize=12)
                original_ax.set_title("ORIGINAL", fontsize=12)

        plt.tight_layout(rect=[0, 0, 1, 0.95])
        output_path = os.path.join(output_dir_tables, f"{image.replace(' ', '_')}.pdf")
        plt.savefig(output_path, dpi=1000)
        plt.close()
        print(f"✅ PDF saved: {output_path}")
