#!/usr/bin/env python3
"""
setup-prompts.py — Registers ThunderTools PluginQualityAdvisor prompts with VS Code.

Adds the absolute path to the Prompts folder to chat.promptFilesLocations
in VS Code settings.json. Works on Windows, macOS, and Linux.

No external dependencies — stdlib only.
Safe to run multiple times (idempotent). Creates a timestamped backup.
"""

import json
import os
import platform
import shutil
import sys
from datetime import datetime
from pathlib import Path

# Compute absolute path to the Prompts folder relative to this script's location
_SCRIPT_DIR = Path(__file__).resolve().parent
_PROMPTS_DIR = _SCRIPT_DIR / "Prompts"
# Use forward slashes for VS Code compatibility on all platforms
PROMPTS_KEY = str(_PROMPTS_DIR).replace("\\", "/")

SLASH_COMMANDS = [
    "/thunder-plugin-review <PluginName> [FileName]",
    "/thunder-interface-review <InterfaceFile>",
    "/thunder-generate-plugin",
    "/thunder-plugin-rule-manager",
    "/thunder-interface-rule-manager",
    "/thunder-plugin-rule-catalog [--catalog | --exempted-catalog]",
    "/thunder-interface-rule-catalog [--catalog | --exempted-catalog]",
]


class SettingsParseError(Exception):
    """settings.json exists but is not plain JSON (e.g. it has comments or trailing commas)."""


def print_slash_commands(heading):
    print(heading)
    for command in SLASH_COMMANDS:
        print(f"  {command}")


def find_settings_path():
    """Detect VS Code settings.json path for the current platform."""
    system = platform.system()

    if system == "Windows":
        appdata = os.environ.get("APPDATA", "")
        candidates = [
            os.path.join(appdata, "Code", "User", "settings.json"),
            os.path.join(appdata, "Code - Insiders", "User", "settings.json"),
        ]
    elif system == "Darwin":
        home = os.path.expanduser("~")
        candidates = [
            os.path.join(home, "Library", "Application Support", "Code", "User", "settings.json"),
            os.path.join(home, "Library", "Application Support", "Code - Insiders", "User", "settings.json"),
        ]
    else:
        # Linux
        home = os.path.expanduser("~")
        candidates = [
            os.path.join(home, ".config", "Code", "User", "settings.json"),
            os.path.join(home, ".config", "Code - Insiders", "User", "settings.json"),
        ]

    # Return the first candidate whose parent directory exists
    for path in candidates:
        parent = os.path.dirname(path)
        if os.path.isdir(parent):
            return path

    # Fall back to first candidate even if parent doesn't exist
    return candidates[0]


def read_settings(settings_path):
    """Read and parse settings.json, returning {} if missing or empty.

    Raises SettingsParseError if the file has content that is not plain JSON.
    VS Code allows comments and trailing commas in settings.json; rewriting such a
    file with json.dump would drop every existing setting (or the comments), so the
    caller must stop rather than overwrite it.
    """
    if not os.path.isfile(settings_path):
        return {}
    with open(settings_path, "r", encoding="utf-8-sig") as f:
        content = f.read().strip()
    if not content:
        return {}
    try:
        settings = json.loads(content)
    except (json.JSONDecodeError, ValueError) as e:
        raise SettingsParseError(str(e)) from e
    if not isinstance(settings, dict):
        raise SettingsParseError("top-level value is not a JSON object")
    return settings


def print_manual_instructions(settings_path, reason):
    print()
    print(f"ERROR: {settings_path} could not be read as plain JSON ({reason}).")
    print("VS Code allows comments and trailing commas in settings.json, but rewriting such a")
    print("file automatically would lose them, so NO changes were made.")
    print()
    print("Add this entry by hand instead (Ctrl+Shift+P -> 'Preferences: Open User Settings (JSON)'):")
    print()
    print('    "chat.promptFilesLocations": {')
    print(f'        "{PROMPTS_KEY}": true')
    print("    }")
    print()
    print("If another PluginQualityAdvisor/Prompts path is already set to true, set it to false")
    print("to avoid slash command collisions. Then reload VS Code (Developer: Reload Window).")


def create_backup(settings_path):
    """Create a timestamped backup of settings.json. Returns backup path."""
    if not os.path.isfile(settings_path):
        return None
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{settings_path}.backup.{timestamp}"
    if not os.path.exists(backup_path):
        shutil.copy2(settings_path, backup_path)
        return backup_path
    return backup_path


def main():
    # Allow override via environment variable
    settings_path = os.environ.get("VSCODE_SETTINGS_PATH") or find_settings_path()
    print(f"VS Code settings.json: {settings_path}")

    # Ensure parent directory exists
    settings_dir = os.path.dirname(settings_path)
    os.makedirs(settings_dir, exist_ok=True)

    # Read existing settings; never overwrite a file we could not parse
    try:
        settings = read_settings(settings_path)
    except SettingsParseError as e:
        print_manual_instructions(settings_path, e)
        sys.exit(1)

    # Check if already configured (idempotent)
    prompt_locations = settings.get("chat.promptFilesLocations", {})
    if not isinstance(prompt_locations, dict):
        prompt_locations = {}

    # Disable any other PluginQualityAdvisor/Prompts paths to avoid slash command collisions
    conflicts_disabled = []
    for existing_key in list(prompt_locations.keys()):
        if existing_key != PROMPTS_KEY and "PluginQualityAdvisor/Prompts" in existing_key and prompt_locations[existing_key] is True:
            prompt_locations[existing_key] = False
            conflicts_disabled.append(existing_key)

    already_set = prompt_locations.get(PROMPTS_KEY) is True

    if already_set and not conflicts_disabled:
        print()
        print(f"Already configured — '{PROMPTS_KEY}' is already in chat.promptFilesLocations.")
        print("No changes needed.")
        print()
        print_slash_commands("Available slash commands:")
        sys.exit(0)

    # Create backup before modifying
    backup_path = create_backup(settings_path)
    if backup_path:
        print(f"Backup created: {backup_path}")

    # Merge the new entry
    prompt_locations[PROMPTS_KEY] = True
    settings["chat.promptFilesLocations"] = prompt_locations

    # Write back with indent=4
    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)
        f.write("\n")

    # Success output
    print()
    print("SUCCESS: settings.json updated.")
    print()
    if conflicts_disabled:
        print("Disabled conflicting prompt paths (to avoid slash command collisions):")
        for path in conflicts_disabled:
            print(f"  - {path}")
        print()
    if backup_path:
        print(f"Backup location: {backup_path}")
        print()
    print("Next steps:")
    print("  1. In VS Code, press Ctrl+Shift+P (or Cmd+Shift+P on Mac)")
    print("  2. Type 'Developer: Reload Window' and press Enter")
    print()
    print_slash_commands("Available slash commands after reload:")
    print()


if __name__ == "__main__":
    main()
