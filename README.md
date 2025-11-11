# 📰 News Article Summarizer (PDF + Image OCR)

This program allows you to upload **PDFs or Images** and automatically generates a **clean summary** using OCR + a local language model.  
No cloud API is required after the first model download.

---

## ✅ Features
- Supports: `.pdf`, `.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`, `.tiff`
- Works on scanned newspaper photos and screenshots
- One-click run from **IDLE (F5)**
- Uses **Tesseract OCR** to recognize text
- Uses a **local LLM** to summarize text

---

## 🔄 1. Completely Remove Old Python (Clean Reset)

1. Press **Win + R**
2. Type:
appwiz.cpl

markdown
Copy code
3. Uninstall **every** entry named:
- Python 3.x
- Python Launcher
4. Delete leftover folders (if they exist):
C:\Users%USERNAME%\AppData\Local\Programs\Python
C:\Users%USERNAME%\AppData\Roaming\Python
C:\Python*
C:\Program Files\Python*
C:\Program Files (x86)\Python*

yaml
Copy code
5. **Restart your computer**

---

## 🐍 2. Install Python (Correct Version)

Download Python **3.10.9 (64-bit)**:

https://www.python.org/ftp/python/3.10.9/python-3.10.9-amd64.exe

markdown
Copy code

During installation:
- ✅ Check **Add Python to PATH**
- ✅ Enable **pip**
- ✅ Enable **IDLE**
- ✅ Install for all users

Confirm:
python --version

sql
Copy code
Should show:
Python 3.10.9

yaml
Copy code

---

## 📦 3. Install Required Libraries

Open **CMD** (not PowerShell) and run:

pip install --upgrade pip setuptools wheel
pip install pymupdf pillow transformers torch huggingface_hub pytesseract opencv-python
---

## 🔍 4. Install Tesseract OCR (Required for Images)

Download Windows installer:
https://github.com/UB-Mannheim/tesseract/wiki

During installation:
- ✅ Check: **Add to PATH**

Verify:
tesseract --version
---

## 🔐 5. Login to HuggingFace (Needed for Model Download)

1. Open: https://huggingface.co/settings/tokens
2. Click **New Token**
3. Set **Role:** `Read`
4. Copy token (it starts with `hf_...`)

Login from CMD:
huggingface-cli login

Verify:
huggingface-cli whoami
---

## 🧠 6. Configure Tesseract Path in Your Script

Add this near the top of your Python file:

import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
▶️ 7. Run the App
Open the .py file in IDLE

Press F5

A file dialog appears → Choose PDF or image

The summary window will appear

📌 Notes
Input Type	Works?	Reason
Screenshot of news	✅	Text is clean
Clear phone photo of newspaper	✅	OCR can read it
Blurry / dark photo	⚠️	OCR may fail
Handwritten notes	❌	OCR cannot decode handwriting

🧾 End of README
If you want, I can now also generate:

requirements.txt

setup.bat (full auto installer)

run.bat (double-click to launch)
