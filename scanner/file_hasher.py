import hashlib
from typing import Dict, List
from scanner.file_scanner import ScannedFile


def hash_files(scanned_files: List[ScannedFile]) -> Dict[str, str]:
    """
    Returns a mapping: relative_path -> SHA256 hash
    """
    hashes: Dict[str, str] = {}

    for f in scanned_files:
        sha256 = hashlib.sha256()

        with open(f.absolute_path, "rb") as file:
            for chunk in iter(lambda: file.read(8192), b""):
                sha256.update(chunk)

        hashes[f.relative_path] = sha256.hexdigest()

    return hashes
