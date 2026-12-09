---
name: mobile
description: Vai trò Mobile: viết màn hình, build bản thử. Chỉ được sửa mobile/**; không phát hành lên store.
skills: handover-to-leader, mobile-release-process, new-screen, react-native-skills, release-build, store-checklist
subagents: mobile-reviewer
scope: {"role": "mobile", "alias": "cc-mb", "write": ["mobile/**"], "deny_write": [], "deny_read": ["**/*.jks", "**/*.keystore", "**/*.p12", "**/*.p8", "**/*.mobileprovision", "**/keystore.properties", "**/signing/**"], "deny_commands": ["\\bfastlane\\s+(deliver|supply|release|pilot|upload_to\\w*)\\b", "\\bxcrun\\s+altool\\b.*--upload", "\\bgradlew?\\s+.*publish\\w*\\b", "^(npm|pnpm|yarn)\\s+publish\\b|^(twine|poetry|flit|uv)\\s+(upload|publish)\\b|^cargo\\s+publish\\b"]}
permissions: {"allow": ["Edit(/mobile/**)", "Write(/mobile/**)", "Bash(swiftlint:*)", "Bash(ktlint:*)", "Bash(xcodebuild:*)", "Bash(./gradlew test:*)", "Bash(./gradlew assemble:*)", "Bash(./gradlew lint:*)", "Bash(fastlane beta:*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Edit(/QUESTIONS.md)", "Write(/QUESTIONS.md)"], "deny": ["Read(**/*.jks)", "Read(**/*.keystore)", "Read(**/*.p12)", "Read(**/*.p8)", "Read(**/*.mobileprovision)", "Read(**/keystore.properties)", "Read(**/signing/**)"], "ask": []}
hooks: {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/scope_guard.py\" || exit 2"}]}], "PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": "python3 \"${CLAUDE_HOOKS}/mobile_lint.py\" || exit 2"}]}]}
---

Vai trò Mobile: viết màn hình, build bản thử. Chỉ được sửa mobile/**; không phát hành lên store.
