from __future__ import annotations

import argparse
from pathlib import Path

from .converter import ConvertOptions, convert_docx_to_markdown, maybe_convert_doc_to_docx


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert Word (.docx) to Markdown and extract images.")
    parser.add_argument("input", type=Path, help="Input .docx (or .doc if winword extra installed)")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Output .md path (default: same name)")
    parser.add_argument("--images", default="images", help="Images directory name (relative)")
    parser.add_argument("--code-style", action="append", default=None, help="Paragraph style treated as code block")
    parser.add_argument("--code-run-style", action="append", default=None, help="Run style treated as inline code")
    parser.add_argument("--lang", default="", help="Default language for fenced code blocks")
    parser.add_argument(
        "--tables",
        choices=["md", "html"],
        default="md",
        help="Table output mode: md (pipe table) or html (keep <table>)",
    )
    parser.add_argument(
        "--table-header",
        choices=["first-row", "none"],
        default="first-row",
        help="When tables=md, choose header handling",
    )
    parser.add_argument("--doc-to-docx", action="store_true", help="Convert .doc to .docx using MS Word (Windows)")
    args = parser.parse_args()

    input_path: Path = args.input
    if args.doc_to_docx:
        input_path = maybe_convert_doc_to_docx(input_path, log=print)

    output = args.output or input_path.with_suffix(".md")
    options = ConvertOptions(
        images_dir_name=args.images,
        code_paragraph_styles=tuple(args.code_style) if args.code_style else ConvertOptions().code_paragraph_styles,
        code_run_styles=tuple(args.code_run_style)
        if args.code_run_style
        else ConvertOptions().code_run_styles,
        default_code_language=args.lang,
        tables_to_markdown=(args.tables == "md"),
        tables_first_row_header=(args.table_header == "first-row"),
    )
    convert_docx_to_markdown(input_path, output, options=options, log=print)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
