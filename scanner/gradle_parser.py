import os
import re
from typing import Optional


JAVA_VERSION_REGEXES = [
    # JavaLanguageVersion.of(17)
    r"JavaLanguageVersion\.of\((\d+)\)",

    # VERSION_11
    r"JavaVersion\.VERSION_(\d+)",

    # sourceCompatibility = '1.8' or "11"
    r"sourceCompatibility\s*=\s*['\"]?([\d.]+)['\"]?",

    # targetCompatibility = '11'
    r"targetCompatibility\s*=\s*['\"]?([\d.]+)['\"]?",
]


def detect_java_version_from_gradle(project_root: str) -> Optional[int]:
    """
    Detect Java version from Gradle build files.
    Supports build.gradle and build.gradle.kts
    """
    candidates = [
        os.path.join(project_root, "build.gradle"),
        os.path.join(project_root, "build.gradle.kts"),
        os.path.join(project_root, "gradle.properties"),
    ]

    for path in candidates:
        if not os.path.exists(path):
            continue

        version = _extract_java_version_from_file(path)
        if version:
            return version

    return None


def _extract_java_version_from_file(path: str) -> Optional[int]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        for regex in JAVA_VERSION_REGEXES:
            match = re.search(regex, content)
            if match:
                return _normalize_java_version(match.group(1))

        # gradle.properties: javaVersion=17
        prop_match = re.search(r"javaVersion\s*=\s*(\d+)", content)
        if prop_match:
            return int(prop_match.group(1))

    except Exception:
        pass

    return None


def _normalize_java_version(value: str) -> int:
    """
    Converts '1.8' → 8, '11' → 11
    """
    if value.startswith("1."):
        return int(value.split(".")[1])
    return int(value)
