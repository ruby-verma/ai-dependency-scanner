import os
import re
from typing import Dict, List

from scanner.gradle_version_catalog_parser import parse_gradle_version_catalog

# Example output: {'org.springframework.boot:spring-boot-starter-web': '2.7.5'}
def parse_gradle_dependencies(project_root: str) -> Dict[str, str]:
    deps: Dict[str, str] = {}
    candidates = [
        os.path.join(project_root, "build.gradle"),
        os.path.join(project_root, "build.gradle.kts"),
    ]

    for path in candidates:
        if not os.path.exists(path):
            continue

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        # Match 'group:artifact:version'
        pattern = re.compile(
            r"""['"]           # opening quote
            ([\w\.-]+:[\w\.-]+:[\w\.-]+)   # group:artifact:version
            ['"]             # closing quote
            """, re.VERBOSE
        )

        for match in pattern.findall(content):
            parts = match.strip().split(":")
            if len(parts) == 3:
                ga = f"{parts[0]}:{parts[1]}"
                version = parts[2]
                deps[ga] = version

    return deps

def parse_all_gradle_dependencies(project_root: str) -> Dict[str, str]:
    deps = parse_gradle_dependencies(project_root)
    catalog_deps = parse_gradle_version_catalog(project_root)

    # Merge, catalog takes precedence if same group:artifact
    deps.update(catalog_deps)
    return deps