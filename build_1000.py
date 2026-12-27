#!/usr/bin/env python3
"""Build a Base64 Hiddify subscription containing the first 1000 unique proxy links."""
import base64
import re
import urllib.request
from pathlib import Path

SOURCE_URL = (
    "https://raw.githubusercontent.com/barry-far/V2ray-config/"
    "main/All_Configs_base64_Sub.txt"
)
LIMIT = 1000
PROTOCOLS = ("vless://", "vmess://", "trojan://", "ss://", "ssr://",
             "hy2://", "hysteria2://", "tuic://", "warp://")

def decode_source(raw: bytes) -> str:
    compact = re.sub(rb"\s+", b"", raw)
    # The source file is Base64; tolerate missing padding.
    compact += b"=" * (-len(compact) % 4)
    return base64.b64decode(compact).decode("utf-8", errors="replace")

def main():
    request = urllib.request.Request(
        SOURCE_URL, headers={"User-Agent": "Hiddify-1000-subscription-builder"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        source_text = decode_source(response.read())

    configs = []
    seen = set()
    for raw_line in source_text.splitlines():
        line = raw_line.strip()
        if line.startswith(PROTOCOLS) and line not in seen:
            seen.add(line)
            configs.append(line)
            if len(configs) == LIMIT:
                break

    if not configs:
        raise SystemExit("No proxy links found. Source format may have changed.")

    title = base64.b64encode("GitHub | Hiddify 1000".encode()).decode()
    output = (
        f"#profile-title: base64:{title}\n"
        "#profile-update-interval: 6\n"
        "#support-url: https://github.com/barry-far/V2ray-config\n"
        + "\n".join(configs) + "\n"
    )

    Path("All_Configs_1000.txt").write_text(output, encoding="utf-8")
    encoded = base64.b64encode(output.encode("utf-8")).decode()
    Path("All_Configs_1000_base64.txt").write_text(encoded, encoding="ascii")
    print(f"Created {len(configs)} unique configs.")

if __name__ == "__main__":
    main()
