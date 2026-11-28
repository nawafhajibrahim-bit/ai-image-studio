from pathlib import Path
from typing import Dict, List

MODEL_CATALOG: List[dict] = [
    {
        "id": "dreamshaper8",
        "name": "DreamShaper 8 (SD 1.5)",
        "filename": "DreamShaper_8_pruned.safetensors",
        "kind": "generation",
        "size_label": "2.0 GB",
        "min_vram_gb": 4,
        "recommended": True,
        "url": "https://huggingface.co/Lykon/DreamShaper/resolve/main/DreamShaper_8_pruned.safetensors",
        "desc_ar": "متوازن وسريع وممتاز للصور الواقعية والخيالية والفنية (مناسب جداً لكروت 4-8 GB).",
        "desc_en": "Fast & versatile all-rounder for photorealistic, fantasy, and artistic images (ideal for 4-8 GB VRAM).",
    },
    {
        "id": "realistic_vision_6",
        "name": "Realistic Vision V6.0 B1 (SD 1.5)",
        "filename": "Realistic_Vision_V6.0_NV_B1_fp16.safetensors",
        "kind": "generation",
        "size_label": "2.0 GB",
        "min_vram_gb": 4,
        "recommended": False,
        "url": "https://huggingface.co/SG161222/Realistic_Vision_V6.0_B1_noVAE/resolve/main/Realistic_Vision_V6.0_NV_B1_fp16.safetensors",
        "desc_ar": "متخصص في الصور الفوتوغرافية الواقعية والبورتريه بدقة عالية.",
        "desc_en": "Specialized in photorealistic photography and lifelike portraits.",
    },
    {
        "id": "anything_v5",
        "name": "Anything V5 (Anime / SD 1.5)",
        "filename": "AnythingV5Ink_ink.safetensors",
        "kind": "generation",
        "size_label": "2.0 GB",
        "min_vram_gb": 4,
        "recommended": False,
        "url": "https://huggingface.co/stablediffusionapi/anything-v5/resolve/main/anything-v5-PrtRE.safetensors",
        "desc_ar": "متخصص في رسوم الأنمي والمانجا والرسومات ثنائية الأبعاد.",
        "desc_en": "Specialized in anime, manga, and 2D illustration styles.",
    },
    {
        "id": "sdxl_turbo",
        "name": "SDXL Turbo 1.0 (FP16)",
        "filename": "sd_xl_turbo_1.0_fp16.safetensors",
        "kind": "generation",
        "size_label": "6.5 GB",
        "min_vram_gb": 8,
        "recommended": False,
        "url": "https://huggingface.co/stabilityai/sdxl-turbo/resolve/main/sd_xl_turbo_1.0_fp16.safetensors",
        "desc_ar": "نموذج SDXL سريع جداً (يحتاج 4-8 خطوات فقط، يفضل 8 GB VRAM فأكثر).",
        "desc_en": "Ultra-fast SDXL model (4-8 steps, requires 8+ GB VRAM).",
    },
    {
        "id": "upscaler_4x",
        "name": "4x-UltraSharp (ESRGAN Upscaler)",
        "filename": "4x-UltraSharp.pth",
        "kind": "upscaler",
        "size_label": "64 MB",
        "min_vram_gb": 4,
        "recommended": True,
        "url": "https://huggingface.co/uwg/upscaler/resolve/main/ESRGAN/4x-UltraSharp.pth",
        "desc_ar": "نموذج تكبير الصور 4 أضعاف بالذكاء الاصطناعي مع الحفاظ على الحدة والتفاصيل.",
        "desc_en": "4x AI image upscaler that sharpens details cleanly.",
    },
]


def get_catalog_with_status(models_dir: Path) -> List[dict]:
    result = []
    for item in MODEL_CATALOG:
        path = models_dir / item["filename"]
        entry = dict(item)
        entry["installed"] = path.is_file() and path.stat().st_size > 1024 * 1024
        entry["actual_size_mb"] = round(path.stat().st_size / (1024 * 1024)) if path.is_file() else 0
        result.append(entry)
    return result


def get_local_generation_models(models_dir: Path) -> List[str]:
    exts = {".safetensors", ".ckpt", ".gguf"}
    if not models_dir.exists():
        return []
    return sorted([p.name for p in models_dir.iterdir() if p.is_file() and p.suffix.lower() in exts])


def find_catalog_item(model_id: str) -> Dict:
    for item in MODEL_CATALOG:
        if item["id"] == model_id:
            return item
    return {}
