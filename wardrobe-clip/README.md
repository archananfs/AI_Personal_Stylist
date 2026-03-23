# Wardrobe CLIP

Production-style **personal wardrobe** and **outfit generator** running **100% locally**: **CLIP (ViT-B/32)** for image understanding and **Ollama (Llama 3.2)** for outfit copy — no paid APIs, no API keys.

## Features

- Upload clothing photos; CLIP infers category, colours, styles, and seasons  
- JSON persistence (`data/wardrobe.json`, `data/saved_outfits.json`) — no database  
- Generate outfits with prompts to Ollama; **rule-based fallback** if Ollama is offline  
- Dark luxury Streamlit UI (four tabs: Wardrobe, Generate, Saved, Shop & Inspo)  
- Local mock product + inspiration grids  
- `pytest` suite (no GPU, no Ollama required for tests)

## Architecture (ASCII)

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│  Streamlit  │────▶│ clip_service │────▶│ CLIP ViT-B/32   │
│    app.py   │     │  (CPU)       │     │  (local weights)│
└──────┬──────┘     └──────────────┘     └─────────────────┘
       │
       │         ┌──────────────┐     ┌─────────────────┐
       └────────▶│ollama_service│────▶│ Ollama :11434   │
                 │  + fallback  │     │  llama3.2       │
                 └──────────────┘     └─────────────────┘
       │
       ▼
┌──────────────┐
│  storage.py  │──▶ data/*.json
└──────────────┘
```

## Requirements

| Item | Notes |
|------|--------|
| Python | 3.10+ (3.9 may work; CI targets 3.10+) |
| RAM | 8 GB+ recommended (CLIP + Streamlit) |
| Disk | ~2 GB for PyTorch + CLIP weights (~350 MB first CLIP download) |
| Ollama | Optional; install for LLM outfits |

## Installation

1. **Clone** this repository and `cd wardrobe-clip`.

2. **Virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   # source .venv/bin/activate  # macOS/Linux
   ```

3. **Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ollama (optional)**  
   - Download from [ollama.ai](https://ollama.ai)  
   - Run: `ollama pull llama3.2`

5. **Run the app**
   ```bash
   streamlit run app.py
   ```

## Running tests

```bash
cd wardrobe-clip
pytest -v
```

Tests use **stubs** under `tests/stubs/` (via `conftest.py`) so `clip` / `ollama` need not be fully installed for most tests. CLIP-related tests mock internal helpers so **no GPU** is required.

## How CLIP classification works

Each attribute uses **text prompts** (e.g. `a photo of a t-shirt`, `a garment that is primarily navy coloured`) encoded with CLIP’s text tower. Your image is encoded with the image tower. **Cosine similarity → softmax** yields probabilities over labels; the app picks the best label (and applies `CATEGORY_MAP` for wardrobe categories like Tops, Bottoms, Shoes).

## Outfit generation (Ollama vs fallback)

- If **Ollama** is reachable at `http://localhost:11434`, the app builds a **structured prompt** (wardrobe list + mood + occasion + season + JSON schema) and asks **llama3.2** for JSON only.  
- If Ollama is **down** or parsing fails, **`_rule_based_outfit`** picks a **Top** (or Outerwear), a **Bottom or Dress**, and **Shoes** when available — always offline.

## Troubleshooting

| Issue | What to do |
|--------|------------|
| CLIP download slow / fails | Check disk space and firewall; first run downloads ~350 MB. |
| `ModuleNotFoundError: clip` | Re-run `pip install -r requirements.txt` (CLIP installs from GitHub). |
| Ollama never connects | Confirm `ollama serve` / app is running; use rule-based mode (yellow notice in UI). |
| Empty wardrobe after restart | Data lives in `wardrobe-clip/data/` — don’t delete that folder if you want persistence. |
| Streamlit port in use | `streamlit run app.py --server.port 8502` |

## Hardware

| Profile | CPU | RAM | Notes |
|---------|-----|-----|--------|
| Minimum | 4 cores | 8 GB | CPU-only PyTorch; slower CLIP |
| Comfortable | 8+ cores | 16 GB | Smoother UI + model load |

---

MIT License — for portfolio / local use.
