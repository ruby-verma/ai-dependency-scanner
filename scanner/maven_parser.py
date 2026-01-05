import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import Dict, List
import os
import xml.etree.ElementTree as ET
from typing import Optional



# ==============================
# Data Model
# ==============================

@dataclass(frozen=True)
class MavenDependency:
    group_id: str
    artifact_id: str
    version: str


# ==============================
# Core Logic
# ==============================

def parse_pom(pom_path: str) -> List[MavenDependency]:
    """
    Parses pom.xml and extracts declared dependencies.
    """
    if not os.path.exists(pom_path):
        raise FileNotFoundError("pom.xml not found")

    tree = ET.parse(pom_path)
    root = tree.getroot()

    # Handle XML namespace
    ns = {"m": root.tag.split("}")[0].strip("{")}

    properties = _extract_properties(root, ns)
    dependencies: List[MavenDependency] = []

    for dep in root.findall(".//m:dependency", ns):
        group_id = _get_text(dep, "groupId", ns)
        artifact_id = _get_text(dep, "artifactId", ns)
        version = _get_text(dep, "version", ns)

        if version and version.startswith("${"):
            key = version[2:-1]
            version = properties.get(key, "UNKNOWN")

        if group_id and artifact_id:
            dependencies.append(
                MavenDependency(
                    group_id=group_id,
                    artifact_id=artifact_id,
                    version=version or "UNKNOWN"
                )
            )

    return dependencies


# ==============================
# Helpers
# ==============================

def _extract_properties(root, ns) -> Dict[str, str]:
    props = {}
    for prop in root.findall(".//m:properties/*", ns):
        props[prop.tag.split("}")[1]] = prop.text
    return props


def _get_text(parent, tag, ns):
    el = parent.find(f"m:{tag}", ns)
    return el.text.strip() if el is not None and el.text else None

def detect_java_version_from_pom(pom_path: str) -> Optional[int]:
    """
    Detects Java version from Maven pom.xml.
    Returns major Java version (e.g. 8, 11, 17) or None if not found.
    """
    try:
        tree = ET.parse(pom_path)
        root = tree.getroot()
        ns = {"m": root.tag.split("}")[0].strip("{")}

        def find_text(xpath: str) -> Optional[str]:
            elem = root.find(xpath, ns)
            return elem.text.strip() if elem is not None and elem.text else None

        # 1. maven.compiler.release
        release = find_text(".//m:properties/m:maven.compiler.release")
        if release:
            return int(release)

        # 2. source / target
        source = find_text(".//m:properties/m:maven.compiler.source")
        target = find_text(".//m:properties/m:maven.compiler.target")
        version = source or target
        if version:
            return _normalize_java_version(version)

        # 3. java.version
        java_version = find_text(".//m:properties/m:maven.java.version") or \
                       find_text(".//m:properties/m:java.version")
        if java_version:
            return _normalize_java_version(java_version)

    except Exception:
        pass

    return None


def _normalize_java_version(version: str) -> int:
    """
    Converts '1.8' → 8, '11' → 11
    """
    version = version.strip()
    if version.startswith("1."):
        return int(version.split(".")[1])
    return int(version)
