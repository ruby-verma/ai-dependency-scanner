from scanner.dependency_matrix_builder import DependencyMatrix
from scanner.dependency_graph import build_dependency_graph, compute_reverse_dependencies


def compute_rewrite_priorities(
    matrix: DependencyMatrix,
    impacted_files: set
) -> None:
    """
    Mutates matrix.files[*].rewrite_priority in-place.
    """
    graph = build_dependency_graph(matrix)
    reverse_graph = compute_reverse_dependencies(graph)

    for file_path, info in matrix.files.items():
        score = 0

        # 1️⃣ Leaf node bonus
        if info.is_leaf:
            score += 40

        # 2️⃣ Directly impacted
        if file_path in impacted_files:
            score += 30

        # 3️⃣ Fewer internal dependencies = safer
        dep_count = len(info.internal_dependencies)
        score += max(0, 20 - dep_count * 5)

        # 4️⃣ Many dependents = risky
        dependent_count = len(reverse_graph.get(file_path, []))
        score -= dependent_count * 5

        # Clamp score
        info.rewrite_priority = max(0, min(100, score))
