#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
from pathlib import Path
from typing import List
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

try:
    import fitz  # PyMuPDF
except:
    messagebox.showerror("Dependency Missing", "Install pymupdf:\n\npip install pymupdf")
    sys.exit(1)

from PIL import Image

try:
    import pytesseract
    TESS_AVAILABLE = True
except:
    TESS_AVAILABLE = False

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline


SUPPORTED_IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}


def read_pdf_text(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    texts = []
    for page in doc:
        t = page.get_text("text")
        if t:
            texts.append(t)
    return "\n".join(texts).strip()


def pdf_to_images(pdf_path: str, dpi: int = 200) -> List[Image.Image]:
    doc = fitz.open(pdf_path)
    out = []
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    for page in doc:
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        out.append(img)
    return out


def ocr(img: Image.Image) -> str:
    if not TESS_AVAILABLE:
        return ""
    g = img.convert("L")
    g = g.point(lambda x: 0 if x < 180 else 255, mode="1").convert("L")
    return pytesseract.image_to_string(g, lang="eng")


def extract_text(path: str) -> str:
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        txt = read_pdf_text(path)
        if txt.strip():
            return txt
        pages = pdf_to_images(path, dpi=220)
        return "\n\n".join(ocr(img) for img in pages)

    elif ext in SUPPORTED_IMG_EXTS:
        img = Image.open(path)
        return ocr(img)

    else:
        raise ValueError("Unsupported file type")


def chunk(text: str, size=2500, overlap=200):
    text = " ".join(text.split())
    if len(text) <= size:
        return [text]
    out = []
    i = 0
    while i < len(text):
        out.append(text[i:i+size])
        i += size - overlap
    return out


def load_model(model_id="Qwen/Qwen2.5-0.5B-Instruct", max_tokens=384):
    dtype = torch.float16 if torch.cuda.is_available() else torch.float32
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        dtype=dtype,
        device_map="auto" if torch.cuda.is_available() else None
    )
    return pipeline(
        "text-generation",
        model=model,
        tokenizer=tokenizer,
        max_new_tokens=max_tokens,
        do_sample=False,
        temperature=0.0,
        pad_token_id=tokenizer.eos_token_id
    )


def summarize_chunk(gen, text: str):
    prompt = (
        "Summarize accurately.\n"
        "- HEADLINE <= 12 words\n"
        "- 5-7 factual bullet points.\n\n"
        f"ARTICLE:\n{text}\n\nSUMMARY:\n"
    )
    out = gen(prompt)[0]["generated_text"]
    if "SUMMARY:" in out:
        out = out.split("SUMMARY:", 1)[1]
    return out.strip()


def summarize(gen, full_text: str, max_tokens: int):
    parts = chunk(full_text)
    if len(parts) == 1:
        return summarize_chunk(gen, parts[0])

    sub = [summarize_chunk(gen, p) for p in parts]
    merged = "\n\n".join(sub)

    final_prompt = (
        "Merge the summaries below.\n"
        "Remove repetition. Keep facts exact.\n"
        "Output:\n- HEADLINE\n- 5-9 bullet points\n\n"
        f"{merged}\n\nFINAL:\n"
    )
    out = gen(final_prompt)[0]["generated_text"]
    if "FINAL:" in out:
        out = out.split("FINAL:", 1)[1]
    return out.strip()


def run():
    root = tk.Tk()
    root.withdraw()

    file = filedialog.askopenfilename(
        title="Select News Article (PDF or Image)",
        filetypes=[("PDF or Image", "*.pdf *.png *.jpg *.jpeg *.webp *.bmp *.tiff")]
    )

    if not file:
        return

    try:
        text = extract_text(file)
        if not text.strip():
            messagebox.showerror("Error", "No text detected. If scanned, install tesseract-ocr.")
            return
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return

    gen = load_model()
    summary = summarize(gen, text, 384)

    win = tk.Toplevel()
    win.title("Summary")
    box = scrolledtext.ScrolledText(win, width=90, height=35, font=("Consolas", 11))
    box.pack(fill="both", expand=True)
    box.insert("1.0", summary)
    box.config(state="disabled")
    win.mainloop()


if __name__ == "__main__":
    run()
