from __future__ import annotations

import mimetypes
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Optional

from .markdown import normalize_markdown


def _require_deps() -> tuple[object, object]:
    try:
        import mammoth  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("缺少依赖：请先执行 `pip install -r requirements.txt`") from exc

    try:
        from markdownify import MarkdownConverter  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("缺少依赖：请先执行 `pip install -r requirements.txt`") from exc

    return mammoth, MarkdownConverter


@dataclass(frozen=True)
class ConvertOptions:
    images_dir_name: str = "images"
    code_paragraph_styles: tuple[str, ...] = ("Code", "代码", "Source Code", "源码")
    code_run_styles: tuple[str, ...] = ("Code Char", "代码字符", "Source Code Char")
    default_code_language: str = ""
    heading_style_map: tuple[tuple[str, int], ...] = ()
    quote_paragraph_styles: tuple[str, ...] = ("Quote", "引用", "引文", "Intense Quote", "强调引用")
    tables_to_markdown: bool = True
    tables_first_row_header: bool = True


@dataclass(frozen=True)
class ConvertResult:
    markdown: str
    output_md_path: Path
    images_dir: Path
    messages: tuple[str, ...]


def build_style_map(options: ConvertOptions) -> str:
    lines: list[str] = []

    heading_map = list(options.heading_style_map)
    if not heading_map:
        for level in range(1, 10):
            heading_map.extend(
                [
                    (f"Heading {level}", level),
                    (f"Heading{level}", level),
                    (f"标题 {level}", level),
                    (f"标题{level}", level),
                ]
            )
        heading_map.extend(
            [
                ("Title", 1),
                ("标题", 1),
                ("Subtitle", 2),
                ("副标题", 2),
            ]
        )
    for style, level in heading_map:
        level = max(1, min(6, int(level)))
        lines.append(f"p[style-name='{style}'] => h{level}:fresh")

    for style in options.quote_paragraph_styles:
        lines.append(f"p[style-name='{style}'] => blockquote:fresh")

    for style in options.code_paragraph_styles:
        lines.append(f"p[style-name='{style}'] => pre:fresh")
    for style in options.code_run_styles:
        lines.append(f"r[style-name='{style}'] => code")
    return "\n".join(lines)


