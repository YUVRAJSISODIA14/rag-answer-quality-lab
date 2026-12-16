import json
import pathlib

CHUNK_WORDS = 200   # words per chunk
OVERLAP = 40        # words shared between neighbouring chunks

data_dir = pathlib.Path("data")
chunks = []

for path in sorted(data_dir.glob("*.txt")):
    words = path.read_text(encoding="utf-8").split()
    step = CHUNK_WORDS - OVERLAP
    for i, start in enumerate(range(0, len(words), step)):
        piece = words[start:start + CHUNK_WORDS]
        chunks.append({
            "id": f"{path.stem}_{i}",
            "source": path.name,
            "text": " ".join(piece),
        })
        if start + CHUNK_WORDS >= len(words):
            break

with open("data/chunks.json", "w", encoding="utf-8") as f:
    json.dump(chunks, f, ensure_ascii=False, indent=2)

print(f"{len(chunks)} chunks from {len(list(data_dir.glob('*.txt')))} files")
