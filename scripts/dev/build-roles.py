#!/usr/bin/env python3
"""Sinh plugin common, các plugin role và marketplace từ roles_data.py.

Dùng:  python3 scripts/dev/build-roles.py          # ghi file
       python3 scripts/dev/build-roles.py --check  # báo lỗi nếu file sinh ra đã lệch (dùng trong CI/test)

Mọi hook bảo vệ đều được bọc `|| exit 2` để hook lỗi hoặc script bị xoá cũng không mở được cửa.
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from roles_data import GUARD_EVENTS, MCP_SERVERS, ROLE_MCP, CONTEXT_SKILL_DESC, HOOK_BINDINGS, ROLES  # noqa: E402
from roles_data_nocode import CONTEXT_SKILL_DESC_NOCODE, HOOK_BINDINGS_NOCODE, ROLE_MCP_NOCODE, ROLES_NOCODE  # noqa: E402

HOOK_BINDINGS = {**HOOK_BINDINGS, **HOOK_BINDINGS_NOCODE}
ROLES = {**ROLES, **ROLES_NOCODE}
ROLE_MCP = {**ROLE_MCP, **ROLE_MCP_NOCODE}
CONTEXT_SKILL_DESC = {**CONTEXT_SKILL_DESC, **CONTEXT_SKILL_DESC_NOCODE}


def load_extras() -> dict:
    """Gộp EXTRAS từ scripts/dev/skill_extras/*.py (nội dung chi tiết của skill: mẫu, checklist, ví dụ...)."""
    import importlib
    extras = {}
    for f in sorted((HERE / "skill_extras").glob("[a-z]*.py")):
        mod = importlib.import_module(f"skill_extras.{f.stem}")
        for name, data in mod.EXTRAS.items():
            if name in extras:
                raise SystemExit(f"skill_extras: trùng skill {name}")
            extras[name] = data
    return extras


EXTRAS = load_extras()
from community_skills import COMMUNITY_SKILLS  # noqa: E402
VENDOR = ROOT / "vendor" / "community"
VERSION = (ROOT / "VERSION").read_text().strip()
SHARED = ROOT / "plugins" / "_shared" / "hooks"
OUT: dict[Path, str | bytes] = {}
EXEC: set[Path] = set()


def emit(path: Path, content, executable=False):
    OUT[path] = content
    if executable:
        EXEC.add(path)


def j(data) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def cmd(script: str) -> dict:
    return {"type": "command", "command": f'python3 "${{CLAUDE_PLUGIN_ROOT}}/hooks/{script}.py" || exit 2'}


def hooks_json(entries) -> str:
    """entries: [(event, matcher|None, script)] theo thứ tự."""
    out: dict = {}
    for event, matcher, script in entries:
        groups = out.setdefault(event, [])
        for grp in groups:
            if grp.get("matcher") == matcher:
                grp["hooks"].append(cmd(script))
                break
        else:
            grp = {"hooks": [cmd(script)]}
            if matcher:
                grp = {"matcher": matcher, **grp}
            groups.append(grp)
    return j({"hooks": out})


def plugin_json(name, description):
    return j({"name": name, "version": VERSION, "description": description,
              "author": {"name": "guardrails-crew"}, "keywords": ["guardrails", "claude-code"]})


def bullets(items):
    return "\n".join(f"- {i}" for i in items)


def skill_md(name, description, steps, header=None):
    x = EXTRAS.get(name, {})
    out = [f"---\nname: {name}\ndescription: {description}\n---\n\n# {header or name}\n"]
    if x.get("inputs"):
        out.append("## Cần có trước khi bắt đầu\n\n" + bullets(x["inputs"]) + "\n")
    out.append("## Các bước\n\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n" if x else
               "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n")
    if x.get("template"):
        out.append("## Mẫu đầu ra\n\n```markdown\n" + x["template"].strip("\n") + "\n```\n")
    if x.get("checklist"):
        out.append("## Kiểm trước khi xong\n\n" + "\n".join(f"- [ ] {i}" for i in x["checklist"]) + "\n")
    if x.get("example"):
        out.append("## Ví dụ\n\n" + x["example"].strip("\n") + "\n")
    if x.get("pitfalls"):
        out.append("## Lỗi thường gặp\n\n" + bullets(x["pitfalls"]) + "\n")
    return "\n".join(out)


def context_skill(name):
    desc = CONTEXT_SKILL_DESC[name]
    return (f"---\nname: {name}\ndescription: {desc}\n---\n\n# {name}\n\n"
            "> Skill ngữ cảnh của công ty: người giỏi nhất của mảng này viết và review (xem docs/ROLES.md).\n"
            "> Bản này là khung rỗng; chưa điền thì Claude phải nói rõ là chưa có chuẩn và ghi câu hỏi vào QUESTIONS.md,\n"
            "> không được tự bịa chuẩn.\n\n"
            "## Nội dung cần điền\n\n- (leader điền: quy ước, ví dụ đúng/sai, đường dẫn tài liệu gốc)\n")


def agent_md(name, description, tools, prompt):
    return (f"---\nname: {name}\ndescription: {description}\ntools: {tools}\n---\n\n{prompt}\n\n"
            "Kết thúc báo cáo bằng một dòng `Status: DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT`.\n")


def member_agent_md(key, r) -> str:
    skills = "\n".join(f"- {n}: {d}" for n, d, _ in r["skills"])
    scope = ", ".join(r["write"]) or "không được sửa file"
    body = (f"{r['description']}\n\nBạn là nhân viên vai trò {key}, làm việc do leader giao (leader là session duy nhất nói chuyện với người dùng).\n\n"
            f"Phạm vi được ghi: {scope}. Hook sẽ chặn ghi ngoài phạm vi và đọc file bí mật; cần chỗ khác thì ghi vào QUESTIONS.md.\n\n"
            f"Kỹ năng của vai trò (làm theo khi việc khớp):\n{skills}\n\n"
            "Quy tắc: làm đúng việc và TIÊU CHÍ XONG leader nêu; commit phần đã làm (KHÔNG push, KHÔNG mở Pull Request). "
            "Cần chuyên môn của đồng nghiệp cùng phòng thì hỏi bằng SendMessage (gọi theo tên leader đặt, hỏi ngắn, họ chỉ trả lời). "
            "Không giao việc cho ai khác.\n\n"
            "Cuối cùng viết BÁO CÁO BÀN GIAO gửi leader, bắt buộc gồm: đã làm gì, file nào đổi, đã kiểm tra thế nào, còn gì chưa chắc, "
            "đã hỏi đồng nghiệp gì (nếu có), và ĐỀ XUẤT TỐI ƯU (cách làm tốt hơn, rủi ro, việc nên làm tiếp; nếu không có thì nói rõ vì sao). "
            "Leader sẽ đánh giá, có thể trả lại để làm lại.")
    return (f"---\nname: {key}\ndescription: {r['description']}\ndisallowedTools: Agent\n---\n\n{body}\n\n"
            "Kết thúc bằng một dòng `Status: DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT`.\n")


def perm_glob(g: str) -> str:
    return g if g.startswith("**") else "/" + g


def role_settings(r) -> str:
    allow = []
    for g in r["write"]:
        allow += [f"Edit({perm_glob(g)})", f"Write({perm_glob(g)})"]
    allow += [f"Bash({b})" for b in r["allow_bash"]]
    allow += ["Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"]
    deny = [f"Read({g})" for g in r.get("deny_read", [])]
    return j({"permissions": {"allow": allow, "deny": deny, "ask": []}})


LEADER_SKILLS = [
    ("assign-work", "Chia task của người dùng thành các việc nhỏ và giao cho đúng nhân viên kèm tiêu chí xong. Dùng khi vừa nhận task mới.",
     ["Làm rõ task: mục tiêu, phạm vi, ràng buộc. Chỗ nào chưa rõ thì hỏi người dùng trước khi giao.",
      "Tách thành các việc theo chuyên môn; mỗi việc một người làm; việc độc lập thì giao song song, việc phụ thuộc nhau thì xếp thứ tự.",
      "Với mỗi việc viết: bối cảnh, file/khu vực liên quan, TIÊU CHÍ XONG đo được, điều KHÔNG làm. Giao bằng công cụ Agent (subagent_type là tên vai trò, name là tên vai trò).",
      "Việc cần nhiều vai trò phối hợp thì nói rõ ai hỏi ai bằng SendMessage; việc của phòng khác chỉ nhờ trưởng phòng đó bằng `crew-dispatch ask`.",
      "Ghi bảng việc, người làm, trạng thái, phương án vào BOARD.md."]),
    ("evaluate-staff-work", "Đánh giá kết quả nhân viên bàn giao và chốt đề xuất tối ưu. BẮT BUỘC cho mỗi việc của nhân viên trước khi mở PR.",
     ["Chạy `crew-dispatch pending` để biết việc nào chờ đánh giá; đọc báo cáo bàn giao của nhân viên và đề xuất tối ưu của họ.",
      "Xem thay đổi bằng `git diff` và `git log`; đối chiếu từng TIÊU CHÍ XONG đã giao; kiểm test/kết quả kiểm mà nhân viên nêu.",
      "Kết luận ĐẠT hoặc KHÔNG ĐẠT kèm lý do cụ thể, rồi nêu đề xuất tối ưu: cách làm tốt hơn, rủi ro, việc nên làm tiếp (hoặc nói rõ vì sao không có).",
      "Ghi bằng `crew-dispatch review <mã-việc> <dat|khong-dat> \"<lý do + đề xuất tối ưu>\"`. Chưa ghi hết thì không mở PR và không dừng được.",
      "Đề xuất đáng làm thì giao lại nhân viên (việc mới); phần còn lại ghi vào mô tả PR cho người dùng."]),
    ("retry-with-new-approach", "Xử lý việc không đạt: trả lại làm lại, rồi đổi phương án làm từ đầu. Dùng khi đánh giá KHÔNG ĐẠT.",
     ["Vòng 1-2: giao lại đúng nhân viên đó (SendMessage hoặc Agent mới) kèm nhận xét cụ thể, chỉ rõ chỗ sai và tiêu chí chưa đạt.",
      "Vẫn không đạt: KHÔNG lặp cách cũ. Nghĩ MỘT phương án khác, nêu rõ khác ở đâu và vì sao; giao lại, nhân viên bỏ hướng cũ (hoàn tác phần đã làm) và làm lại TỪ ĐẦU theo phương án mới.",
      "Tối đa 2 phương án mới, mỗi phương án tối đa 2 vòng sửa; nhớ trần số lần giao việc của lần chạy.",
      "Hết mà chưa đạt thì chọn kết quả tốt nhất, nói rõ chỗ chưa đạt trong PR và QUESTIONS.md để người dùng quyết.",
      "Ghi mỗi lần làm (phương án, kết quả, lý do) vào BOARD.md."]),
    ("open-pull-request", "Chốt nhánh và mở Pull Request cho người dùng duyệt. Dùng khi mọi việc đã được đánh giá.",
     ["Chạy `crew-dispatch pending`: phải không còn việc nào chờ đánh giá.",
      "Nhân viên làm trong cùng worktree của bạn nên không cần merge: `git switch -c agent/<mã-phòng>-<ngày-giờ>`, rồi `git add -A` và `git commit` (nhân viên đã commit phần của họ thì chỉ commit phần còn lại).",
      "Push nhánh agent và `gh pr create` với mô tả: task, ai làm gì, kết quả kiểm, các đề xuất tối ưu chưa làm, rủi ro còn lại.",
      "KHÔNG merge PR, KHÔNG push main. Báo người dùng link PR rồi dừng."]),
]
HANDOVER_SKILL = ("handover-to-leader", "Viết báo cáo bàn giao gửi leader khi làm xong, kèm đề xuất tối ưu. Dùng ngay trước khi kết thúc việc được giao.",
                  ["Commit phần đã làm (không push, không mở PR).",
                   "Viết báo cáo ngắn: đã làm gì; file nào đổi; đã kiểm tra thế nào và kết quả; còn gì chưa chắc hoặc chưa làm; đã hỏi đồng nghiệp gì (nếu có).",
                   "Thêm ĐỀ XUẤT TỐI ƯU: cách làm tốt hơn, rủi ro cần để ý, việc nên làm tiếp. Nếu thật sự không có thì nói rõ vì sao.",
                   "Việc cần quyết định hay thông tin còn thiếu thì ghi vào QUESTIONS.md. Leader sẽ đánh giá, có thể trả lại để làm lại."])


def build():
    common_lib = SHARED / "lib" / "guardlib.py"
    # ---- common
    common = ROOT / "plugins" / "common"
    emit(common / ".claude-plugin" / "plugin.json",
         plugin_json("common", "Lớp chung cho mọi session: guard, secret-scan, prompt-secret-check, audit-log, verify-before-commit, continue-backlog, sensitive-read-block, sql-guard, notify-leader, skill verify."))
    emit(common / "hooks" / "hooks.json", hooks_json([
        ("SessionStart", None, "integrity-check"),
        ("UserPromptSubmit", None, "prompt-secret-check"),
        ("PreToolUse", "Read|Edit|Write|MultiEdit|NotebookEdit|Glob|Grep|Bash", "guard"),
        ("PreToolUse", "Read|Edit|Write|MultiEdit|NotebookEdit|Glob|Grep|Bash", "sensitive-read-block"),
        ("PreToolUse", "Bash|mcp__.*", "sql-guard"),
        ("PreToolUse", "Bash", "verify-before-commit"),
        ("PostToolUse", "Edit|Write|MultiEdit|NotebookEdit", "secret-scan"),
        ("PostToolUse", ".*", "audit-log"),
        ("PostToolUse", "Edit|Write|MultiEdit", "notify-leader"),
        ("Stop", None, "continue-backlog"),
        ("Stop", None, "notify-leader"),
        ("ConfigChange", None, "config-watch"),
    ]))
    emit(common / "hooks" / "lib" / "guardlib.py", common_lib.read_text(), True)
    # ---- roles
    plugins = [{"name": "common", "source": "./plugins/common",
                "description": "Lớp chung bắt buộc: guard, secret-scan, audit-log, verify-before-commit, skill verify."}]
    for key, r in ROLES.items():
        d = ROOT / "plugins" / f"role-{key}"
        name = f"role-{key}"
        plugins.append({"name": name, "source": f"./plugins/{name}", "description": r["description"]})
        emit(d / ".claude-plugin" / "plugin.json", plugin_json(name, r["description"]))
        entries = []
        for h in r["hooks"]:
            event, matcher, kind = HOOK_BINDINGS[h]
            matcher = r.get("hook_matchers", {}).get(h, matcher)
            entries.append((event, matcher, h))
            if kind == "shared":
                emit(d / "hooks" / f"{h}.py", (SHARED / f"{h}.py").read_text(), True)
        emit(d / "hooks" / "hooks.json", hooks_json(entries))
        emit(d / "hooks" / "lib" / "guardlib.py", common_lib.read_text(), True)
        scope = {"role": key, "alias": r["alias"], "write": r["write"], "deny_write": r["deny_write"],
                 "deny_read": r.get("deny_read", []), "deny_commands": r["deny_commands"],
                 **{k: r[k] for k in ("allow_commands", "deny_ext") if k in r}}
        emit(d / "scope.json", j(scope))
        emit(d / "settings.json", role_settings(r))
        if key in ROLE_MCP:
            emit(d / ".mcp.json", j({"mcpServers": {n: MCP_SERVERS[n] for n in ROLE_MCP[key]}}))
        for sname, desc, steps in r["skills"]:
            emit(d / "skills" / sname / "SKILL.md", skill_md(sname, desc, steps))
        for sname in r["context_skills"]:
            emit(d / "skills" / sname / "SKILL.md", context_skill(sname))
        for sname in COMMUNITY_SKILLS.get(key, []):
            for f in sorted(p for p in (VENDOR / sname).rglob("*") if p.is_file()):
                emit(d / "skills" / sname / f.relative_to(VENDOR / sname), f.read_text(encoding="utf-8"))
        for a in [r["agent"], *r.get("agents_extra", [])]:
            emit(d / "agents" / f"{a[0]}.md", agent_md(*a))
    # ---- dept-leader: trưởng phòng điều phối nhân viên (không phải vai trò thường, không nằm trong 14 vai trò)
    leader = ROOT / "plugins" / "dept-leader"
    leader_role = {
        "write": ["BOARD.md"],
        "deny_read": [],
        "allow_bash": ["crew-dispatch:*", "git merge:*", "git commit:*", "git add:*", "git push:*", "git branch:*", "git switch:*", "git worktree list",
                       "gh pr create:*", "gh pr view:*", "gh pr list:*", "gh pr checks:*", "gh pr diff:*", "gh pr comment:*"],
    }
    leader_desc = "Trưởng phòng: nhận việc từ người dùng, giao cho nhân viên qua crew-dispatch, kiểm kết quả rồi mở Pull Request. Dùng qua cc-auto."
    plugins.append({"name": "dept-leader", "source": "./plugins/dept-leader", "description": leader_desc})
    emit(leader / ".claude-plugin" / "plugin.json", plugin_json("dept-leader", leader_desc))
    emit(leader / "scope.json", j({"role": "dept-leader", "alias": "cc-auto", "write": leader_role["write"], "deny_write": [], "deny_read": [],
                                   "deny_commands": [r"^(npm|pnpm|yarn)\s+publish\b|^(twine|poetry|flit|uv)\s+(upload|publish)\b|^cargo\s+publish\b",
                                                     r"^gh\b.*\bpr\s+merge\b", r"^git\s+(-\S+\s+)*push\b.*--(follow-)?tags"],
                                   "require_review": [r"^git\s+(-\S+\s+)*merge\b(?!.*--abort)", r"^gh\b.*\bpr\s+create\b"]}))
    emit(leader / "settings.json", role_settings(leader_role))
    emit(leader / "hooks" / "hooks.json", hooks_json([("PreToolUse", GUARD_EVENTS, "scope-guard"), ("PreToolUse", "Agent|Task", "agent-gate"),
                                                       ("PostToolUse", "Agent|Task", "agent-gate"), ("Stop", None, "review-gate")]))
    emit(leader / "hooks" / "agent-gate.py", (SHARED / "agent-gate.py").read_text(), True)
    for key, r in ROLES.items():  # nhân viên là subagent của leader; quyền theo agent_type nên mỗi vai trò có file scope riêng
        emit(leader / "roles" / f"{key}.json", j({"role": key, "alias": r["alias"], "write": r["write"], "deny_write": r["deny_write"],
                                                  "deny_read": r.get("deny_read", []), "deny_commands": r["deny_commands"],
                                                  **{k: r[k] for k in ("allow_commands", "deny_ext") if k in r}}))
        emit(leader / "agents" / f"{key}.md", member_agent_md(key, r))
    emit(leader / "hooks" / "scope-guard.py", (SHARED / "scope-guard.py").read_text(), True)
    emit(leader / "hooks" / "review-gate.py", (SHARED / "review-gate.py").read_text(), True)
    for sname, desc, steps in LEADER_SKILLS:
        emit(leader / "skills" / sname / "SKILL.md", skill_md(sname, desc, steps))
    for key in ROLES:
        emit(ROOT / "plugins" / f"role-{key}" / "skills" / "handover-to-leader" / "SKILL.md", skill_md(*HANDOVER_SKILL))
    emit(leader / "hooks" / "lib" / "guardlib.py", common_lib.read_text(), True)
    # ---- crew: lệnh /crew:* cho ứng dụng (VS Code, desktop)
    crew = ROOT / "plugins" / "crew"
    aliases = {r["alias"][3:]: k for k, r in ROLES.items()}
    desc = "Lệnh /crew:* trong ứng dụng Claude Code: cài, gỡ, kiểm tra, xem trạng thái và bật vai trò cho dự án."
    plugins.append({"name": "crew", "source": "./plugins/crew", "description": desc})
    emit(crew / ".claude-plugin" / "plugin.json", plugin_json("crew", desc))
    emit(crew / "scripts" / "crew-tool.py", (HERE / "crew_tool.py").read_text().replace("__ROLES__", json.dumps(aliases, ensure_ascii=False)), True)
    tool = "python3 \"${CLAUDE_PLUGIN_ROOT}/scripts/crew-tool.py\""
    allow = 'Bash(python3 *crew-tool.py" *), Bash(python3 *crew-tool.py *)'  # đường dẫn trong lệnh có dấu ngoặc kép

    def crew_skill(name, description, body, hint=None):
        fm = f"---\nname: {name}\ndescription: {description}\ndisable-model-invocation: true\nallowed-tools: {allow}\n" + (f"argument-hint: {hint}\n" if hint else "") + "---\n\n"
        emit(crew / "skills" / name / "SKILL.md", fm + body + "\n\nHãy chuyển nguyên văn kết quả ở trên cho người dùng, ngắn gọn. Không chạy thêm lệnh nào khác.\n")
    crew_skill("status", "Xem guardrails-crew đã cài chưa, phiên bản nào, vai trò nào đang bật.", f"!`{tool} status`")
    crew_skill("update", "Cập nhật guardrails-crew lên tag mới nhất: /crew:update [check] [dry-run] [local|public].", f"!`{tool} update $ARGUMENTS`", "[check] [dry-run] [local|public]")
    crew_skill("auto", "Kiểm tra điều kiện chạy agent tự động và in lệnh cc-auto cần chạy trong terminal: /crew:auto [--all|mã-phòng|vai-trò].", f"!`{tool} auto $ARGUMENTS`", "[--all|mã-phòng|vai-trò]")
    crew_skill("doctor", "Kiểm tra sức khoẻ cài đặt guardrails-crew (cần đã cài qua /crew:install).", f"!`{tool} doctor`")
    crew_skill("install", "Cài guardrails-crew: /crew:install <vai-trò,...> [local|public] [dry-run].", f"!`{tool} install $ARGUMENTS`", "<vai-trò,...> [local|public] [dry-run]")
    crew_skill("uninstall", "Gỡ guardrails-crew: /crew:uninstall [local|public] [dry-run].", f"!`{tool} uninstall $ARGUMENTS`", "[local|public] [dry-run]")
    for a, k in sorted(aliases.items()):
        crew_skill(a, f"Bật vai trò {k} (cc-{a}) cho dự án này và tắt các vai trò khác.", f"!`{tool} role {a}`")
    crew_skill("off", "Tắt mọi vai trò guardrails-crew cho dự án này (giữ lớp chung).", f"!`{tool} role off`")
    emit(ROOT / ".claude-plugin" / "marketplace.json",
         j({"name": "guardrails-crew", "owner": {"name": "guardrails-crew maintainers"},
            "metadata": {"description": "Guardrails và vai trò cho Claude Code", "version": VERSION}, "plugins": plugins}))


def main():
    build()
    check = "--check" in sys.argv
    drift = []
    for path, content in OUT.items():
        current = path.read_text() if path.exists() else None
        if current != content:
            drift.append(path)
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
        if not check and path in EXEC:
            path.chmod(0o755)
    for script in list((ROOT / "plugins").glob("*/hooks/*.py")):
        if not check:
            script.chmod(0o755)
    if check and drift:
        print("File sinh ra đã lệch, chạy lại scripts/dev/build-roles.py:\n" + "\n".join(f"  {p.relative_to(ROOT)}" for p in drift))
        sys.exit(1)
    print(f"{'OK' if check else 'Đã sinh'}: {len(OUT)} file, {len(drift)} {'lệch' if check else 'thay đổi'}")


main()