def convert_docx_to_markdown(
    input_path: Path,
    output_md_path: Path,
    *,
    options: ConvertOptions = ConvertOptions(),
    log: Optional[Callable[[str], None]] = None,
) -> ConvertResult:
    input_path = Path(input_path)
    output_md_path = Path(output_md_path)
    output_md_path.parent.mkdir(parents=True, exist_ok=True)
    images_dir = output_md_path.parent / options.images_dir_name

    mammoth, MarkdownConverter = _require_deps()

    image_index = 0

    def image_handler(image) -> dict[str, str]:
        nonlocal image_index
        image_index += 1
        images_dir.mkdir(parents=True, exist_ok=True)

        content_type = getattr(image, "content_type", "") or ""
        ext = mimetypes.guess_extension(content_type) or {
            "image/jpeg": ".jpg",
            "image/jpg": ".jpg",
            "image/png": ".png",
            "image/gif": ".gif",
            "image/webp": ".webp",
            "image/bmp": ".bmp",
            "image/tiff": ".tif",
        }.get(content_type, ".png")
        if ext in {".jpe", ".jpeg"}:
            ext = ".jpg"
        filename = f"image{image_index:03d}{ext}"
        image_path = images_dir / filename
        with open(image_path, "wb") as f:
            with image.open() as image_file:
                f.write(image_file.read())
        rel_src = f"{options.images_dir_name}/{filename}".replace(os.sep, "/")
        return {"src": rel_src, "alt": filename}

    style_map = build_style_map(options)
    if log:
        log("转换：DOCX -> HTML ...")
    with open(input_path, "rb") as docx_file:
        result = mammoth.convert_to_html(
            docx_file,
            style_map=style_map or None,
            convert_image=mammoth.images.img_element(image_handler),
        )

    if log and result.messages:
        for msg in result.messages:
            log(f"[mammoth] {msg}")

    html = result.value
    if log:
        log("转换：HTML -> Markdown ...")

    from bs4 import BeautifulSoup  # type: ignore

    from .markdown import make_fenced_block, wrap_inline_code

    class FenceMarkdownConverter(MarkdownConverter):
        def _cell_text(self, cell) -> str:
            raw = ""
            if hasattr(cell, "get_text"):
                raw = cell.get_text("\n", strip=True)
            raw = raw.replace("\r\n", "\n").replace("\r", "\n")
            raw = raw.replace("\n", "<br>")
            raw = raw.replace("|", "\\|")
            return raw.strip()

        def _table_is_complex(self, table) -> bool:
            for cell in table.find_all(["td", "th"]):
                if cell.find(["table", "ul", "ol", "pre", "blockquote"]) is not None:
                    return True
            return False

        def _table_to_markdown(self, table) -> str:
            rows: list[list[str]] = []
            trs = table.find_all("tr")
            for tr in trs:
                cells = tr.find_all(["th", "td"])
                rows.append([self._cell_text(c) for c in cells])

            if not rows:
                return ""

            col_count = max(len(r) for r in rows)
            rows = [r + [""] * (col_count - len(r)) for r in rows]

            header = rows[0] if options.tables_first_row_header else [""] * col_count
            body = rows[1:] if options.tables_first_row_header else rows

            def fmt(row: list[str]) -> str:
                return "| " + " | ".join((c or " ").strip() for c in row) + " |"

            sep = "| " + " | ".join(["---"] * col_count) + " |"
            lines = [fmt(header), sep] + [fmt(r) for r in body]
            return "\n" + "\n".join(lines) + "\n"

        def convert_pre(self, el, text="", convert_as_inline=False, **_kwargs):
            code_el = el.find("code") if hasattr(el, "find") else None
            if code_el is not None:
                code_text = code_el.get_text()
                lang = ""
                classes = code_el.get("class", []) or []
                for cls in classes:
                    if isinstance(cls, str) and cls.startswith("language-"):
                        lang = cls[len("language-") :]
                        break
                if not lang:
                    lang = options.default_code_language
            else:
                code_text = el.get_text() if hasattr(el, "get_text") else text
                lang = options.default_code_language

            return make_fenced_block(code_text, lang).render()

        def convert_code(self, el, text="", convert_as_inline=False, **_kwargs):
            if convert_as_inline:
                return wrap_inline_code(text)
            return text

        def convert_table(self, el, text="", convert_as_inline=False, **_kwargs):
            if not options.tables_to_markdown:
                return "\n" + str(el) + "\n"
            if self._table_is_complex(el):
                return "\n" + str(el) + "\n"
            md_table = self._table_to_markdown(el)
            return md_table or ("\n" + str(el) + "\n")

        def convert_blockquote(self, el, text="", convert_as_inline=False, **_kwargs):
            content = (text or "").strip("\n")
            if not content.strip():
                return ""
            lines = content.splitlines()
            quoted = "\n".join(["> " + ln if ln.strip() else ">" for ln in lines])
            return "\n" + quoted + "\n"

    soup = BeautifulSoup(html, "html.parser")
    converter = FenceMarkdownConverter(
        bullets="-",
        heading_style="ATX",
        strong_em_symbol="*",
        em_symbol="*",
    )
    if hasattr(converter, "convert_soup"):
        md = converter.convert_soup(soup)  # type: ignore[attr-defined]
    else:  # pragma: no cover
        md = converter.convert(str(soup))

    md = normalize_markdown(md)
    output_md_path.write_text(md, encoding="utf-8")

    messages = tuple(str(m) for m in (result.messages or []))
    if log:
        log(f"完成：{output_md_path}")
        if image_index:
            log(f"图片：{images_dir}（{image_index} 张）")
        else:
            log("图片：无")

    return ConvertResult(
        markdown=md,
        output_md_path=output_md_path,
        images_dir=images_dir,
        messages=messages,
    )


def maybe_convert_doc_to_docx(input_path: Path, *, log: Optional[Callable[[str], None]] = None) -> Path:
    input_path = Path(input_path)
    if input_path.suffix.lower() != ".doc":
        return input_path

    try:
        from .winword import convert_doc_to_docx  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("处理 .doc 需要安装 Word + `pip install .[winword]`") from exc

    output_docx = input_path.with_suffix(".docx")
    if log:
        log(f"转换：DOC -> DOCX ... ({output_docx.name})")
    convert_doc_to_docx(input_path, output_docx)
    return output_docx
