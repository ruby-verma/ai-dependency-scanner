from dataclasses import dataclass
from typing import List
import os


# ==============================
# Data Models
# ==============================

@dataclass(frozen=True)
class JavaImport:
    """
    Represents a single Java import statement.
    """
    raw: str                  # full import line
    package: str              # imported package/class
    is_static: bool
    is_wildcard: bool


@dataclass(frozen=True)
class JavaFileImports:
    """
    Represents all imports found in a Java source file.
    """
    file_path: str
    imports: List[JavaImport]


# ==============================
# Core Parsing Logic
# ==============================

def parse_java_imports(file_path: str) -> JavaFileImports:
    """
    Extracts all import statements from a Java source file.

    Args:
        file_path (str): Absolute path to .java file

    Returns:
        JavaFileImports
    """
    if not file_path.endswith(".java"):
        raise ValueError("Not a Java file")

    imports: List[JavaImport] = []

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()

            # Skip empty lines and comments
            if not line or line.startswith("//") or line.startswith("/*"):
                continue

            if not line.startswith("import"):
                continue

            # Remove trailing semicolon
            line = line.rstrip(";")

            is_static = False

            # Handle static imports
            if line.startswith("import static"):
                is_static = True
                line = line.replace("import static", "", 1).strip()
            else:
                line = line.replace("import", "", 1).strip()

            is_wildcard = line.endswith(".*")

            imports.append(
                JavaImport(
                    raw=line,
                    package=line,
                    is_static=is_static,
                    is_wildcard=is_wildcard
                )
            )

    return JavaFileImports(
        file_path=file_path,
        imports=imports
    )


# ==============================
# Helper Functions
# ==============================

def is_standard_library(import_package: str) -> bool:
    """
    Determines if an import belongs to Java standard library.
    """
    return (
        import_package.startswith("java.")
        or import_package.startswith("javax.")
    )
