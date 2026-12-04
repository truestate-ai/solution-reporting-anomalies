"""Explicit local Docker deployment; no cloud resources are provisioned. Apache-2.0."""
import argparse
import json
import io
import tarfile
import subprocess
from pathlib import Path
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true", help="Build and start a local Docker preview")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Use a port between 1024 and 65535")
    root = Path(__file__).resolve().parent
    slug = json.loads((root / "manifest.json").read_text())["id"]
    image = "truestate-solution-" + slug
    commands = [["docker", "build", "-t", image, "-"], ["docker", "run", "--rm", "--read-only", "--tmpfs", "/tmp:rw,size=64m", "-p", f"127.0.0.1:{args.port}:8080", image]]
    for command in commands:
        print(" ".join(command), flush=True)
        if args.execute:
            if command[1] == "build":
                source = io.BytesIO()
                manifest = json.loads((root / "manifest.json").read_text())
                with tarfile.open(fileobj=source, mode="w") as archive:
                    for name in ["manifest.json", *manifest["files"]]:
                        path = Path(name)
                        if path.is_absolute() or ".." in path.parts or (root / path).is_symlink():
                            raise ValueError("Deployment source must be an explicit package file")
                        archive.add(root / path, arcname=name, recursive=False)
                subprocess.run(command, input=source.getvalue(), cwd=root, check=True)
            else:
                subprocess.run(command, cwd=root, check=True)
