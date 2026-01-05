import json
import os
from typing import Set, Dict


class JavaUpgradeRulesEngine:
    def __init__(self, rules_dir: str):
        self.rules_dir = rules_dir

    def load_rules(
        self,
        from_version: int,
        to_version: int
    ) -> Dict[str, Set[str]]:
        removed_packages: Set[str] = set()
        removed_classes: Set[str] = set()

        if from_version >= to_version:
            return {
                "removed_packages": removed_packages,
                "removed_classes": removed_classes
            }

        for version in range(from_version + 1, to_version + 1):
            rule_file = f"java-{version}.json"
            rule_path = os.path.join(self.rules_dir, rule_file)

            if not os.path.exists(rule_path):
                continue

            with open(rule_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            removed_packages.update(data.get("removed_packages", []))
            removed_classes.update(data.get("removed_classes", []))

        return {
            "removed_packages": removed_packages,
            "removed_classes": removed_classes
        }
