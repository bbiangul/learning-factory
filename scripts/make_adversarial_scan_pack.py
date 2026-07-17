"""Build an adversarial scanned-PDF field-ops domain pack.

The V15 pack already stores sources as image-only PDFs. This script creates a
harder V19 source pack by rendering those PDFs to low-resolution images,
applying deterministic scanner artifacts, and saving them back as image-only
multi-page PDFs. Held-out tasks and training examples stay unchanged except for
domain/selection metadata.
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter


DEFAULT_SRC = Path("docs/domain_packs/field_ops_v4_scanned_pdf_sources")
DEFAULT_OUT = Path("docs/domain_packs/field_ops_v5_adversarial_scanned_pdf_sources")


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def degrade_page(path: Path, *, seed: int, angle: float) -> Image.Image:
    rng = random.Random(seed)
    image = Image.open(path).convert("L")
    # Simulate a low-quality office scan: downsample, restore, blur, skew, and
    # add speckle noise. The settings are intentionally moderate so OCR remains
    # possible but less clean than V15.
    small = image.resize((int(image.width * 0.74), int(image.height * 0.74)), Image.Resampling.BILINEAR)
    image = small.resize(image.size, Image.Resampling.BICUBIC)
    image = ImageEnhance.Contrast(image).enhance(1.18)
    image = ImageEnhance.Brightness(image).enhance(0.97)
    image = image.filter(ImageFilter.GaussianBlur(radius=0.10))
    image = image.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=246)

    draw = ImageDraw.Draw(image)
    width, height = image.size
    for _ in range(max(60, width * height // 22000)):
        x = rng.randrange(width)
        y = rng.randrange(height)
        shade = rng.choice([0, 38, 218, 235])
        radius = rng.choice([1, 1, 2])
        draw.ellipse((x, y, x + radius, y + radius), fill=shade)
    for _ in range(5):
        y = rng.randrange(height)
        shade = rng.randrange(208, 238)
        draw.line((0, y, width, y + rng.randrange(-2, 3)), fill=shade, width=1)
    # Uneven left-edge shadow and slight crop-like white border.
    for x in range(min(28, width)):
        shade = 232 + int(18 * x / max(1, min(28, width)))
        draw.line((x, 0, x, height), fill=shade)
    bordered = Image.new("L", (width + 30, height + 24), 248)
    bordered.paste(image, (18, 10))
    return bordered.convert("RGB")


def adversarial_pdf(src_pdf: Path, out_pdf: Path, *, seed: int) -> int:
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="adversarial_scan_") as tmp:
        prefix = Path(tmp) / src_pdf.stem
        run(["pdftoppm", "-r", "150", "-png", str(src_pdf), str(prefix)])
        pages = []
        for idx, page in enumerate(sorted(Path(tmp).glob(f"{src_pdf.stem}-*.png")), 1):
            angle = (-1.4 if idx % 2 else 1.1) + (0.15 * (idx % 3))
            pages.append(degrade_page(page, seed=seed + idx * 97, angle=angle))
        if not pages:
            raise RuntimeError(f"no pages rendered from {src_pdf}")
        pages[0].save(out_pdf, "PDF", save_all=True, append_images=pages[1:], resolution=120.0)
        return len(pages)


def write_pack(src: Path, out: Path, *, seed: int) -> None:
    if out.exists():
        shutil.rmtree(out)
    (out / "source").mkdir(parents=True)

    shutil.copy2(src / "training_examples.jsonl", out / "training_examples.jsonl")
    tasks = json.loads((src / "heldout_tasks.json").read_text())
    tasks["domain"] = "field_ops_v5_adversarial_scanned_pdf_sources"
    tasks["selection_policy"] = (
        "Frozen hand-authored field-ops held-out tasks. Training examples may use "
        "the uploaded adversarial scanned PDF field-ops handbook and adversarial "
        "scanned PDF constraint cards, but not these prompts, rubrics, or "
        "decision-validation rows. V19 extracted-rule lanes must derive ops_state "
        "rows from OCR-extracted noisy source text plus prompt facts."
    )
    (out / "heldout_tasks.json").write_text(json.dumps(tasks, indent=2) + "\n")
    (out / "README.md").write_text(
        "# Field Ops V5 Adversarial Scanned PDF Sources Domain Pack\n\n"
        "This pack reuses the V13/V14/V15 field-ops held-out tasks, but stores "
        "the source handbook and constraint cards as degraded image-only PDFs "
        "with low resolution, mild skew, blur, speckle noise, scan lines, and "
        "edge shadow. It tests whether the source layer can still OCR, extract "
        "constraint text, build checked `ops_state` rows, validate artifacts, "
        "and select the reliable lane under harder uploaded-document conditions.\n\n"
        "All constraints are synthetic proof data, not real business advice.\n"
    )

    for i, src_pdf in enumerate(sorted((src / "source").glob("*.pdf")), 1):
        pages = adversarial_pdf(src_pdf, out / "source" / src_pdf.name, seed=seed + i * 1000)
        print(f"wrote {out / 'source' / src_pdf.name} ({pages} pages)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--seed", type=int, default=19)
    args = ap.parse_args()
    write_pack(args.src, args.out, seed=args.seed)


if __name__ == "__main__":
    main()
