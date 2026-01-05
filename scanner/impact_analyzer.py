from typing import Set
from scanner.dependency_matrix_builder import DependencyMatrix


def find_impacted_files_for_java_upgrade(
    matrix: DependencyMatrix,
    removed_packages: Set[str],
    removed_classes: Set[str]
) -> Set[str]:
    impacted_files: Set[str] = set()

    for file_path, info in matrix.files.items():
        for dep in info.external_dependencies:
            for pkg in removed_packages:
                if dep.startswith(pkg):
                    impacted_files.add(file_path)

            for cls in removed_classes:
                if dep.startswith(cls):
                    impacted_files.add(file_path)

    return impacted_files
