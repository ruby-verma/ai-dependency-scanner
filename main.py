import os

from scanner.file_scanner import scan_directory
from scanner.java_import_parser import parse_java_imports

from scanner.build_tool_detector import detect_build_tool
from scanner.maven_parser import (
    parse_pom,
    detect_java_version_from_pom,
)
from scanner.gradle_parser import detect_java_version_from_gradle
from scanner.gradle_dependency_parser import parse_gradle_dependencies
from scanner.gradle_version_catalog_parser import parse_gradle_version_catalog

from scanner.dependency_matrix_builder import build_dependency_matrix
from scanner.dependency_matrix_serializer import save_dependency_matrix
from scanner.file_hasher import hash_files

from scanner.java_upgrade_rules_engine import JavaUpgradeRulesEngine
from scanner.impact_analyzer import find_impacted_files_for_java_upgrade

from scanner.dependency_graph import (
    build_dependency_graph,
    get_impacted_subgraph,
)

from scanner.rewrite_priority_scorer import compute_rewrite_priorities
from scanner.impact_report import save_impact_report
from scanner.dry_run_report import generate_dry_run_report


# ==========================================================
# USER CONFIGURATION
# ==========================================================

JAVA_PROJECT_ROOT = "D:\Workspaces\E-commerce-project-springBoot-master2\JtProject"
BASE_PACKAGE = "com.jtspringproject.JtSpringProject"

# Target Java version (user intent)
JAVA_TO = 21

RULES_DIR = "java_rules"


# ==========================================================
# MAIN
# ==========================================================

def main():
    print("\n🚀 Java Upgrade Dependency Analyzer\n")

    # ------------------------------------------------------
    # 1. Detect build tool
    # ------------------------------------------------------
    build_tool = detect_build_tool(JAVA_PROJECT_ROOT)
    if build_tool is None:
        raise RuntimeError("❌ Could not detect build tool (Maven or Gradle)")

    print(f"🔧 Build tool detected: {build_tool}")

    # ------------------------------------------------------
    # 2. Detect Java version + dependencies
    # ------------------------------------------------------
    if build_tool == "maven":
        pom_path = os.path.join(JAVA_PROJECT_ROOT, "pom.xml")
        java_from = detect_java_version_from_pom(pom_path)
        dependencies = parse_pom(pom_path)

    elif build_tool == "gradle":
        java_from = detect_java_version_from_gradle(JAVA_PROJECT_ROOT)

        deps_direct = parse_gradle_dependencies(JAVA_PROJECT_ROOT)
        deps_catalog = parse_gradle_version_catalog(JAVA_PROJECT_ROOT)

        dependencies = {}
        dependencies.update(deps_direct)
        dependencies.update(deps_catalog)

    if java_from is None:
        raise RuntimeError("❌ Could not detect Java version from build configuration")

    if java_from >= JAVA_TO:
        raise RuntimeError("❌ Target Java version must be higher than current version")

    print(f"☕ Java version detected: {java_from}")
    print(f"⬆️  Target Java version: {JAVA_TO}")

    # ------------------------------------------------------
    # 3. Scan Java files
    # ------------------------------------------------------
    print("\n🔍 Scanning Java source files...")
    scanned_files = scan_directory(JAVA_PROJECT_ROOT)
    print(f"📄 Java files found: {len(scanned_files)}")

    # ------------------------------------------------------
    # 4. Parse Java imports
    # ------------------------------------------------------
    print("\n📦 Parsing Java imports...")
    java_imports = [
        parse_java_imports(f.absolute_path)
        for f in scanned_files
    ]

    # ------------------------------------------------------
    # 5. Hash files (change detection)
    # ------------------------------------------------------
    print("\n🔐 Hashing files...")
    file_hashes = hash_files(scanned_files)

    # ------------------------------------------------------
    # 6. Build dependency matrix
    # ------------------------------------------------------
    print("\n🧠 Building dependency matrix...")
    matrix = build_dependency_matrix(
        scanned_files=scanned_files,
        java_imports=java_imports,
        maven_deps=dependencies,
        base_package=BASE_PACKAGE,
    )

    # ------------------------------------------------------
    # 7. Load Java upgrade rules
    # ------------------------------------------------------
    print("\n📚 Loading Java upgrade rules...")
    rules_engine = JavaUpgradeRulesEngine(RULES_DIR)
    rules = rules_engine.load_rules(java_from, JAVA_TO)

    # ------------------------------------------------------
    # 8. Impact analysis
    # ------------------------------------------------------
    print("\n⚠️  Running impact analysis...")
    impacted_files = find_impacted_files_for_java_upgrade(
        matrix=matrix,
        removed_packages=rules["removed_packages"],
        removed_classes=rules["removed_classes"],
    )

    print(f"🔥 Directly impacted files: {len(impacted_files)}")

    # ------------------------------------------------------
    # 9. Dependency graph + subgraph
    # ------------------------------------------------------
    print("\n🧩 Precomputing dependency graph...")
    graph = build_dependency_graph(matrix)
    subgraph_files = get_impacted_subgraph(graph, list(impacted_files))

    print(f"📌 Files required for LLM context: {len(subgraph_files)}")

    # ------------------------------------------------------
    # 10. Rewrite priority scoring
    # ------------------------------------------------------
    print("\n🎯 Computing rewrite priority scores...")
    compute_rewrite_priorities(
        matrix=matrix,
        impacted_files=impacted_files,
    )

    # ------------------------------------------------------
    # 11. Save dependency matrix
    # ------------------------------------------------------
    save_dependency_matrix(
        matrix=matrix,
        output_path="dependency_matrix.json",
        java_version=str(java_from),
    )

    # ------------------------------------------------------
    # 12. Save impact report
    # ------------------------------------------------------
    save_impact_report(
        impacted_files=impacted_files,
        java_version_from=str(java_from),
        java_version_to=str(JAVA_TO),
        reason="Dynamic Java version upgrade analysis",
        output_path="impact_report.json",
    )

    # ------------------------------------------------------
    # 13. Dry-run report
    # ------------------------------------------------------
    print("\n🧪 DRY RUN REPORT\n")
    print(
        generate_dry_run_report(
            impacted_files=impacted_files,
            java_from=str(java_from),
            java_to=str(JAVA_TO),
        )
    )

    # ------------------------------------------------------
    # Done
    # ------------------------------------------------------
    print("\n✅ Analysis completed successfully")
    print("🧠 Ready for Ollama-driven rewrites\n")


if __name__ == "__main__":
    main()
