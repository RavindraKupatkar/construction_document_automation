"""
Deployment & optimization guidance for running on-site with limited resources.
"""

from typing import Dict, Any

def get_deployment_strategy() -> Dict[str, Any]:
    return {
        "hardware": {
            "recommended": "NVIDIA Jetson Xavier NX or small x86 server (8GB RAM)",
            "minimum": "Jetson Nano or x86 mini PC (4GB RAM)",
            "storage": "64GB recommended for models and cache",
        },
        "software": {
            "os": "Ubuntu 20.04/22.04 or JetPack",
            "container": "Docker for packaging dependencies",
            "api_server": "FastAPI (Python)",
            "db": "SQLite for offline metadata",
        },
        "ocr_model": {
            "options": ["PaddleOCR slim", "Tesseract optimized"],
            "optimizations": ["INT8 quantization via TensorRT", "Image pre-processing (resize/grayscale/threshold)"]
        },
        "llm": {
            "options": ["Phi-2 4-bit", "Llama 2 7B 4-bit"],
            "serving": "Local (Ollama or llama.cpp) with 4-bit quantization",
            "accelerators": ["ONNX Runtime", "TensorRT"],
        },
        "techniques": [
            "Quantization (INT8/INT4)",
            "Structured pruning",
            "Knowledge distillation",
            "Batch processing and caching",
            "Memory-mapped model files",
            "Progressive loading of components",
        ],
        "offline": {
            "local_serving": "Run models locally; no cloud required",
            "sync_queue": "Persist requests and send when internet available",
            "logging": "Local logs with rotation",
        },
        "steps": [
            "Prepare Docker images with dependencies",
            "Quantize OCR and LLM models (TensorRT/llama.cpp)",
            "Configure FastAPI endpoints for OCR and document generation",
            "Set up SQLite and local storage for outputs",
            "Deploy service under systemd or container orchestrator",
        ],
    }