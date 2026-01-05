import os
from dataclasses import dataclass
from typing import List

# ==============================
# Configuration
# ==============================

# Java source files as of now (Step 1 scope)
SUPPORTED_EXTENSIONS = {".java"}

# Directories to skip during scanning
IGNORED_DIRECTORIES = {
    ".git",
    ".idea",
    "target",        # Maven build
    "build",         # Gradle build
    "out",
    ".gradle",
    ".mvn"
}

# ==============================
# Data Model
# ==============================
@dataclass
class ScannedFile:
    """
    Represents a single scanned source file.
    """
    absolute_path: str
    relative_path: str
    extension: str


# ==============================
# Core Scanner Logic
# ==============================
def scan_directory(project_root: str) -> List[ScannedFile]:
    """
    Recursively scans a Java project directory and returns
    all Java source files found.

    Args:
        project_root (str): Absolute or relative path to Java project

    Returns:
        List[ScannedFile]: Sorted list of discovered Java files
    """
    if not os.path.exists(project_root):
        raise FileNotFoundError(f"Path does not exist: {project_root}")

    if not os.path.isdir(project_root):
        raise NotADirectoryError(f"Not a directory: {project_root}")

    project_root = os.path.abspath(project_root)
    scanned_files: List[ScannedFile] = []

    for root, dirs, files in os.walk(project_root, followlinks=False):
        # Skip ignored directories (modify dirs in-place)
        dirs[:] = [
            d for d in dirs
            if d not in IGNORED_DIRECTORIES
        ]

        for file_name in files:
            extension = os.path.splitext(file_name)[1]

            if extension not in SUPPORTED_EXTENSIONS:
                continue

            absolute_path = os.path.join(root, file_name)
            relative_path = os.path.relpath(absolute_path, project_root)

            scanned_files.append(
                ScannedFile(
                    absolute_path=absolute_path,
                    relative_path=relative_path,
                    extension=extension
                )
            )

    # Deterministic ordering (important for testing & LLM input)
    scanned_files.sort(key=lambda f: f.relative_path)

    if not scanned_files:
        print("Warning: No Java source files found.")

    return scanned_files
