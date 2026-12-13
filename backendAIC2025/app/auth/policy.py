"""Roles, permissions, and the department-scope decision."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

SEARCH = "search"
MEDIA_VIEW = "media.view"
COLLECTION_MANAGE = "collection.manage"
USER_MANAGE = "user.manage"
DEPARTMENT_MANAGE = "department.manage"

ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    "department_user": frozenset({SEARCH, MEDIA_VIEW}),
    "archive_manager": frozenset({SEARCH, MEDIA_VIEW, COLLECTION_MANAGE}),
    # Administrators manage accounts; like everyone else they only see the footage of
    # departments they have been granted.
    "administrator": frozenset({SEARCH, MEDIA_VIEW, USER_MANAGE, DEPARTMENT_MANAGE}),
}

ROLE_LABELS = {
    "department_user": "Department user",
    "archive_manager": "Archive manager",
    "administrator": "Administrator",
}

_VIDEO_ID = re.compile(r"^([A-Za-z]+\d+)[_-]([A-Za-z]*\d+)$")


def collection_of(video_id: object) -> str | None:
    """Collection identifier of a video: the prefix of ``L21_V001`` or ``S01-V001``."""
    if not isinstance(video_id, str):
        return None
    match = _VIDEO_ID.match(video_id.strip())
    return match.group(1).upper() if match else None


def video_id_from_lv(l_value: object, v_value: object) -> str | None:
    """Rebuild ``L21_V001`` from the ``L``/``V`` fields used by some endpoints."""
    if l_value in (None, "") or v_value in (None, ""):
        return None
    l_text, v_text = str(l_value).strip(), str(v_value).strip()
    l_text = l_text if l_text[:1].isalpha() else f"L{l_text}"
    v_text = v_text if v_text[:1].isalpha() else f"V{v_text}"
    return f"{l_text}_{v_text}"


@dataclass(frozen=True)
class Principal:
    username: str
    role: str
    display_name: str = ""
    departments: frozenset[str] = field(default_factory=frozenset)
    collections: frozenset[str] = field(default_factory=frozenset)
    video_ids: frozenset[str] = field(default_factory=frozenset)

    @property
    def permissions(self) -> frozenset[str]:
        return ROLE_PERMISSIONS.get(self.role, frozenset())

    def can(self, permission: str) -> bool:
        return permission in self.permissions

    def may_access_video(self, video_id: object) -> bool:
        collection = collection_of(video_id)
        return collection is not None and collection in self.collections

    def to_public(self) -> dict:
        return {
            "username": self.username,
            "display_name": self.display_name or self.username,
            "role": self.role,
            "role_label": ROLE_LABELS.get(self.role, self.role),
            "permissions": sorted(self.permissions),
            "departments": sorted(self.departments),
            "collections": sorted(self.collections),
        }
