"""
Command catalog loader and filter utilities.
"""

import json
import platform
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class CommandDefinition:
    """Command definition with metadata and OS-specific steps."""

    command_id: str
    title: str
    description: str
    category: str
    severity: str
    roles: List[str]
    requires_approval: bool
    requires_elevation: bool
    parameters: Dict[str, Any]
    os_map: Dict[str, Any]

    def supports_os(self, os_key: str) -> bool:
        return os_key in self.os_map

    def to_summary(self) -> Dict[str, Any]:
        return {
            "id": self.command_id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "severity": self.severity,
            "roles": self.roles,
            "requires_approval": self.requires_approval,
            "requires_elevation": self.requires_elevation,
            "parameters": self.parameters,
            "supported_os": list(self.os_map.keys())
        }


class CommandCatalog:
    """Loads and filters command definitions."""

    def __init__(self, catalog_path: Optional[Path] = None):
        if catalog_path is None:
            catalog_path = Path(__file__).parent / "command_catalog.json"
        self.catalog_path = catalog_path
        self._commands = self._load_catalog()

    @property
    def command_ids(self) -> List[str]:
        return [cmd.command_id for cmd in self._commands]

    def _load_catalog(self) -> List[CommandDefinition]:
        if not self.catalog_path.exists():
            return []
        data = json.loads(self.catalog_path.read_text(encoding="utf-8"))
        commands = []
        for item in data.get("commands", []):
            commands.append(
                CommandDefinition(
                    command_id=item.get("id", ""),
                    title=item.get("title", ""),
                    description=item.get("description", ""),
                    category=item.get("category", ""),
                    severity=item.get("severity", ""),
                    roles=item.get("roles", []),
                    requires_approval=bool(item.get("requires_approval", False)),
                    requires_elevation=bool(item.get("requires_elevation", False)),
                    parameters=item.get("parameters", {}),
                    os_map=item.get("os", {})
                )
            )
        return commands

    def list_commands(
        self,
        os_key: Optional[str] = None,
        role: Optional[str] = None,
        severity: Optional[str] = None,
        os_version: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        results = []
        for cmd in self._commands:
            if os_key and not cmd.supports_os(os_key):
                continue
            if role and role not in cmd.roles:
                continue
            if severity and cmd.severity != severity:
                continue
            if os_key and os_version:
                os_config = cmd.os_map.get(os_key, {})
                min_version = os_config.get("min_version")
                max_version = os_config.get("max_version")
                if not self._version_in_range(os_version, min_version, max_version):
                    continue
            results.append(cmd.to_summary())
        return results

    def get_command(self, command_id: str) -> Optional[CommandDefinition]:
        for cmd in self._commands:
            if cmd.command_id == command_id:
                return cmd
        return None

    @staticmethod
    def _parse_version(value: Optional[str]) -> Tuple[int, ...]:
        if not value:
            return tuple()
        parts = [p for p in re.split(r"[^0-9]", value) if p.isdigit()]
        return tuple(int(p) for p in parts)

    def _version_in_range(
        self,
        version: str,
        min_version: Optional[str],
        max_version: Optional[str]
    ) -> bool:
        if not min_version and not max_version:
            return True
        version_tuple = self._parse_version(version)
        if min_version:
            if version_tuple < self._parse_version(min_version):
                return False
        if max_version:
            if version_tuple > self._parse_version(max_version):
                return False
        return True

    @staticmethod
    def get_platform_key() -> str:
        system = platform.system().lower()
        if system == "windows":
            return "windows"
        if system == "darwin":
            return "macos"
        if system == "linux":
            return "linux"
        return "unknown"
