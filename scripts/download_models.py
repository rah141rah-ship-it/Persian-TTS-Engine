#!/usr/bin/env python3
"""Download the separately licensed tiny-ava and Persian G2P ONNX weights."""
from pathlib import Path
from urllib.request import Request, urlopen

BASE_TTS = "https://huggingface.co/mehdi-hf/tiny-ava/resolve/main/"
BASE_G2P = "https://raw.githubusercontent.com/mallahyari/tiny-ava/main/"
FILES = {
    "tiny-ava-v2.onnx": (BASE_TTS, "onnx/tiny-ava-v2.onnx"),
    "g2p_encoder.onnx": (BASE_G2P, "demo/assets/g2p/g2p_encoder.onnx"),
    "g2p_decoder.onnx": (BASE_G2P, "demo/assets/g2p/g2p_decoder.onnx"),
}
DEST = Path("models")


def download(name: str, base: str, remote: str) -> None:
    target = DEST / name
    if target.exists() and target.stat().st_size:
        print(f"Already present: {target}")
        return
    temporary = target.with_suffix(target.suffix + ".part")
    url = base + remote
    print(f"Downloading {name} ...")
    request = Request(url, headers={"User-Agent": "Persian-TTS-Engine/0.1"})
    with urlopen(request, timeout=60) as response, temporary.open("wb") as output:
        total = int(response.headers.get("Content-Length", "0"))
        received = 0
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            output.write(chunk)
            received += len(chunk)
            if total:
                print(f"  {received * 100 // total}%", end="\r", flush=True)
    if temporary.stat().st_size < 1024:
        temporary.unlink(missing_ok=True)
        raise RuntimeError(f"Downloaded file is unexpectedly small: {name}")
    temporary.replace(target)
    print(f"Saved: {target} ({target.stat().st_size:,} bytes)")


if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    for filename, (base, source) in FILES.items():
        download(filename, base, source)
    print("Models ready. Model weights require CC BY 4.0 attribution.")
