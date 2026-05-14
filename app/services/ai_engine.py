import torch
from PIL import Image
from transformers import (
    BlipProcessor,
    BlipForConditionalGeneration,
    AutoTokenizer,
    AutoModelForSeq2SeqLM
)
from sentence_transformers import SentenceTransformer, util
import io
import asyncio
from typing import Dict, Any

# ---------------- GLOBAL MODELS ----------------
models = {}

def load_models():
    print("Loading AI Models...")

    # Image Captioning
    models["processor"] = BlipProcessor.from_pretrained(
        "Salesforce/blip-image-captioning-large"
    )
    models["vision_model"] = BlipForConditionalGeneration.from_pretrained(
        "Salesforce/blip-image-captioning-large"
    )

    # LLM Reasoning
    models["tokenizer"] = AutoTokenizer.from_pretrained("google/flan-t5-large")
    models["llm_model"] = AutoModelForSeq2SeqLM.from_pretrained("google/flan-t5-large")

    # 🔥 Semantic Model (NEW)
    models["semantic_model"] = SentenceTransformer("all-MiniLM-L6-v2")

    print("All AI models loaded successfully.")

# ---------------- IMAGE CAPTION ----------------
def generate_caption(image_bytes: bytes) -> str:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    processor = models["processor"]
    model = models["vision_model"]

    inputs = processor(image, return_tensors="pt")
    output = model.generate(**inputs)
    return processor.decode(output[0], skip_special_tokens=True)

# ---------------- SEMANTIC MATCH ----------------
def semantic_match(product_name: str, description: str) -> float:
    model = models["semantic_model"]

    emb1 = model.encode(product_name, convert_to_tensor=True)
    emb2 = model.encode(description, convert_to_tensor=True)

    score = util.cos_sim(emb1, emb2).item()
    return score

# ---------------- FINAL VERIFICATION ----------------
def verify_product_logic(caption: str, product_info: Dict[str, Any]) -> Dict[str, Any]:
    tokenizer = models["tokenizer"]
    llm_model = models["llm_model"]

    product_name = product_info.get("productName", "")
    description = product_info.get("description", "")

    # ---- 1️⃣ Semantic score (CRITICAL FIX)
    semantic_score = semantic_match(product_name, description)
    semantic_pass = semantic_score > 0.35

    # ---- 2️⃣ Image reasoning (existing logic)
    prompt = f"""
    Image content: {caption}
    Product description: {description}

    Question:
    Does the image reasonably match the product description?
    Answer Yes or No with one sentence explanation.
    """

    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = llm_model.generate(inputs["input_ids"], max_length=80)
    llm_response = tokenizer.decode(outputs[0], skip_special_tokens=True)

    image_pass = llm_response.lower().startswith("yes")

    # ---- 3️⃣ FINAL DECISION
    matched = semantic_pass and image_pass

    explanation = (
        f"Semantic similarity score: {semantic_score:.2f}. "
        f"Image check: {'Passed' if image_pass else 'Failed'}. "
        f"LLM response: {llm_response}"
    )

    return {
        "matchedStatus": matched,
        "description": explanation
    }

# ---------------- ASYNC ENTRY ----------------
async def run_verification(image_bytes: bytes, product_info: Dict[str, Any]):
    loop = asyncio.get_running_loop()

    caption = await loop.run_in_executor(None, generate_caption, image_bytes)
    result = await loop.run_in_executor(
        None, verify_product_logic, caption, product_info
    )

    return result
