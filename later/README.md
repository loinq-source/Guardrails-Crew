# Tạm cất

`later/mcp/<vai>.json`: máy chủ MCP mà bản cũ khai báo riêng cho từng vai (postgres chỉ đọc, GitHub chỉ đọc...). Đội hiện chỉ nạp máy chủ MCP `crew` của chính nó (`--strict-mcp-config`), nên các file này chưa được dùng. Khi cần một máy chủ cho một vai, thêm vào cấu hình MCP của vai đó trong `monitor/member.py` (`_mcp_config`).
