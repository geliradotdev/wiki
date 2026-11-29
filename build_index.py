
import json
from pathlib import Path

root = Path(".")
files = {}

for p in root.rglob("*.md"):
    if "node_modules" in p.parts:
        continue

    category = p.parent.name if p.parent != root else "General"

    files.setdefault(category, []).append(
        str(p).replace("\\", "/")
    )

for category in files:
    files[category].sort()

with open("files.json", "w", encoding="utf-8") as f:
    json.dump(files, f, indent=2)

print("Hierarchical files.json generated")
