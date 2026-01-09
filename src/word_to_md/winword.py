from __future__ import annotations

from pathlib import Path


def convert_doc_to_docx(input_doc: Path, output_docx: Path) -> None:
    input_doc = Path(input_doc).resolve()
    output_docx = Path(output_docx).resolve()
    output_docx.parent.mkdir(parents=True, exist_ok=True)

    import win32com.client  # type: ignore

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0

    doc = None
    try:
        doc = word.Documents.Open(str(input_doc))
        wdFormatXMLDocument = 16
        doc.SaveAs2(str(output_docx), FileFormat=wdFormatXMLDocument)
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()
