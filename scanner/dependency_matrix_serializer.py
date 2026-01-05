import json
from datetime import datetime
from typing import Dict
from scanner.dependency_matrix_builder import DependencyMatrix


def dependency_matrix_to_dict(matrix: DependencyMatrix) -> Dict:
    return {
        "files": {
            file_path: {
                "internal_dependencies": info.internal_dependencies,
                "external_dependencies": info.external_dependencies,
                "is_leaf": info.is_leaf,
                "rewrite_priority": info.rewrite_priority
            }
            for file_path, info in matrix.files.items()
        },
        "libraries": matrix.libraries
    }


def save_dependency_matrix(
    matrix: DependencyMatrix,
    output_path: str,
    java_version: str
) -> None:
    payload = {
        "metadata": {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "java_version": java_version
        },
        "dependency_matrix": dependency_matrix_to_dict(matrix)
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"💾 Dependency matrix saved to: {output_path}")
