# Generative AI Benchmark for Brand Advertisement Image Creation

This project benchmarks multiple large language models (LLMs) and image generation systems for creating brand-style advertisement visuals.
It was originally developed as part of an AI experimentation pipeline to evaluate how different generative models perform when producing marketing images aligned with brand identity.

The pipeline combines **brand identity extraction, persona modeling, prompt engineering, image generation, and output comparison** to analyze how generative models interpret brand concepts.

**Note:** Some parts of the original experiment have been anonymized or simplified for public release. Only a subset of example outputs is included.

---

## Project Overview

The goal of this project is to explore how generative AI models can produce marketing visuals that align with specific brand identities.

The pipeline works in four main stages:

1. **Brand Identity Modeling** — Each brand is described using structured information (positioning, products, target audience, etc.)
2. **Persona Modeling** — A marketing persona is defined for each brand to guide tone, aesthetics, and audience targeting
3. **Prompt Generation** — Prompts are generated using the brand identity and persona information
4. **Image Generation & Benchmarking** — Prompts are sent to different generative models to produce advertisement-style visuals, which are then compared across models

---

## Project Structure

llm_benchmarking/
├── data/
│   ├── brand_identity_results_TEST.csv
│   ├── brand_info.py
│   └── persona_info.py
├── outputs/
│   ├── comparison tables/
│   │   ├── edited_tables/
│   │   └── original tables/          ← on Google Drive (see below)
│   └── images/
│       ├── edited/editing_prompts/example/
│       └── original_generation/
│           ├── Günaydın/
│           ├── IKEA/
│           ├── Lancôme/
│           ├── Lindt/
│           ├── Loewe/
│           └── Zadig & Voltaire/
├── scripts/
│   └── run_pipeline.py
├── src/
│   ├── editing/
│   │   ├── edit_images.py
│   │   └── edited_image_comparison.py
│   ├── evaluation/
│   │   └── image_comparison.py
│   ├── generation/
│   │   └── generate_images.py
│   └── prompting/
│       └── generate_prompts.py
├── .env.sample
├── .gitignore
├── README.md
└── requirements.txt


---

## Evaluated Models

The benchmarking pipeline supports multiple LLM providers. Example models tested include:

- GPT-4o
- GPT-4o Mini
- Claude 3.5 Sonnet
- Gemini Pro 1.5
- DeepSeek R1
- LLaMA 3.1 70B

**Note:** This public version does not include proprietary API credentials or organization-linked provider access. To run live generations, you must supply your own API keys.

---

## Example Brands

The public version uses the following brands ,picked randomly, as inputs:

- Loewe
- Lancôme
- Lindt
- IKEA
- Günaydın
- Zadig & Voltaire

---
## Example Outputs

Full comparison table PDFs are available here:
[View Output PDFs on Google Drive](https://drive.google.com/drive/folders/1_pqdQLt8vkNhHJJrkhekiCycKDWha-eF?usp=drive_link)


## Setup & Installation

**Requirements:** Python 3.9+

1. Clone the repository:
   git clone https://github.com/your-username/llm_benchmarking.git
   cd llm_benchmarking

2. Install dependencies:
   pip install -r requirements.txt

3. Configure your API credentials (see [API Configuration](#api-configuration) below).

---

## Usage

Run the full pipeline with:
python scripts/run_pipeline.py


This will execute all four stages in sequence: brand modeling → persona generation → prompt creation → image generation.

Individual modules can also be run independently from the `src/` directory if you want to test or rerun a specific stage.

---

## API Configuration

This repository does not include API credentials. To enable live generation, create a `.env` file in the project root based on the provided `.env.sample`:

LLM_API_KEY=your_api_key_here
LLM_API_URL=https://your-provider-endpoint


---

## Pipeline Flow

Brand Identity
      ↓
Persona Modeling
      ↓
Prompt Generation
      ↓
Image Generation
      ↓
Model Benchmarking