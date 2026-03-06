"""
Main pipeline runner for LLM Brand Image Benchmark.

Executes the complete workflow:
1. Generate prompts using LLMs
2. Generate images from prompts
3. Create comparison visualizations
"""

import os
from src.generate_prompts import run_prompt_generation
from src.generate_images import run_image_generation
from src.image_comparison import run_compare_tables


def run_full_pipeline(output_dir="outputs"):
    """
    Run the complete image generation and comparison pipeline.
    
    Args:
        output_dir: Directory for all outputs
    """
    os.makedirs(output_dir, exist_ok=True)

    print("=" * 60)
    print("LLM Brand Image Benchmark Pipeline")
    print("=" * 60)

    print("\n Step 1: Generating prompts with LLMs...")
    print("-" * 60)
    run_prompt_generation(output_dir)

    print("\n Step 2: Generating images from prompts...")
    print("-" * 60)
    run_image_generation(output_dir)

    print("\n Step 3: Creating comparison visualizations...")
    print("-" * 60)
    run_compare_tables(output_dir)

    print("\n" + "=" * 60)
    print(" Pipeline complete!")
    print("=" * 60)
    print(f"\nResults saved to: {output_dir}/")
    print(f"  - Prompts: {output_dir}/llm_generated_prompts.csv")
    print(f"  - Images: {output_dir}/images/")
    print(f"  - Comparisons: {output_dir}/comparison_tables/")


def run_prompts_only(output_dir="outputs"):
    """
    Generate prompts only (no image generation).
    
    Useful for testing LLM configurations.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    print("=" * 60)
    print("Generating Prompts Only")
    print("=" * 60)
    
    run_prompt_generation(output_dir)
    
    print(f"\n✅ Prompts saved to: {output_dir}/llm_generated_prompts.csv")


def run_images_only(output_dir="outputs"):
    """
    Generate images from existing prompts.
    
    Requires llm_generated_prompts.csv to exist.
    """
    print("=" * 60)
    print("Generating Images Only")
    print("=" * 60)
    
    run_image_generation(output_dir)
    
    print(f"\n✅ Images saved to: {output_dir}/images/")


def run_comparisons_only(output_dir="outputs"):
    """
    Create comparison visualizations from existing images.
    
    Requires llm_generated_images.csv to exist.
    """
    print("=" * 60)
    print("Creating Comparison Tables Only")
    print("=" * 60)
    
    run_compare_tables(output_dir)
    
    print(f"\n✅ Comparisons saved to: {output_dir}/comparison_tables/")


if __name__ == "__main__":
    # Run the full pipeline
    run_full_pipeline("outputs")
    
    # To run individual steps, comment out the line above and uncomment one below:
    # run_prompts_only("outputs")
    # run_images_only("outputs")
    # run_comparisons_only("outputs")