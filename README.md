# Word to Markdown (Windows Client, Python)

[中文说明](README.zh-CN.md)

Convert `.docx` to Markdown, extract embedded images to a folder, and reference them via relative paths in the generated `.md`. Code blocks prefer fenced blocks (```), which is friendlier for reading source code.

## Features

- `.docx` → `.md`
- Extract images to `./images` (configurable) and reference them as relative paths
- Preserve common structure as much as possible:
  - Word heading styles (e.g. `Heading 1`, `标题 1`) → `#`, `##`, ...
  - Quote styles → Markdown blockquotes
  - Tables → Markdown pipe tables by default; complex tables fall back to HTML `<table>`

## Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Optional: handle `.doc` by converting to `.docx` via Microsoft Word (requires Word installed + pywin32):

```bash
pip install ".[winword]"
```

## Run (GUI)

```bash
python -m word_to_md.gui
```

Or double-click `WordToMd.pyw` (after dependencies are installed).

## Run (CLI)

```bash
word-to-md input.docx -o output.md --images images
```

## Build EXE (optional)

```bash
pip install ".[dev]"
pyinstaller --noconsole --onefile -n WordToMd src/word_to_md/app.py
```
