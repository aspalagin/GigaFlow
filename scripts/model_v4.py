"""Pinned GigaAM v4 MLX assets, including the reviewed inference module."""
from pathlib import Path
import hashlib

REPOSITORY = "zvasil/GigaAM-v4-e2e-rnnt-mlx"
REVISION = "c77e669b5b10778185bef97cfec606f358b5031b"
DIRECTORY = "gigaam-v4-e2e-rnnt-mlx"
HASHES = {
    "zapformer.safetensors": "7c17b9d0372f003bb80521f22c79af696610b43cae0e76c1eb86751647f3f270",
    "v4_rnnt_e2e_tokenizer.model": "f547bcb38e071694ef1ddb25d9d40c86b4ab88cd0b16ab9fd52f27dd52c48e39",
    "gigaam_v4/model.py": "96f4dc393a568bea2784aa4f49adc02c4d9aca4e12eabcc9ed15bcfb27c67096",
    "LICENSE": "d02ed0afc408cb4ed5eb34b233096ad8c3db8b6751cd9385276a6725dbf92925",
    "NOTICE.md": "44dcc55f11380f2124f7d6eaaa7cc1db16d0aed8c2be28f730634cb326c34038",
    "licenses/Apache-2.0.txt": "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
}


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def file_manifest(directory: Path) -> dict:
    if directory.is_symlink():
        raise RuntimeError("Expected a real model directory")
    result = {}
    for name, expected in HASHES.items():
        path = directory / name
        if (path.is_symlink() or not path.is_file() or path.resolve() != directory.resolve() / name
                or digest(path) != expected):
            raise RuntimeError(f"Missing, modified or unsafe GigaAM v4 asset: {name}")
        result[name] = {"bytes": path.stat().st_size, "sha256": expected}
    return result
