import os
import re
import tomllib
from typing import Dict

# Output: {'group:artifact': 'version'}
def parse_gradle_version_catalog(project_root: str) -> Dict[str, str]:
    catalog_path = os.path.join(project_root, "gradle", "libs.versions.toml")
    if not os.path.exists(catalog_path):
        return {}

    with open(catalog_path, "rb") as f:
        catalog = tomllib.load(f)

    # Build version mapping
    versions = catalog.get("versions", {})
    libraries = catalog.get("libraries", {})

    alias_to_dependency: Dict[str, str] = {}

    for alias, lib_info in libraries.items():
        group = lib_info.get("group")
        name = lib_info.get("name")
        version_ref = lib_info.get("version.ref")
        version = lib_info.get("version") or versions.get(version_ref)

        if group and name and version:
            ga = f"{group}:{name}"
            alias_to_dependency[alias] = {"ga": ga, "version": version}

    # Now parse build.gradle / build.gradle.kts to find usages of libs.<alias>
    deps: Dict[str, str] = {}
    candidates = [
        os.path.join(project_root, "build.gradle"),
        os.path.join(project_root, "build.gradle.kts"),
    ]

    pattern = re.compile(r"libs\.([a-zA-Z0-9_.]+)")

    for path in candidates:
        if not os.path.exists(path):
            continue

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        for match in pattern.findall(content):
            alias = match.replace(".", "_")  # Gradle converts '.' → '_' in TOML
            lib = alias_to_dependency.get(alias)
            if lib:
                deps[lib["ga"]] = lib["version"]

    return deps
