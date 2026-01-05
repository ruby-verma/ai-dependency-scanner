from typing import Set


def generate_dry_run_report(
    impacted_files: Set[str],
    java_from: str,
    java_to: str
) -> str:
    lines = []
    lines.append("=== JAVA UPGRADE DRY RUN REPORT ===")
    lines.append(f"Upgrade: Java {java_from} → Java {java_to}")
    lines.append("")
    lines.append("Impacted files:")
    
    if not impacted_files:
        lines.append("  (none)")
    else:
        for f in sorted(impacted_files):
            lines.append(f"  - {f}")

    lines.append("")
    lines.append("No files were modified.")
    return "\n".join(lines)
