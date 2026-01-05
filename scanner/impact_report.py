import json
from datetime import datetime
from typing import Set, Dict


def save_impact_report(
    impacted_files: Set[str],
    java_version_from: str,
    java_version_to: str,
    reason: str,
    output_path: str
) -> None:
    report: Dict = {
        "metadata": {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "java_upgrade": {
                "from": java_version_from,
                "to": java_version_to
            },
            "reason": reason
        },
        "impacted_files": sorted(impacted_files)
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"📄 Impact report saved to: {output_path}")
