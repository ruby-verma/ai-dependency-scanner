import os

from scanner.file_scanner import scan_directory
from scanner.java_import_parser import parse_java_imports
from scanner.maven_parser import (
    parse_pom,
    detect_java_version_from_pom,
)
from scanner.gradle_parser import detect_java_version_from_gradle
from scanner.build_tool_detector import detect_build_tool
from scanner.dependency_matrix_builder import build_dependency_matrix
from scanner.dependency_matrix_serializer import save_dependency_matrix
from scanner.file_hasher import hash_files
from scanner.java_upgrade_rules_engine import JavaUpgradeRulesEngine
from scanner.impact_analyzer import find_impacted_files_for_java_upgrade
from scanner.impact_report import save_impact_report
from scanner.dry_run_report import generate_dry_run_report
from scanner.gradle_dependency_parser import parse_all_gradle_dependencies


# ==========================================================
# USER CONFIGURATION
# ==========================================================

JAVA_PROJECT_ROOT = "D:\Workspaces\E-commerce-project-springBoot-master2\JtProject"
BASE_PACKAGE = "com.jtspringproject.JtSpringProject"

# Target Java version (user intent / VS Code command input later)
JAVA_TO = 21

RULES_DIR = "java_rules"


# ==========================================================
# MAIN
# ==========================================================

def main():
    print("🚀 Java Upgrade Dependency Scanner\n")

    # ------------------------------------------------------
    # 1. Detect build tool
    # ------------------------------------------------------
    build_tool = detect_build_tool(JAVA_PROJECT_ROOT)
    if build_tool is None:
        raise RuntimeError("❌ Could not detect build tool (Maven or Gradle)")

    print(f"🔧 Detected build tool: {build_tool}")

    # ------------------------------------------------------
    # 2. Detect current Java version
    # ------------------------------------------------------
    if build_tool == "maven":
        pom_path = os.path.join(JAVA_PROJECT_ROOT, "pom.xml")
        java_from = detect_java_version_from_pom(pom_path)
        maven_deps = parse_pom(pom_path)

    elif build_tool == "gradle":
        java_from = detect_java_version_from_gradle(JAVA_PROJECT_ROOT)
        maven_deps = parse_all_gradle_dependencies(JAVA_PROJECT_ROOT)

    if java_from is None:
        raise RuntimeError("❌ Could not detect Java version from build files")

    print(f"☕ Detected Java version: {java_from}")
    print(f"⬆️  Target Java version: {JAVA_TO}")

    if java_from >= JAVA_TO:
        raise RuntimeError("❌ Target Java version must be higher than current")

    # ------------------------------------------------------
    # 3. Scan Java source files
    # ------------------------------------------------------
    print("\n🔍 Scanning Java source files...")
    scanned_files = scan_directory(JAVA_PROJECT_ROOT)

    print(f"📄 Found {len(scanned_files)} Java files")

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
    print("\n🔐 Hashing source files...")
    file_hashes = hash_files(scanned_files)

    # ------------------------------------------------------
    # 6. Build dependency matrix
    # ------------------------------------------------------
    print("\n🧠 Building dependency matrix...")
    matrix = build_dependency_matrix(
        scanned_files=scanned_files,
        java_imports=java_imports,
        maven_deps=maven_deps,
        base_package=BASE_PACKAGE
    )

    save_dependency_matrix(
        matrix=matrix,
        output_path="dependency_matrix.json",
        java_version=str(java_from)
    )

    # ------------------------------------------------------
    # 7. Load dynamic Java upgrade rules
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

    save_impact_report(
        impacted_files=impacted_files,
        java_version_from=str(java_from),
        java_version_to=str(JAVA_TO),
        reason="Dynamic Java version upgrade analysis",
        output_path="impact_report.json",
    )

    # ------------------------------------------------------
    # 9. Dry run report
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
    print(f"📊 Impacted files: {len(impacted_files)}")
    print("🧠 Ready for Ollama-driven upgrades")


if __name__ == "__main__":
    main()
