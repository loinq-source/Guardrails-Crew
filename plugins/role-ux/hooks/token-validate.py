#!/usr/bin/env python3
"""token-validate (cc-ux): sau khi sửa file token thiết kế, kiểm tra đúng định dạng và không trùng tên.

File token: tên có chứa "token" và đuôi .json (kiểu DTCG: $value/$type, hoặc value/type) hoặc .css (biến --name).
JSON: không trùng khoá, tên hợp lệ, không hai token trùng tên sau khi chuẩn hoá, màu/kích thước đúng định dạng,
tham chiếu {a.b} phải trỏ tới token có thật và không vòng. CSS: tên --biến hợp lệ, không trùng trong một khối,
var(--x) phải được khai báo trong file. Lỗi thì exit 2 để Claude sửa ngay.
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
COLOR_FN_RE = re.compile(r"^(?:rgb|rgba|hsl|hsla|oklch|oklab|color)\([^()]+\)$", re.I)
DIM_RE = re.compile(r"^-?(?:\d+|\d*\.\d+)(?:px|rem|em|%|pt|vw|vh)$|^0$")
REF_RE = re.compile(r"\{([^{}]+)\}")
CSS_NAME_RE = re.compile(r"^--[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
TOKEN_FILE_RE = re.compile(r"(?i)token[^/]*\.(json|css)$")


def parse_json(text: str):
    errors = []

    def hook(pairs):
        seen = set()
        for key, _ in pairs:
            if key in seen:
                errors.append(f"khoá bị trùng trong cùng một nhóm: {key}")
            seen.add(key)
        return dict(pairs)

    return json.loads(text, object_pairs_hook=hook), errors


def validate_json(text: str) -> list[str]:
    try:
        data, errors = parse_json(text)
    except ValueError as exc:
        return [f"JSON không hợp lệ: {exc}"]
    if not isinstance(data, dict):
        return ["gốc của file token phải là một đối tượng JSON"]
    tokens: dict[str, tuple] = {}
    css_names: dict[str, str] = {}

    def walk(node: dict, path: list[str], inherited_type):
        gtype = node.get("$type", inherited_type)
        sibling_norm: dict[str, str] = {}
        for key, child in node.items():
            if key.startswith("$"):
                continue
            where = ".".join(path + [key])
            if not NAME_RE.match(key):
                errors.append(f"tên không hợp lệ: {where} (chỉ chữ, số, '-' và '_')")
            norm = key.lower().replace("_", "-")
            if norm in sibling_norm:
                errors.append(f"trùng tên (không phân biệt hoa thường, _ và -): {where} và {sibling_norm[norm]}")
            sibling_norm[norm] = key
            if not isinstance(child, dict):
                errors.append(f"{where}: không phải token hay nhóm (token cần $value)")
                continue
            if "$value" in child or "value" in child:
                is_dtcg = "$value" in child
                value = child["$value"] if is_dtcg else child["value"]
                ttype = child.get("$type" if is_dtcg else "type", gtype)
                tokens[where] = (value, ttype)
                css = "-".join(path + [key]).lower().replace("_", "-")
                if css in css_names and css_names[css] != where:
                    errors.append(f"trùng tên biến CSS '{css}': {where} và {css_names[css]}")
                css_names[css] = where
            else:
                walk(child, path + [key], gtype)

    walk(data, [], None)
    refs: dict[str, str] = {}
    for where, (value, ttype) in tokens.items():
        if value in (None, "", [], {}):
            errors.append(f"{where}: giá trị rỗng")
            continue
        if isinstance(value, str):
            for ref in REF_RE.findall(value):
                if ref not in tokens:
                    errors.append(f"{where}: tham chiếu tới token không tồn tại: {{{ref}}}")
            whole = REF_RE.fullmatch(value)
            if whole:
                refs[where] = whole.group(1)
                continue
            if ttype == "color" and not (HEX_RE.match(value) or COLOR_FN_RE.match(value)):
                errors.append(f"{where}: màu sai định dạng: {value}")
            if ttype == "dimension" and not DIM_RE.match(value):
                errors.append(f"{where}: kích thước sai định dạng: {value}")
        elif ttype in ("color", "dimension"):
            errors.append(f"{where}: giá trị phải là chuỗi cho kiểu {ttype}")
    for start in refs:
        seen, cur = {start}, refs.get(start)
        while cur in refs:
            if cur in seen:
                errors.append(f"{start}: tham chiếu vòng")
                break
            seen.add(cur)
            cur = refs[cur]
    return errors


def validate_css(text: str) -> list[str]:
    errors, declared = [], set()
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", text):
        in_block: set[str] = set()
        for name, value in re.findall(r"(--[^\s:;]+)\s*:\s*([^;]*);?", body):
            if not CSS_NAME_RE.match(name):
                errors.append(f"tên biến CSS không hợp lệ: {name}")
            if name in in_block:
                errors.append(f"biến CSS bị khai báo trùng trong {selector.strip()}: {name}")
            if not value.strip():
                errors.append(f"biến CSS rỗng: {name}")
            in_block.add(name)
            declared.add(name)
    for name in re.findall(r"var\(\s*(--[^\s,)]+)", text):
        if name not in declared:
            errors.append(f"var({name}) dùng nhưng không được khai báo trong file")
    if not declared:
        errors.append("file token CSS không có biến --tên nào")
    return errors


def main() -> None:
    event = g.read_event()
    root = g.CTX["root"]
    problems = []
    for rel in g.edited_files(event, root):
        if not TOKEN_FILE_RE.search(rel):
            continue
        try:
            text = Path(os.path.join(root, rel)).read_text(encoding="utf-8")
        except OSError as exc:
            problems.append(f"{rel}: không đọc được ({exc})")
            continue
        errs = validate_css(text) if rel.lower().endswith(".css") else validate_json(text)
        problems += [f"{rel}: {e}" for e in errs]
    if problems:
        g.deny("token-validate: file token chưa đạt, sửa rồi lưu lại:\n  - " + "\n  - ".join(problems), count=False)
    g.allow()


main()
