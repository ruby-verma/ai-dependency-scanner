from typing import Dict, List
from dataclasses import dataclass

from scanner.file_scanner import ScannedFile
from scanner.java_import_parser import JavaFileImports, is_standard_library
from scanner.maven_parser import MavenDependency


# ==============================
# Data Model
# ==============================

@dataclass
class FileDependencyInfo:
    internal_dependencies: List[str]
    external_dependencies: List[str]
    is_leaf: bool = False
    rewrite_priority: int = 0


@dataclass
class DependencyMatrix:
    files: Dict[str, FileDependencyInfo]
    libraries: Dict[str, List[str]]  # library -> files using it


# ==============================
# Core Logic
# ==============================

def build_dependency_matrix(
    scanned_files: List[ScannedFile],
    java_imports: List[JavaFileImports],
    maven_deps: List[MavenDependency],
    base_package: str
) -> DependencyMatrix:
    """
    Builds a dependency matrix from scanned files, imports and Maven deps.
    """

    files_matrix: Dict[str, FileDependencyInfo] = {}
    libraries_usage: Dict[str, List[str]] = {}

    for file_imports in java_imports:
        internal = []
        external = []

        for imp in file_imports.imports:
            if is_standard_library(imp.package):
                continue

            if imp.package.startswith(base_package):
                internal.append(imp.package)
            else:
                external.append(imp.package)

        files_matrix[file_imports.file_path] = FileDependencyInfo(
            internal_dependencies=internal,
            external_dependencies=external
        )

        for lib in external:
            libraries_usage.setdefault(lib, []).append(file_imports.file_path)

    matrix = DependencyMatrix(
        files=files_matrix,
        libraries=libraries_usage
    )

    # ----------------------------------
    # Compute leaf nodes
    # ----------------------------------
    for file_path, info in matrix.files.items():
        info.is_leaf = len(info.internal_dependencies) == 0

    return matrix
