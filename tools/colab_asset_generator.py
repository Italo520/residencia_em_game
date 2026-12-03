"""
Gerador de Assets em Lote via Google Colab (GPU T4/L4) — Corrida do Caldo de Cana
=================================================================================
Como usar no Google Colab:
1. Abra um novo notebook no Google Colab e selecione:
   Ambiente de execução -> Alterar tipo de ambiente de execução -> GPU T4 (ou L4).
2. Instale as dependências na primeira célula:
   !pip install -q diffusers transformers accelerate torch rembg onnxruntime-gpu pillow scipy numpy
3. Copie este script para uma célula (ou faça upload e rode `%run colab_asset_generator.py`).
4. Ao final, baixe o arquivo `assets_pack.zip` gerado e extraia dentro da pasta
   raiz do projeto Godot (`corrida-caldo-de-cana/`), substituindo `assets/`.

Observação técnica importante:
- Grupo A (Personagens/Itens) e Grupo B (Objetos Modulares) passam por `rembg` para
  ficar com fundo transparente e são centralizados com padding nas dimensões exatas do PRD.
- Grupo C (Tiles 64x64 do TileMapLayer) NÃO passa por `rembg`, pois tiles precisam
  permanecer opacos e preenchidos de ponta a ponta.
"""

import os
import wave
import zipfile
import numpy as np
from PIL import Image
import torch
from diffusers import AutoPipelineForText2Image
from rembg import remove

