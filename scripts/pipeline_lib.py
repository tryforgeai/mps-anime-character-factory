"""Pipeline library: train & control a consistent anime character on Apple Silicon.
Generic edition — every identity constant comes from the caller's config, nothing brand-specific.

Method summary:
- identity: trigger word + mandatory tag chain, enforced by check_identity_tags()
- tone: palette usage rules (base light vs highlight vs accent) enforced by forbid_keylight_abuse()
- wiring: a declared LoRA must be structurally wired (assert_wiring, gate #12)
- receipts: mflux's "All LoRA weights applied" line is the written proof (parse_mflux_receipt)
"""
import json

# --- Palette usage rules (edit to your brand; the RULES matter more than the hexes) ---
PALETTE_RULES = {
    "base_light": "bright cream white light",     # high-key base illumination
    "highlight": "soft golden highlights",        # accents only, never the key light
    "accent": "clear teal green accents",
    "shadow": "clean shadows",                    # shadow hue, not a darkening tool
}
TONE_CHAIN_V3 = (f"{PALETTE_RULES['base_light']}, {PALETTE_RULES['highlight']}, "
                 f"{PALETTE_RULES['accent']}, {PALETTE_RULES['shadow']}, "
                 "high key lighting, warm color palette")

# Common failure phrase that turns the whole grade murky when used as key light.
FORBIDDEN_KEYLIGHT = "golden amber lamp glow"


def tone_chain_v3():
    return TONE_CHAIN_V3


def build_grid_graph(positive, negative, seed, lora_name,
                     unet="anima-base-v1.0.safetensors", prefix="grid",
                     width=832, height=1216):
    """ComfyUI graph with the LoRA structurally wired (you cannot forget it)."""
    return {
        "44": {"class_type": "UNETLoader", "inputs": {"unet_name": unet, "weight_dtype": "default"}},
        "45": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors",
               "type": "stable_diffusion", "device": "default"}},
        "15": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "46": {"class_type": "LoraLoader", "inputs": {"lora_name": lora_name,
               "strength_model": 1.0, "strength_clip": 1.0, "model": ["44", 0], "clip": ["45", 0]}},
        "11": {"class_type": "CLIPTextEncode", "inputs": {"text": positive, "clip": ["46", 1]}},
        "12": {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["46", 1]}},
        "28": {"class_type": "EmptyLatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
        "19": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 30, "cfg": 4.0,
               "sampler_name": "er_sde", "scheduler": "simple", "denoise": 1.0,
               "model": ["46", 0], "positive": ["11", 0], "negative": ["12", 0],
               "latent_image": ["28", 0]}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["19", 0], "vae": ["15", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": f"{prefix}_s{seed}"}},
    }


def assert_wiring(graph):
    """Gate #12 preflight: a declared LoRA must EXIST in the graph AND be wired into KSampler.
    Raises ValueError on the 'defined but unwired' bug class (bare-base runs ship silently)."""
    lora_nodes = [k for k, v in graph.items() if v.get("class_type") == "LoraLoader"]
    if not lora_nodes:
        raise ValueError("GATE12: graph has no LoraLoader node — bare-base run forbidden")
    ksampler = next(v for v in graph.values() if v.get("class_type") == "KSampler")
    if ksampler["inputs"]["model"][0] not in lora_nodes:
        raise ValueError("GATE12: KSampler model does not come from a LoraLoader")
    for key in ("11", "12"):
        node = graph.get(key, {})
        if node.get("class_type") == "CLIPTextEncode" and node["inputs"]["clip"][0] not in lora_nodes:
            raise ValueError("GATE12: text encoder bypasses the LoRA clip path")


def check_identity_tags(prompt, identity_tags, adult_anchor="(young woman:1.3)"):
    """Return the list of MISSING identity tags (empty list = pass).
    identity_tags example: ("my_heroine", "blunt bangs", "green eyes")."""
    missing = [t for t in identity_tags if t not in prompt]
    if adult_anchor and adult_anchor not in prompt:
        missing.append(adult_anchor)
    return missing


def forbid_keylight_abuse(prompt, forbidden=FORBIDDEN_KEYLIGHT):
    """Murky-grade guard: the old key-light phrase is banned unless the high-key fix is present."""
    hits = [forbidden] if forbidden in prompt else []
    if hits and "high key lighting" not in prompt:
        return hits
    return []


def lint_prompt(prompt, max_tags=40):
    """Structural lint: tag-count ceiling + legacy separator lines ('--- seed' incident)."""
    problems = []
    tags = [t.strip() for t in prompt.split(",") if t.strip() and not t.startswith("--")]
    if len(tags) > max_tags:
        problems.append(f"tag_count={len(tags)} > {max_tags}")
    if any(line.strip().startswith("--") for line in prompt.split("\n")):
        problems.append("legacy separator line found")
    return problems


def load_prompt(path):
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def parse_mflux_receipt(log):
    """Gate #12 written proof: mflux must report LoRA application."""
    return "All LoRA weights applied successfully" in log
