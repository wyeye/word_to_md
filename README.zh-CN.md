# Word 转 Markdown（Windows 客户端，Python）

[English](README.md)

支持将 `.docx` 转为 Markdown，并把文档中的图片导出到指定图片文件夹，Markdown 中用相对路径引用图片；代码块优先输出 fenced code block（```）以便更利于看源代码。

## 功能

- `.docx` → `.md`
- 图片导出到 `./images`（可配置），并在 `.md` 中使用相对路径引用
- 尽可能保留结构：
  - 常见标题样式（如 `Heading 1`、`标题 1`）映射为 `#`、`##` 等
  - 引用样式映射为 Markdown 引用块
  - 表格默认输出为 Markdown 表格；复杂表格自动回退为 HTML `<table>`

## 安装

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

可选：如果需要处理 `.doc`（通过 Microsoft Word 转 `.docx`，需要本机安装 Word + pywin32）：

```bash
pip install ".[winword]"
```

## 使用（GUI）

```bash
python -m word_to_md.gui
```

或直接双击运行 `WordToMd.pyw`（需要已安装依赖）。

## 使用（CLI）

```bash
word-to-md input.docx -o output.md --images images
```

## 打包 EXE（可选）

```bash
pip install ".[dev]"
pyinstaller --noconsole --onefile -n WordToMd src/word_to_md/app.py
```
