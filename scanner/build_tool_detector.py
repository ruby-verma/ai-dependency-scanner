import os
from typing import Literal, Optional


BuildTool = Literal["maven", "gradle"]


def detect_build_tool(project_root: str) -> Optional[BuildTool]:
    if os.path.exists(os.path.join(project_root, "pom.xml")):
        return "maven"

    if os.path.exists(os.path.join(project_root, "build.gradle")) or \
       os.path.exists(os.path.join(project_root, "build.gradle.kts")):
        return "gradle"

    return None
