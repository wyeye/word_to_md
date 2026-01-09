from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class FencedBlock:
    fence: str
    info: str
    code: str

    def render(self) -> str:
        first_line = f"{self.fence}{self.info}".rstrip()
        code = self.code.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")
        return f"\n{first_line}\n{code}\n{self.fence}\n"


def _longest_backtick_run(text: str) -> int:
    longest = 0
    for match in re.finditer(r"`+", text):
        longest = max(longest, len(match.group(0)))
    return longest


def make_fenced_block(code: str, language: str = "") -> FencedBlock:
    code = code.replace("\r\n", "\n").replace("\r", "\n")
    fence_len = max(3, _longest_backtick_run(code) + 1)
    fence = "`" * fence_len
    info = language.strip()
    if info:
        info = f"{info}"
    return FencedBlock(fence=fence, info=info and f" {info}" or "", code=code)


def wrap_inline_code(code: str) -> str:
    code = code.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    fence_len = max(1, _longest_backtick_run(code) + 1)
    fence = "`" * fence_len
    if code.startswith(" ") or code.endswith(" "):
        return f"{fence} {code} {fence}"
    return f"{fence}{code}{fence}"


def normalize_markdown(md: str) -> str:
    md = md.replace("\r\n", "\n").replace("\r", "\n")
    md = "\n".join(line.rstrip() for line in md.split("\n"))
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    return md
