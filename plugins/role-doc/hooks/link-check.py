#!/usr/bin/env python3
"""link-check (cc-doc): sau khi sửa tài liệu Markdown, kiểm tra link nội bộ và anchor bị hỏng.

Chỉ kiểm link tương đối trong repo (file/thư mục tồn tại, #anchor khớp một heading). Link http(s), mailto
bỏ qua vì môi trường agent không có mạng ra ngoài. Bỏ qua code fence và inline code. Lỗi thì exit 2.
"""
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

DOC_EXT = (".md", ".mdx", ".markdown")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
REFDEF_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)", re.M)
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$", re.M)
HTML_ID_RE = re.compile(r"""<[a-z][^>]*\s(?:id|name)=["']([^"']+)["']""", re.I)
EXTERNAL_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.I)


def clean(text: str) -> str:
    text = re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", text, flags=re.M | re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def slug(heading: str) -> str:
    heading = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    heading = re.sub(r"[*_`~]", "", heading).strip().lower()
    heading = re.sub(r"[^\w\- ]", "", heading)
    return heading.replace(" ", "-")


def anchors(text: str) -> set[str]:
    body, found, count = clean(text), set(), {}
    for h in HEADING_RE.findall(body):
        base = slug(h)
        n = count.get(base, 0)
        found.add(base if n == 0 else f"{base}-{n}")
        count[base] = n + 1
    found.update(HTML_ID_RE.findall(body))
    return found


def check_file(rel: str, root: str) -> list[str]:
    path = os.path.join(root, rel)
    text = Path(path).read_text(encoding="utf-8")
    body = clean(text)
    own_anchors = anchors(text)
    errors = []
    for raw in LINK_RE.findall(body) + REFDEF_RE.findall(body):
        if EXTERNAL_RE.match(raw):
            continue
        target, _, fragment = unquote(raw).partition("#")
        target = target.split("?", 1)[0]
        if not target:
            if fragment and fragment not in own_anchors:
                errors.append(f"anchor #{fragment} không có heading nào khớp")
            continue
        base = root if target.startswith("/") else os.path.dirname(path)
        dest = os.path.realpath(os.path.join(base, target.lstrip("/")))
        if not g.within(dest, root):
            errors.append(f"link trỏ ra ngoài project: {raw}")
        elif not os.path.exists(dest):
            errors.append(f"link hỏng, không có file: {raw}")
        elif fragment and dest.lower().endswith(DOC_EXT) and os.path.isfile(dest):
            if fragment not in anchors(Path(dest).read_text(encoding="utf-8")):
                errors.append(f"anchor #{fragment} không có trong {target}")
    return errors


def main() -> None:
    event = g.read_event()
    root = g.CTX["root"]
    problems = []
    for rel in g.edited_files(event, root):
        if not rel.lower().endswith(DOC_EXT):
            continue
        try:
            problems += [f"{rel}: {e}" for e in check_file(rel, root)]
        except OSError as exc:
            problems.append(f"{rel}: không đọc được ({exc})")
    if problems:
        g.deny("link-check: có link hỏng, sửa rồi lưu lại:\n  - " + "\n  - ".join(problems), count=False)
    g.allow()


main()
