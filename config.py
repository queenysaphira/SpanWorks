"""
Central configuration for SpanWorks (Linear Algebra Final Project).
Edit this file to update group number, class, links, or member photos.
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class TeamMember:
    name: str
    student_id: str
    role: str
    major: str
    batch: str
    class_name: str
    photo_path: Optional[str] = None  # e.g. "assets/queeny.jpg"


APP_INFO = {
    "name": "SpanWorks",
    "tagline": "Linear Algebra Computation & Transformation Tool",
    "short_description": (
        "An interactive web application for computing and plotting vector operations in R2 and R3, "
        "and applying matrix-based geometric transformations to images."
    ),
    "course": "Linear Algebra",
    "institution": "President University",
    "major": "Industrial Engineering",
    "batch": "2025",
    "class_name": "Class 3",
    "group_number": "Group 3",
    "academic_term": "2026/2027",
    "github_url": "",
    "streamlit_url": "",
}


TEAM_MEMBERS: List[TeamMember] = [
    TeamMember(
        name="Queeny Saphira",
        student_id="004202500085",
        role="",
        major=APP_INFO["major"],
        batch=APP_INFO["batch"],
        class_name=APP_INFO["class_name"],
        photo_path="assets/queeny.jpeg",
    ),
    TeamMember(
        name="Ailsa Chiara Damayanti",
        student_id="004202500070",
        role="",
        major=APP_INFO["major"],
        batch=APP_INFO["batch"],
        class_name=APP_INFO["class_name"],
        photo_path="assets/ailsa.jpeg",
    ),
    TeamMember(
        name="Faith Kenneth Kabes",
        student_id="004202500041",
        role="",
        major=APP_INFO["major"],
        batch=APP_INFO["batch"],
        class_name=APP_INFO["class_name"],
        photo_path="assets/faith.jpeg",
    ),
]


def format_group_meta() -> str:
    """Return clean header/team metadata without placeholder brackets."""
    parts = [APP_INFO["major"], f"Batch {APP_INFO['batch']}"]
    if APP_INFO.get("class_name"):
        parts.append(APP_INFO["class_name"])
    if APP_INFO.get("group_number"):
        parts.insert(0, APP_INFO["group_number"])
    return " · ".join(parts)