# ==============================================================================
# 1. CONFIGURAÇÕES GERAIS
# ==============================================================================
OUTPUT_ROOT = "assets"
SPRITES_DIR = os.path.join(OUTPUT_ROOT, "sprites")
AUDIO_DIR = os.path.join(OUTPUT_ROOT, "audio")
os.makedirs(SPRITES_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

MODEL_ID = "stabilityai/sdxl-turbo"
SEED = 42

STYLE_SPRITE = (
    "2D game sprite, stylized Brazilian urban cartoon, vibrant flat colors, "
    "clean dark outline, crisp silhouette, side view, centered on pure solid white background, "
    "no drop shadow, no text"
)

STYLE_TILE = (
    "2D game seamless texture tile, top-front orthogonal view, stylized Brazilian street art, "
    "clean cartoon shading, flat readable surface, no text, full frame"
)

# ==============================================================================
# 2. CONTRATO DE DIMENSÕES (ALINHADO AO PRD v2.0 — GRID 64x64)
# ==============================================================================
# Formato: (nome_arquivo, prompt, (largura, altura), usar_rembg)
ASSET_SPECS = [
    # --- GRUPO A: Personagens e Itens (COM rembg) ---
    (
        "player_idle.png",
        f"cheerful Brazilian street vendor uncle wearing white apron holding a metal tray of golden fried pastel snacks, {STYLE_SPRITE}",
        (64, 64),
        True,
    ),
    (
        "faminto_basico.png",
        f"sleepy hypnotized city pedestrian walking like a funny cartoon zombie with wide glazed eyes and rumbling belly, {STYLE_SPRITE}",
        (64, 64),
        True,
    ),
    (
        "faminto_rapido.png",
        f"stressed office executive in suit and tie running forward hungrily in sprint pose, {STYLE_SPRITE}",
        (64, 64),
        True,
    ),
    (
        "boss_critico.png",
        f"pompous food critic boss in fancy coat holding empty porcelain plate and fork looking furious and hungry, {STYLE_SPRITE}",
        (128, 128),
        True,
    ),
    (
        "pastel.png",
        f"single crispy golden rectangular Brazilian fried pastel pastry, {STYLE_SPRITE}",
        (32, 32),
        True,
    ),
    (
        "guarana.png",
        f"cold green Brazilian guarana soda can with water droplets, {STYLE_SPRITE}",
        (32, 32),
        True,
    ),
    (
        "bandeja_extra.png",
        f"shiny silver food tray stacked with three golden fried pastéis glowing warm, {STYLE_SPRITE}",
        (48, 48),
        True,
    ),

    # --- GRUPO B: Objetos Modulares de Level Design (COM rembg) ---
    (
        "carro.png",
        f"compact Brazilian city sedan car parked side view, bright color, clean cartoon game prop, {STYLE_SPRITE}",
        (192, 96),
        True,
    ),
    (
        "toldo.png",
        f"striped red and white street shop awning roof side view platform prop, {STYLE_SPRITE}",
        (192, 64),
        True,
    ),
    (
        "banca_feira.png",
        f"colorful Brazilian street market stall wooden table with striped canopy side view, {STYLE_SPRITE}",
        (192, 64),
        True,
    ),
    (
        "orelhao.png",
        f"classic Brazilian blue dome public payphone booth orelhao side view, {STYLE_SPRITE}",
        (64, 128),
        True,
    ),
    (
        "poca_caldo.png",
        f"flat sticky green-yellow sugarcane juice puddle spill on ground side view, {STYLE_SPRITE}",
        (128, 32),
        True,
    ),
    (
        "pastelaria.png",
        f"cozy Brazilian street pastel shop storefront with sugarcane juice mill machine and warm sign, {STYLE_SPRITE}",
        (320, 256),
        True,
    ),

    # --- GRUPO C: Tiles 64x64 do TileMapLayer (SEM rembg) ---
    (
        "tile_asfalto.png",
        f"dark gray city street asphalt ground tile with subtle cracks, {STYLE_TILE}",
        (64, 64),
        False,
    ),
    (
        "tile_calcada.png",
        f"Brazilian patterned light gray sidewalk stone pavement tile, {STYLE_TILE}",
        (64, 64),
        False,
    ),
    (
        "tile_parede_urbana.png",
        f"warm painted brick urban wall block texture tile, {STYLE_TILE}",
        (64, 64),
        False,
    ),
]


def fit_with_padding(img: Image.Image, target_size: tuple[int, int]) -> Image.Image:
    """Redimensiona mantendo proporção e centraliza em um canvas RGBA exato."""
    tw, th = target_size
    img = img.convert("RGBA")
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    img.thumbnail((tw, th), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    offset_x = (tw - img.width) // 2
    offset_y = th - img.height  # Alinha pela base (pés no chão para platformer)
    canvas.paste(img, (offset_x, offset_y), img)
    return canvas


def generate_sprites() -> None:
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32
    print(f"[Sprites] Carregando {MODEL_ID} em {device} ({dtype})...")

    pipe = AutoPipelineForText2Image.from_pretrained(
        MODEL_ID,
        torch_dtype=dtype,
        variant="fp16" if device == "cuda" else None,
    ).to(device)

    for idx, (filename, prompt, size, use_rembg) in enumerate(ASSET_SPECS):
        generator = torch.Generator(device=device).manual_seed(SEED + idx)
        raw = pipe(
            prompt=prompt,
            num_inference_steps=4,
            guidance_scale=0.0,
            width=512,
            height=512,
            generator=generator,
        ).images[0]

        if use_rembg:
            cutout = remove(raw)
            final_img = fit_with_padding(cutout, size)
        else:
            final_img = raw.convert("RGB").resize(size, Image.Resampling.LANCZOS)

        out_path = os.path.join(SPRITES_DIR, filename)
        final_img.save(out_path, format="PNG")
        print(f"  -> Gerado {out_path} ({size[0]}x{size[1]}, rembg={use_rembg})")


# ==============================================================================
# 3. SÍNTESE LEVE DE SFX ARCADE TEMPORÁRIOS (.WAV)
# ==============================================================================
def write_wav(path: str, samples: np.ndarray, sample_rate: int = 22050) -> None:
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def synth_sweep(f_start: float, f_end: float, duration: float, wave_type: str = "square", sr: int = 22050) -> np.ndarray:
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    freqs = np.linspace(f_start, f_end, len(t))
    phase = 2 * np.pi * np.cumsum(freqs) / sr
    if wave_type == "square":
        sig = np.sign(np.sin(phase))
    elif wave_type == "noise":
        sig = np.random.uniform(-1.0, 1.0, len(t))
    else:
        sig = np.sin(phase)
    env = np.linspace(1.0, 0.0, len(t)) ** 1.5
    return sig * env * 0.45


def generate_sfx() -> None:
    print("[Audio] Gerando SFX arcade base...")
    sfx_map = {
        "sfx_jump.wav": synth_sweep(260, 620, 0.14, "square"),
        "sfx_throw.wav": synth_sweep(700, 320, 0.09, "sine"),
        "sfx_hit.wav": synth_sweep(180, 70, 0.12, "noise"),
        "sfx_guarana.wav": synth_sweep(520, 1040, 0.22, "sine"),
        "sfx_powerup.wav": np.concatenate([
            synth_sweep(440, 660, 0.10, "square"),
            synth_sweep(660, 880, 0.15, "square"),
        ]),
        "sfx_checkpoint.wav": synth_sweep(400, 800, 0.25, "sine"),
        "sfx_damage.wav": synth_sweep(220, 90, 0.20, "square"),
        "sfx_boss_charge.wav": synth_sweep(140, 300, 0.35, "square"),
    }
    for name, data in sfx_map.items():
        out_path = os.path.join(AUDIO_DIR, name)
        write_wav(out_path, data)
        print(f"  -> Gerado {out_path}")


def pack_zip(zip_name: str = "assets_pack.zip") -> None:
    with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(OUTPUT_ROOT):
            for f in files:
                full_path = os.path.join(root, f)
                zf.write(full_path, full_path)
    print(f"[Pronto] Pacote salvo em: {zip_name}")


if __name__ == "__main__":
    generate_sprites()
    generate_sfx()
    pack_zip()
