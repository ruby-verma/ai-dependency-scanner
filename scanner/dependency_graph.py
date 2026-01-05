from collections import defaultdict
from typing import Dict, Set, List

from scanner.dependency_matrix_builder import DependencyMatrix

def build_dependency_graph(
    matrix: DependencyMatrix
) -> Dict[str, Set[str]]:
    """
    Builds a directed dependency graph.

    Edge direction:
      A -> B  means  A depends on B
    """
    graph: Dict[str, Set[str]] = {}

    for file_path, info in matrix.files.items():
        graph[file_path] = set(info.internal_dependencies)

    return graph

def compute_reverse_dependencies(
    graph: Dict[str, Set[str]]
) -> Dict[str, Set[str]]:
    """
    Builds a reverse dependency graph.

    Edge direction:
      B -> A  means  A depends on B
    """
    reverse_graph: Dict[str, Set[str]] = defaultdict(set)

    for src, deps in graph.items():
        for dep in deps:
            reverse_graph[dep].add(src)

    return reverse_graph


def get_impacted_subgraph(
    graph: Dict[str, Set[str]],
    starting_files: List[str]
) -> Set[str]:
    """
    Returns all files reachable from the starting files
    (DFS traversal).
    """
    visited: Set[str] = set()

    def dfs(file_path: str):
        if file_path in visited:
            return
        visited.add(file_path)

        for dep in graph.get(file_path, []):
            dfs(dep)

    for f in starting_files:
        dfs(f)

    return visited


def get_leaf_nodes(matrix: DependencyMatrix) -> Set[str]:
    """
    Returns files that have no internal dependencies.
    """
    return {
        file_path
        for file_path, info in matrix.files.items()
        if info.is_leaf
    }
