#!/usr/bin/env python3
"""Chép skill cộng đồng từ bản clone đã ghim commit vào vendor/community/ (chỉ file văn bản, kèm PROVENANCE.md).

Dùng:  python3 scripts/dev/vendor-community.py <thư-mục-chứa-các-clone>
Thư mục chứa các clone gồm anthropics_skills, vercel-labs_agent-skills, trailofbits_skills, knowledge-work-plugins (git clone, đúng SHA ghim bên dưới).
Chỉ chép *.md, LICENSE*, metadata.json. Không chép script, workflow, ảnh, zip, yaml: agent không chạy mã chưa review.
Sau khi chép: đọc lại nội dung, rồi chạy build-roles.py để đưa vào plugin theo community_skills.py.
"""
import datetime
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "vendor" / "community"

# skill -> (thư mục clone, đường dẫn trong clone, giấy phép)
SOURCES = {
    "frontend-design": ("anthropics_skills", "skills/frontend-design", "Apache-2.0"),
    "webapp-testing": ("anthropics_skills", "skills/webapp-testing", "Apache-2.0"),
    "mcp-builder": ("anthropics_skills", "skills/mcp-builder", "Apache-2.0"),
    "web-design-guidelines": ("vercel-labs_agent-skills", "skills/web-design-guidelines", "MIT"),
    "react-best-practices": ("vercel-labs_agent-skills", "skills/react-best-practices", "MIT"),
    "composition-patterns": ("vercel-labs_agent-skills", "skills/composition-patterns", "MIT"),
    "react-native-skills": ("vercel-labs_agent-skills", "skills/react-native-skills", "MIT"),
    "differential-review": ("trailofbits_skills", "plugins/differential-review/skills/differential-review", "CC-BY-SA-4.0"),
    "sharp-edges": ("trailofbits_skills", "plugins/sharp-edges/skills/sharp-edges", "CC-BY-SA-4.0"),
    "codeql": ("trailofbits_skills", "plugins/static-analysis/skills/codeql", "CC-BY-SA-4.0"),
    "semgrep": ("trailofbits_skills", "plugins/static-analysis/skills/semgrep", "CC-BY-SA-4.0"),
    "sarif-parsing": ("trailofbits_skills", "plugins/static-analysis/skills/sarif-parsing", "CC-BY-SA-4.0"),
    "docx": ("anthropics_skills", "skills/docx", "Apache-2.0 (theo LICENSE.txt của skill)"),
    "analyze": ("knowledge-work-plugins", "data/skills/analyze", "Apache-2.0"),
    "write-query": ("knowledge-work-plugins", "data/skills/write-query", "Apache-2.0"),
    "validate-data": ("knowledge-work-plugins", "data/skills/validate-data", "Apache-2.0"),
}
PINS = {
    "anthropics_skills": ("https://github.com/anthropics/skills", "c82f95bc9d46711013adb11f692bcd915f559ce0"),
    "vercel-labs_agent-skills": ("https://github.com/vercel-labs/agent-skills", "5a37a6329fbad3666c3207392a6a7c0110e92efb"),
    "knowledge-work-plugins": ("https://github.com/anthropics/knowledge-work-plugins", "dd766e19e97d2aec04c83df34fbde08760e13171"),
    "trailofbits_skills": ("https://github.com/trailofbits/skills", "149d7b21f4067765b82e67029730b42d228ef4b4"),
}
KEEP = lambda p: p.suffix == ".md" or p.name.startswith("LICENSE") or p.name == "metadata.json"  # noqa: E731


def main(base: Path) -> None:
    for repo, (_, sha) in PINS.items():
        head = subprocess.run(["git", "-C", str(base / repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        if head != sha:
            raise SystemExit(f"{repo}: HEAD {head or '?'} khác SHA ghim {sha}")
    for name, (repo, sub, lic) in SOURCES.items():
        src, dest = base / repo / sub, OUT / name
        files = sorted(p for p in src.rglob("*") if p.is_file())
        kept = [p for p in files if KEEP(p)]
        skipped = [p.relative_to(src).as_posix() for p in files if not KEEP(p)]
        lines = []
        for p in kept:
            rel = p.relative_to(src)
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            data = p.read_bytes()
            (dest / rel).write_bytes(data)
            lines.append(f"{hashlib.sha256(data).hexdigest()}  {rel.as_posix()}")
        url, sha = PINS[repo]
        (dest / "PROVENANCE.md").write_text(
            f"# Nguồn: {name}\n\n- Kho: {url}\n- Đường dẫn: `{sub}`\n- Commit ghim: `{sha}`\n- Giấy phép: {lic}\n- Ngày chép: {datetime.date.today().isoformat()}\n"
            "- Đã đọc lại trước khi chép; chỉ chép file văn bản. Không nâng phiên bản trực tiếp: chép lại bằng "
            "`scripts/dev/vendor-community.py` với SHA mới, đọc diff, rồi mở Pull Request.\n"
            f"- Không chép ({len(skipped)} file, không chạy mã chưa review): "
            + (", ".join(f"`{s}`" for s in skipped[:10]) + (f", ... (+{len(skipped) - 10} file)" if len(skipped) > 10 else "") if skipped else "không có") + "\n\n## SHA-256 các file đã chép\n\n```\n"
            + "\n".join(lines) + "\n```\n")
        print(f"{name}: {len(kept)} file, bỏ {len(skipped)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
