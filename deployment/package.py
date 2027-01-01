"""Run after npm run build in frontend. Bundle only the Windows runtime files."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
output = root / "dist" / "Weaving-Mill-Windows.zip"
output.parent.mkdir(exist_ok=True)
files = [
    "backend/server.js", "backend/package.json", "backend/package-lock.json",
    "backend/scripts/createAdmin.js", "bot-backend/app.py", "bot-backend/config.py",
    "frontend/build/index.html", "frontend/build/asset-manifest.json",
]
for folder in ("config", "controllers", "middleware", "models", "routes"):
    files.extend(root.glob(f"backend/{folder}/*.js"))
for folder in ("database", "routes", "services"):
    files.extend(root.glob(f"bot-backend/{folder}/*.py"))
files.extend(root.glob("frontend/build/static/**/*"))
for name in ("model_quint8_avx2.onnx", "tokenizer.json", "LICENSE.txt", "NOTICE.txt"):
    files.append(f"bot-backend/models/minilm/{name}")

with ZipFile(output, "w", ZIP_DEFLATED) as archive:
    for item in files:
        path = root / item
        if path.is_dir() or path.suffix == ".map":
            continue
        archive.write(path, path.relative_to(root))
    for name in ("mill.py", "Setup.cmd", "Start Mill.cmd", "Read me.txt"):
        archive.write(root / "deployment" / name, name)
    requirements = (root / "bot-backend/requirements.txt").read_text().splitlines()
    local = [line for line in requirements if not line.startswith("gunicorn")]
    archive.writestr("bot-backend/requirements.txt", "\n".join(local) + "\n")
print(output)
