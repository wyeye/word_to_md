from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext

from .converter import ConvertOptions, convert_docx_to_markdown


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Word 转 Markdown（含图片）")
        self.geometry("740x520")

        self.input_var = tk.StringVar()
        self.output_dir_var = tk.StringVar()
        self.images_dir_var = tk.StringVar(value="images")

        self._build()

    def _build(self) -> None:
        pad = {"padx": 10, "pady": 6}

        frm = tk.Frame(self)
        frm.pack(fill="x")

        tk.Label(frm, text="Word 文件：").grid(row=0, column=0, sticky="w", **pad)
        tk.Entry(frm, textvariable=self.input_var).grid(row=0, column=1, sticky="we", **pad)
        tk.Button(frm, text="选择...", command=self.pick_input).grid(row=0, column=2, **pad)

        tk.Label(frm, text="输出目录：").grid(row=1, column=0, sticky="w", **pad)
        tk.Entry(frm, textvariable=self.output_dir_var).grid(row=1, column=1, sticky="we", **pad)
        tk.Button(frm, text="选择...", command=self.pick_output_dir).grid(row=1, column=2, **pad)

        tk.Label(frm, text="图片文件夹名：").grid(row=2, column=0, sticky="w", **pad)
        tk.Entry(frm, textvariable=self.images_dir_var).grid(row=2, column=1, sticky="we", **pad)

        self.convert_btn = tk.Button(frm, text="开始转换", command=self.on_convert)
        self.convert_btn.grid(row=3, column=1, sticky="e", **pad)

        frm.grid_columnconfigure(1, weight=1)

        self.log = scrolledtext.ScrolledText(self, height=16)
        self.log.pack(fill="both", expand=True, padx=10, pady=10)
        self._log("提示：仅支持 .docx；选择文件后点击开始转换。")

    def _log(self, msg: str) -> None:
        self.log.insert("end", msg + "\n")
        self.log.see("end")

    def pick_input(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("Word (.docx)", "*.docx"), ("All", "*.*")])
        if not path:
            return
        self.input_var.set(path)
        if not self.output_dir_var.get():
            self.output_dir_var.set(str(Path(path).parent))

    def pick_output_dir(self) -> None:
        path = filedialog.askdirectory()
        if path:
            self.output_dir_var.set(path)

    def on_convert(self) -> None:
        input_path = Path(self.input_var.get().strip())
        if not input_path.exists():
            messagebox.showerror("错误", "请选择有效的 Word 文件")
            return
        if input_path.suffix.lower() != ".docx":
            messagebox.showerror("错误", "仅支持 .docx 文件")
            return
        output_dir = Path(self.output_dir_var.get().strip() or input_path.parent)
        output_md = output_dir / (input_path.stem + ".md")

        if output_md.exists():
            if not messagebox.askyesno("覆盖确认", f"文件已存在，是否覆盖？\n{output_md}"):
                return

        images_dir_name = self.images_dir_var.get().strip() or "images"
        options = ConvertOptions(
            images_dir_name=images_dir_name,
        )

        self.convert_btn.config(state="disabled")
        self._log("----")

        def worker() -> None:
            try:
                convert_docx_to_markdown(input_path, output_md, options=options, log=self._log)
                self.after(0, lambda: messagebox.showinfo("完成", f"已生成：\n{output_md}"))
            except Exception as exc:
                message = str(exc)
                self._log(f"失败：{message}")
                self.after(0, lambda m=message: messagebox.showerror("失败", m))
            finally:
                self.after(0, lambda: self.convert_btn.config(state="normal"))

        threading.Thread(target=worker, daemon=True).start()


def main() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
