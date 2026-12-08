#!/usr/bin/env python3
"""pii-guard (cc-cs): sau mỗi lần đọc dữ liệu, che email, số điện thoại, số thẻ trước khi Claude dùng.

Chạy ở PostToolUse trên mọi công cụ đọc dữ liệu (Read, Grep, Bash, MCP helpdesk...). Gặp PII thì:
- công cụ MCP: thay kết quả bằng bản đã che (updatedMCPToolOutput);
- công cụ khác: chặn kèm bản đã che làm nguồn duy nhất để Claude dùng.
Mọi trường hợp đều ghi audit (chỉ số lượng, không ghi giá trị). Đây là lớp bổ sung: lớp chính là cấm đọc
dữ liệu khách hàng thô ở readonly-guard (deny_read).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import guardlib as g  # noqa: E402


def flatten(node) -> list[str]:
    if isinstance(node, str):
        return [node]
    if isinstance(node, dict):
        return [s for v in node.values() for s in flatten(v)]
    if isinstance(node, (list, tuple)):
        return [s for v in node for s in flatten(v)]
    return []


def main() -> None:
    event = g.read_event()
    tool = event.get("tool_name", "")
    text = "\n".join(flatten(event.get("tool_response")))
    masked, counts = g.mask_pii(text)
    total = sum(counts.values())
    if not total:
        g.allow()
    g.audit("pii-masked", counts=counts)
    summary = ", ".join(f"{k}={v}" for k, v in counts.items() if v)
    out = {"hookSpecificOutput": {"hookEventName": "PostToolUse"}}
    if tool.startswith("mcp__"):
        out["hookSpecificOutput"]["updatedMCPToolOutput"] = [{"type": "text", "text": masked}]
        out["hookSpecificOutput"]["additionalContext"] = f"pii-guard đã che dữ liệu cá nhân ({summary})."
    else:
        out["decision"] = "block"
        out["reason"] = (f"pii-guard: kết quả vừa đọc chứa dữ liệu cá nhân ({summary}). Không dùng, không trích "
                         f"dẫn bản gốc; chỉ dùng bản đã che dưới đây.\n{masked}")
    sys.stdout.write(json.dumps(out, ensure_ascii=False))
    sys.exit(0)


main()
