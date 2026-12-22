#!/usr/bin/env python3
"""
exempt_manager.py - Standalone CLI for managing Thunder plugin/interface rule exemptions.

No AI or VS Code required.

Plugin exemptions are stored in ONE Exemptions folder per repository, created under an absolute path you
choose (anywhere in the plugin repository), so they are committed and reviewed with the plugin. Give that path with --path, or type
it when the script asks. The script creates <path>/Exemptions/thunder-plugin-exemptions.yaml if it is not
there yet (the path itself must already exist). If the path already ends in an Exemptions folder, that
folder is used as it is. If the repository already has an exemptions file elsewhere, that file is used
instead, so a repository never gets a second one. Each entry has a scope - "global" for every plugin in the repository (use this for a
single-plugin repository), or, in a repository with several plugins, the plugin names (e.g. DeviceInfo) or
folder names (e.g. AppGateway) it applies to - and may carry a reason. The pull request review finds this file by
searching the repository, so one file can cover all the plugins in a repository.

Interface exemptions stay in the local PluginQualityAdvisor/Exemptions/thunder-interface-exemptions.local.yaml
file, with a scope, as before.

No external dependencies - stdlib only (re, argparse, pathlib).

One-shot usage (plugin; without --path the script asks for the absolute path):
    python exempt_manager.py --path /abs/path/Dictionary list
    python exempt_manager.py --path /abs/path/Dictionary add rule_14 --scope Dictionary --reason "Legacy API"
    python exempt_manager.py --path /abs/path/Dictionary add --phase phase_6 --scope global
    python exempt_manager.py --path /abs/path/Dictionary add --category concurrency --scope Dictionary
    python exempt_manager.py --path /abs/path/Dictionary update 2 --scope Legacy,Dictionary
    python exempt_manager.py --path /abs/path/Dictionary update 2 --reason "New reason"
    python exempt_manager.py --path /abs/path/Dictionary remove 1 3
    python exempt_manager.py --path /abs/path/Dictionary clear --all
    python exempt_manager.py --path /abs/path/Dictionary clear --scope Dictionary
    python exempt_manager.py --path /abs/path/Dictionary clear rule_14

One-shot usage (interface, local file):
    python exempt_manager.py --rule-set interface add core_13_1 --scope IDictionary
    python exempt_manager.py --rule-set interface update 1 --scope global
    python exempt_manager.py --rule-set interface clear --scope IDictionary

Interactive usage (no arguments at all):
    python exempt_manager.py
"""

import argparse
import os
import re
import sys
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_EXEMPTIONS_DIR = _SCRIPT_DIR / "Exemptions"
_RULES_DIR = _SCRIPT_DIR / "rules"

# Folder and file created under the absolute path the user chooses for plugin exemptions.
PLUGIN_EXEMPTIONS_DIRNAME = "Exemptions"
PLUGIN_EXEMPTIONS_FILENAME = "thunder-plugin-exemptions.yaml"

RULE_SETS = {
    "plugin": {
        # Plugin exemptions live in the plugin folder (see resolve_exemptions_file); no local file.
        "exemptions_file": None,
        "rules_file": _RULES_DIR / "thunder-plugin-rules.yaml",
        "entry_re": re.compile(r'^\s*-\s*rule_id:\s*"(rule_\d+)"\s*$'),
    },
    "interface": {
        "exemptions_file": _EXEMPTIONS_DIR / "thunder-interface-exemptions.local.yaml",
        "rules_file": _RULES_DIR / "thunder-interface-rules.yaml",
        "entry_re": re.compile(r'^\s*-\s*id:\s*"([A-Za-z0-9_]+)"\s*$'),
    },
}

# Small, near-permanent lookup for human-readable group headings only.
# Rule -> group MEMBERSHIP is never hardcoded here; it's read live from the
# rules YAML every run (see load_rule_index below), so adding rule_86 tomorrow
# needs zero changes to this script.
GROUP_LABELS = {
    "phase_1_checkpoints": "Phase 1 - Module Structure",
    "phase_2_checkpoints": "Phase 2 - Code Style",
    "phase_3_checkpoints": "Phase 3 - Class Registration",
    "phase_4_checkpoints": "Phase 4 - Lifecycle",
    "phase_5_checkpoints": "Phase 5 - Implementation",
    "phase_5C_checkpoints": "Phase 5C - Out-of-Process",
    "phase_6_checkpoints": "Phase 6 - Configuration",
    "phase_7_checkpoints": "Phase 7 - CMake",
    "phase_8_checkpoints": "Phase 8 - COM Interface",
    "conventions": "Conventions & Encapsulation",
    "lifecycle_integrity": "Lifecycle & State Integrity",
    "concurrency": "Concurrency & Threading",
    "com_safety": "COM Reference & Memory Safety",
    "resource_management": "Resource Management",
    "jsonrpc_compliance": "JSON-RPC Compliance",
    "inter_plugin_design": "Inter-Plugin & OOP Design",
    "code_quality_security": "Code Quality & Security",
    "core_rules": "Core Rules",
    "advisory_rules": "Advisory Rules",
}


# ===========================================================================
# Rule index - a targeted regex line-scanner, NOT a general YAML parser.
# Only ever reads the handful of simple "key: value" fields it needs
# (rule_id/id, name, severity, category) and ignores everything else in the
# file, including multi-line fix_template/verification_logic blocks.
# ===========================================================================

_SECTION_RE = re.compile(r'^([A-Za-z0-9_]+):\s*$')
_NAME_RE = re.compile(r'^\s*name:\s*"(.*)"\s*$')
_SEVERITY_RE = re.compile(r'^\s*severity:\s*"(.*)"\s*$')
_CATEGORY_RE = re.compile(r'^\s*category:\s*"(.*)"\s*$')


def load_rule_index(rule_set):
    """Return {id: {"group": ..., "name": ..., "severity": ...}} read live from the rules YAML."""
    cfg = RULE_SETS[rule_set]
    path = cfg["rules_file"]
    if not path.exists():
        return {}

    index = {}
    section = None
    current_id = None
    entry_re = cfg["entry_re"]

    with path.open("r", encoding="utf-8") as f:
        for raw in f:
            line = raw.rstrip("\n")

            if line and not line[0].isspace():
                m = _SECTION_RE.match(line)
                if m:
                    section = m.group(1)
                    current_id = None
                    continue

            m = entry_re.match(line)
            if m:
                current_id = m.group(1)
                index[current_id] = {"group": section}
                continue

            if current_id is None:
                continue

            m = _NAME_RE.match(line)
            if m:
                index[current_id]["name"] = m.group(1)
                continue
            m = _SEVERITY_RE.match(line)
            if m:
                index[current_id]["severity"] = m.group(1)
                continue
            m = _CATEGORY_RE.match(line)
            if m:
                # Only general_rules entries have a category field; this
                # refines their group beyond the flat "general_rules" section.
                index[current_id]["group"] = m.group(1)
                continue

    return index


# ===========================================================================
# Exemptions file I/O - hand-rolled reader/writer for the simple, flat
# exemptions schema. No PyYAML needed.
# ===========================================================================

_ENTRY_ID_RE = re.compile(r'^\s*-\s*(rule_id|id|phase|category):\s*"([^"]*)"\s*$')
_SCOPE_LIST_RE = re.compile(r'^\s*scope:\s*\[(.*)\]\s*$')
_SCOPE_STR_RE = re.compile(r'^\s*scope:\s*"([^"]*)"\s*$')
_REASON_RE = re.compile(r'^\s*reason:\s*"((?:[^"\\]|\\.)*)"\s*$')
_DESCRIPTION_RE = re.compile(r'^\s*description:\s*"((?:[^"\\]|\\.)*)"\s*$')

_RULE_INDEX_CACHE = {}


def rule_set_of(path):
    return "plugin" if is_plugin_file(path) else "interface"


def describe(key, value, rule_set):
    """Human-readable description of an exemption selector, read live from the rules YAML, e.g.
    'No sleep() in Plugin Code (warning)' for rule_82, or None if the rules file does not know it."""
    if rule_set not in _RULE_INDEX_CACHE:
        _RULE_INDEX_CACHE[rule_set] = load_rule_index(rule_set)
    index = _RULE_INDEX_CACHE[rule_set]
    if key in ("rule_id", "id"):
        info = index.get(value)
        if not info:
            return None
        name, severity = info.get("name"), info.get("severity")
        if not name:
            return None
        return f"{name} ({severity})" if severity else name
    group = value if key == "category" else (value if value.endswith("_checkpoints") else value + "_checkpoints")
    count = sum(1 for info in index.values() if info.get("group") == group)
    if not count:
        return None
    return f"{GROUP_LABELS.get(group, group)} ({count} rule{'s' if count != 1 else ''})"


def is_plugin_file(path):
    """True for a plugin exemptions file kept in a repository (not the local interface file)."""
    return path != RULE_SETS["interface"]["exemptions_file"]


def load_exemptions(path):
    """Return a list of {"key": ..., "value": ..., "scope": ..., "reason": ...} dicts."""
    if not path.exists():
        return []

    entries = []
    current = None

    with path.open("r", encoding="utf-8") as f:
        for raw in f:
            line = raw.rstrip("\n")
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            m = _ENTRY_ID_RE.match(line)
            if m:
                if current is not None:
                    entries.append(current)
                current = {"key": m.group(1), "value": m.group(2), "scope": "global", "reason": None,
                           "description": None}
                continue

            if current is None:
                continue

            m = _REASON_RE.match(line)
            if m:
                current["reason"] = re.sub(r'\\(.)', r'\1', m.group(1))
                continue
            m = _DESCRIPTION_RE.match(line)
            if m:
                current["description"] = re.sub(r'\\(.)', r'\1', m.group(1))
                continue

            m = _SCOPE_LIST_RE.match(line)
            if m:
                items = [item.strip().strip('"').strip("'") for item in m.group(1).split(",") if item.strip()]
                current["scope"] = items
                continue
            m = _SCOPE_STR_RE.match(line)
            if m:
                current["scope"] = m.group(1)
                continue

    if current is not None:
        entries.append(current)

    # The description is only informational: refresh it from the current rules, and keep the one in
    # the file only for a rule the rules file no longer knows.
    rule_set = rule_set_of(path)
    for e in entries:
        e["description"] = describe(e["key"], e["value"], rule_set) or e["description"]
    return entries


def format_scope(scope):
    if isinstance(scope, str):
        return f'"{scope}"'
    return "[" + ", ".join(f'"{s}"' for s in scope) + "]"


def scope_display(scope):
    return scope if isinstance(scope, str) else ", ".join(scope)


def quote_reason(reason):
    return '"' + reason.replace("\\", "\\\\").replace('"', '\\"') + '"'


def save_exemptions(path, entries):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    if is_plugin_file(path):
        lines.append("# Thunder PluginQualityAdvisor rule exemptions for the plugins in this repository.")
        lines.append("# description: filled in from the rules file, for reading only (not used to match rules).")
        lines.append('# scope: "global" (every plugin) or a list of plugin names or folder names. Exempted rules are still')
        lines.append("# checked and reported, but listed as exempted instead of failing the review.")
        lines.append("# Managed with ThunderTools/PluginQualityAdvisor/exempt_manager.py.")
    if not entries:
        lines.append("exemptions: []")
    else:
        lines.append("exemptions:")
        for e in entries:
            lines.append(f'  - {e["key"]}: "{e["value"]}"')
            description = describe(e["key"], e["value"], rule_set_of(path)) or e.get("description")
            if description:
                lines.append(f'    description: {quote_reason(description)}')
            lines.append(f'    scope: {format_scope(e["scope"] or "global")}')
            if e.get("reason"):
                lines.append(f'    reason: {quote_reason(e["reason"])}')
    content = "\n".join(lines) + "\n"
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def parse_scope(raw):
    raw = raw.strip()
    if not raw:
        raise ValueError("scope cannot be empty")
    if raw.lower() == "global":
        return "global"
    names = [n.strip() for n in raw.split(",") if n.strip()]
    if not names:
        raise ValueError("scope cannot be empty")
    return names


def print_current_state(entries):
    if not entries:
        print("No exemptions recorded yet.")
        return
    print(f"{'#':<4}{'Identifier':<16}{'Description':<42}{'Scope':<24}{'Reason'}")
    print("-" * 100)
    for i, e in enumerate(entries, start=1):
        desc = e.get("description") or "-"
        if len(desc) > 40:
            desc = desc[:39] + "…"
        print(f"{i:<4}{e['value']:<16}{desc:<42}{scope_display(e['scope']):<24}{e.get('reason') or '-'}")


# ===========================================================================
# Core operations - shared by both the one-shot subcommands and the
# interactive menu, so behavior can never drift between the two.
# ===========================================================================

def op_add(path, key, value, scope, reason=None):
    entries = load_exemptions(path)
    entries.append({"key": key, "value": value, "scope": scope, "reason": reason or None})
    save_exemptions(path, entries)
    return len(entries)


def op_update(path, index, scope=None, reason=None):
    entries = load_exemptions(path)
    if not (1 <= index <= len(entries)):
        raise IndexError(f"no exemption #{index} (there are {len(entries)})")
    if scope is not None:
        entries[index - 1]["scope"] = scope
    if reason is not None:
        entries[index - 1]["reason"] = reason or None
    save_exemptions(path, entries)
    return entries[index - 1]


def op_remove(path, indices):
    entries = load_exemptions(path)
    removed = []
    for i in sorted(set(indices), reverse=True):
        if 1 <= i <= len(entries):
            removed.append(entries.pop(i - 1))
    save_exemptions(path, entries)
    return list(reversed(removed)), len(entries)


def op_clear_all(path):
    entries = load_exemptions(path)
    save_exemptions(path, [])
    return len(entries)


def op_clear_by_scope(path, name):
    """Take name out of every entry's scope (names compared without regard to case). An entry is
    deleted only when no names are left in its scope, so the other plugins it names keep their exemption.
    "global" deletes the entries whose scope is "global".
    Returns (entries changed, entries deleted, entries remaining)."""
    entries = load_exemptions(path)
    wanted = name.strip().lower()
    kept, changed, deleted = [], 0, 0
    for e in entries:
        if isinstance(e["scope"], str):
            if e["scope"].lower() == wanted:
                changed += 1
                deleted += 1
            else:
                kept.append(e)
            continue
        left = [n for n in e["scope"] if n.lower() != wanted]
        if len(left) == len(e["scope"]):
            kept.append(e)
            continue
        changed += 1
        if left:
            e["scope"] = left
            kept.append(e)
        else:
            deleted += 1
    save_exemptions(path, kept)
    return changed, deleted, len(kept)


def clear_by_scope_message(name, changed, deleted, remaining):
    if changed == 0:
        return f'No exemption is scoped to "{name}". {remaining} remain.'
    narrowed = changed - deleted
    parts = []
    if narrowed:
        parts.append(f'removed "{name}" from the scope of {narrowed} exemption(s)')
    if deleted:
        parts.append(f"deleted {deleted} exemption(s) that had no other names left")
    text = "; ".join(parts)
    return f"{text[0].upper()}{text[1:]}. {remaining} remain."


def op_clear_by_rule(path, rule_id):
    entries = load_exemptions(path)
    kept = [e for e in entries if e["value"] != rule_id]
    removed = len(entries) - len(kept)
    save_exemptions(path, kept)
    return removed, len(kept)


# ===========================================================================
# One-shot subcommands
# ===========================================================================

def cmd_list(args, path):
    print_current_state(load_exemptions(path))


def cmd_add(args, path):
    provided = [x for x in [args.identifier, args.phase, args.category] if x]
    if len(provided) != 1:
        print("Error: provide exactly one of: rule_id (positional), --phase, or --category", file=sys.stderr)
        sys.exit(1)

    index = load_rule_index(args.rule_set)
    known_ids = set(index.keys())
    known_groups = set()
    for info in index.values():
        g = info.get("group")
        if not g:
            continue
        known_groups.add(g)
        # The exemptions schema uses the short form ("phase_6"), while the
        # rule index's group value for phase checkpoints is the raw YAML
        # section name ("phase_6_checkpoints") -- accept both.
        if g.endswith("_checkpoints"):
            known_groups.add(g[: -len("_checkpoints")])

    if args.identifier:
        if args.identifier not in known_ids:
            print(f"Warning: '{args.identifier}' was not found in the current rule definitions - adding anyway.", file=sys.stderr)
        key, value = "rule_id", args.identifier
    elif args.phase:
        if args.phase not in known_groups:
            print(f"Warning: phase '{args.phase}' was not found in the current rule definitions - adding anyway.", file=sys.stderr)
        key, value = "phase", args.phase
    else:
        if args.category not in known_groups:
            print(f"Warning: category '{args.category}' was not found in the current rule definitions - adding anyway.", file=sys.stderr)
        key, value = "category", args.category

    try:
        scope = parse_scope(args.scope)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    total = op_add(path, key, value, scope, args.reason)
    print(f"Added exemption: {value} (scope: {scope_display(scope)})")
    print(f"Total exemptions: {total}")


def cmd_update(args, path):
    scope = None
    if not args.scope and args.reason is None:
        print("Error: give --scope and/or --reason.", file=sys.stderr)
        sys.exit(1)
    if args.scope:
        try:
            scope = parse_scope(args.scope)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    try:
        entry = op_update(path, args.index, scope, args.reason)
    except IndexError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    changed = []
    if scope is not None:
        changed.append(f"scope: {scope_display(scope)}")
    if args.reason is not None:
        changed.append(f"reason: {args.reason or '(none)'}")
    print(f"Updated exemption #{args.index}: {entry['value']} ({'; '.join(changed)})")


def cmd_remove(args, path):
    removed, remaining = op_remove(path, args.indices)
    if not removed:
        print("Nothing removed - no matching exemption numbers.", file=sys.stderr)
        sys.exit(1)
    for e in removed:
        print(f"Removed: {e['value']} ({scope_display(e['scope'])})")
    print(f"Total exemptions: {remaining}")


def cmd_clear(args, path):
    if args.all:
        entries = load_exemptions(path)
        if not entries:
            print("No exemptions to clear.")
            return
        answer = input(f"This will remove all {len(entries)} exemptions. Continue? [y/N]: ").strip().lower()
        if answer != "y":
            print("Cancelled.")
            return
        count = op_clear_all(path)
        print(f"Cleared all {count} exemptions.")
    elif args.scope:
        print(clear_by_scope_message(args.scope, *op_clear_by_scope(path, args.scope)))
    elif args.rule_id:
        removed, remaining = op_clear_by_rule(path, args.rule_id)
        print(f"Removed {removed} exemption entry(ies) for {args.rule_id}. {remaining} remain.")
    else:
        print("Error: specify --all, --scope NAME, or a rule_id.", file=sys.stderr)
        sys.exit(1)


# ===========================================================================
# Interactive menu - no AI, no VS Code, plain terminal input().
# ===========================================================================

def ask_reason(current=None):
    hint = f" [{current}]" if current else ""
    answer = input(f"Reason (optional){hint}: ").strip()
    return answer if answer else current


def ask_scope(plugin=True):
    if not plugin:
        choice = input("Apply to: [1] Global  [2] Specific name(s)\n> ").strip()
        if choice == "1":
            return "global"
        names = input("Name(s), comma-separated: ").strip()
        return parse_scope(names)

    print("Which plugins should this exemption apply to?")
    print("  [1] All plugins in this repository (global)")
    print("      Use this when the repository has a single plugin, or to exempt every plugin in it.")
    print("  [2] Specific plugins")
    print("      Use this when the repository has several plugins and only some of them need the exemption.")
    while True:
        choice = input("> ").strip()
        if choice == "1":
            return "global"
        if choice == "2":
            break
        print("Please enter 1 or 2.")
    while True:
        names = input("Enter the plugin names, comma-separated (the plugin name such as DeviceInfo, "
                      "or its folder name such as AppGateway): ").strip()
        try:
            return parse_scope(names)
        except ValueError as e:
            print(f"Error: {e}. Try again.")


def interactive_add(rule_set, path):
    """Phase-cart flow: pick a group, select rules, land back on the group
    menu, repeat across as many groups as desired. Submitting the group menu
    with nothing typed (just pressing Enter) is the finish action -- there is
    no separate "Submit" list entry, matching the AI-prompt design this
    mirrors. Nothing is written until that single, consolidated finish."""
    index = load_rule_index(rule_set)
    groups = {}
    for rid, info in index.items():
        g = info.get("group") or "ungrouped"
        groups.setdefault(g, []).append(rid)
    group_keys = sorted(groups.keys())

    already = {e["value"] for e in load_exemptions(path) if e["key"] == "rule_id"}
    staged = []  # accumulates across groups; nothing written until finish

    while True:
        staged_set = set(staged)
        print()
        if staged:
            print(f"Staged so far: {len(staged)} rule(s) -> {', '.join(staged)}")
        print("Pick a group (or type a rule ID directly, e.g. rule_14).")
        print("Press Enter with nothing typed to finish and write what's staged:")
        for i, g in enumerate(group_keys, start=1):
            exempt_count = sum(1 for rid in groups[g] if rid in already or rid in staged_set)
            suffix = f", {exempt_count} exempted" if exempt_count else ""
            print(f"  [{i}] {GROUP_LABELS.get(g, g)} ({len(groups[g])} rules{suffix})")
        choice = input("> ").strip()

        if not choice:
            break  # empty input at the group menu IS the finish action

        if choice.isdigit() and 1 <= int(choice) <= len(group_keys):
            g = group_keys[int(choice) - 1]
            rule_ids = sorted(groups[g])
            print()
            print(f"{GROUP_LABELS.get(g, g)}:")
            for i, rid in enumerate(rule_ids, start=1):
                info = index[rid]
                mark = ""
                if rid in already:
                    mark = "  (already exempted)"
                elif rid in staged_set:
                    mark = "  (staged this session)"
                print(f"  [{i}] {rid} - {info.get('name', '(no name)')} ({info.get('severity', '?')}){mark}")
            picks = input("Pick one or more (comma-separated), or 'b' to go back without selecting: ").strip()
            if picks.lower() == "b" or not picks:
                continue  # back to the group menu, nothing staged from here
            for p in picks.split(","):
                p = p.strip()
                if p.isdigit() and 1 <= int(p) <= len(rule_ids):
                    rid = rule_ids[int(p) - 1]
                    if rid not in staged:
                        staged.append(rid)
            continue  # always return to the group menu, never write here

        # Anything else is treated as a direct rule ID typed by hand.
        if choice not in index:
            print(f"Warning: '{choice}' was not found in the current rule definitions - staging anyway.")
        if choice not in staged:
            staged.append(choice)
        continue

    if not staged:
        print("Nothing staged -- nothing written.")
        return

    print()
    print("Staged: " + ", ".join(staged))
    try:
        scope = ask_scope(is_plugin_file(path))
    except ValueError as e:
        print(f"Error: {e}")
        return
    # Only the plugin repository file carries a reason; the interface review does not use one.
    reason = ask_reason() if is_plugin_file(path) else None

    print()
    print("About to add:")
    for rid in staged:
        extra = f", reason: {reason}" if reason else ""
        print(f"  {rid} -> scope: {scope_display(scope)}{extra}")
    if input("Confirm? [y/N]: ").strip().lower() != "y":
        print("Cancelled.")
        return

    entries = load_exemptions(path)
    for rid in staged:
        entries.append({"key": "rule_id", "value": rid, "scope": scope, "reason": reason})
    save_exemptions(path, entries)
    print(f"Added {len(staged)} exemption(s). Total: {len(entries)}")


def interactive_update(path):
    entries = load_exemptions(path)
    if not entries:
        print("No exemptions to update.")
        return
    print_current_state(entries)
    raw = input("Which # to update? ").strip()
    if not raw.isdigit() or not (1 <= int(raw) <= len(entries)):
        print("Invalid selection.")
        return
    try:
        scope = ask_scope(is_plugin_file(path))
    except ValueError as e:
        print(f"Error: {e}")
        return
    if is_plugin_file(path):
        reason = ask_reason(entries[int(raw) - 1].get("reason")) or ""
        entry = op_update(path, int(raw), scope, reason)
        print(f"Updated #{raw}: {entry['value']} scope: {scope_display(scope)}; reason: {reason or '(none)'}")
    else:
        entry = op_update(path, int(raw), scope)
        print(f"Updated #{raw}: {entry['value']} scope: {scope_display(scope)}")


def interactive_remove(path):
    entries = load_exemptions(path)
    if not entries:
        print("No exemptions to remove.")
        return
    print_current_state(entries)
    raw = input("Which #(s) to remove (comma-separated)? ").strip()
    indices = [int(p.strip()) for p in raw.split(",") if p.strip().isdigit()]
    if not indices:
        print("Nothing selected.")
        return
    removed, remaining = op_remove(path, indices)
    for e in removed:
        print(f"Removed: {e['value']} ({scope_display(e['scope'])})")
    print(f"Total exemptions: {remaining}")


def interactive_clear(path):
    entries = load_exemptions(path)
    if not entries:
        print("No exemptions to clear.")
        return
    print("Clear which exemptions?")
    print("  [1] Everything")
    print("  [2] By name/scope")
    print("  [3] By rule ID")
    choice = input("> ").strip()
    if choice == "1":
        if input(f"This will remove all {len(entries)} exemptions. Continue? [y/N]: ").strip().lower() == "y":
            count = op_clear_all(path)
            print(f"Cleared all {count} exemptions.")
        else:
            print("Cancelled.")
    elif choice == "2":
        name = input("Name/scope to clear: ").strip()
        print(clear_by_scope_message(name, *op_clear_by_scope(path, name)))
    elif choice == "3":
        rid = input("Rule ID to clear: ").strip()
        removed, remaining = op_clear_by_rule(path, rid)
        print(f"Removed {removed} exemption entry(ies) for {rid}. {remaining} remain.")
    else:
        print("Not a valid choice.")


def interactive_menu(rule_set, path):
    title = f"{rule_set.title()} Exemptions"
    if is_plugin_file(path):
        title += f" ({path})"

    while True:
        entries = load_exemptions(path)
        print()
        print(f"=== Current {title} ===")
        print_current_state(entries)
        print()
        print("What do you want to do?")
        print("  [1] List exemptions")
        print("  [2] Add an exemption")
        print("  [3] Update an exemption")
        print("  [4] Remove exemption(s)")
        print("  [5] Clear exemptions")
        print("  [0] Quit")
        choice = input("> ").strip().lower()

        if choice in ("0", "q", "quit"):
            break
        elif choice == "1":
            continue
        elif choice == "2":
            interactive_add(rule_set, path)
        elif choice == "3":
            interactive_update(path)
        elif choice == "4":
            interactive_remove(path)
        elif choice == "5":
            interactive_clear(path)
        else:
            print("Not a valid choice.")


# ===========================================================================
# Argument parsing
# ===========================================================================

def build_parser():
    parser = argparse.ArgumentParser(
        prog="exempt_manager.py",
        description="Standalone CLI for Thunder rule exemptions - no AI or VS Code required.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--rule-set", choices=["plugin", "interface"], default=None,
                         help="Which exemptions file to operate on. If omitted: asked up front "
                              "in interactive mode, defaults to plugin for one-shot commands.")
    parser.add_argument("--path", "--plugin-path", dest="plugin_path", default=None,
                         help="Plugin rules: absolute path under which the "
                              f"{PLUGIN_EXEMPTIONS_DIRNAME}/{PLUGIN_EXEMPTIONS_FILENAME} file is created "
                              "(a folder in the plugin repository). Asked for when omitted.")

    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list", help="Show current exemptions")

    p_add = sub.add_parser("add", help="Add an exemption")
    p_add.add_argument("identifier", nargs="?", help="rule_id, e.g. rule_14")
    p_add.add_argument("--phase", help="Exempt an entire phase group instead of one rule")
    p_add.add_argument("--category", help="Exempt an entire holistic category instead of one rule")
    p_add.add_argument("--scope", required=True,
                       help='"global" for every plugin in the repository (or a single-plugin repository), or '
                            'comma-separated plugin names (e.g. DeviceInfo) or folder names (e.g. AppGateway) '
                            'to exempt only those plugins. For interface rules: interface names.')
    p_add.add_argument("--reason", help="Why the rule is exempted (optional)")

    p_update = sub.add_parser("update", help="Update an exemption's scope and/or reason")
    p_update.add_argument("index", type=int, help="# from `list`")
    p_update.add_argument("--scope", help='"global", or comma-separated plugin names or folder names (interface names for interface rules)')
    p_update.add_argument("--reason", help='New reason; "" removes it')

    p_remove = sub.add_parser("remove", help="Remove one or more exemptions")
    p_remove.add_argument("indices", type=int, nargs="+", help="One or more # from `list`")

    p_clear = sub.add_parser("clear", help="Clear exemptions")
    p_clear.add_argument("rule_id", nargs="?", help="Clear only entries for this rule ID")
    p_clear.add_argument("--all", action="store_true", help="Clear everything (asks to confirm)")
    p_clear.add_argument("--scope", help="Remove this name from every entry's scope; an entry left with no names is deleted")

    return parser


def ask_rule_set():
    print("Which rule set?")
    # Counts are read live from the rules YAML so they never go stale.
    print(f"  [1] Plugin rules ({len(load_rule_index('plugin'))} rules)")
    print(f"  [2] Interface rules ({len(load_rule_index('interface'))} rules)")
    choice = input("> ").strip()
    return "interface" if choice == "2" else "plugin"


def resolve_exemptions_file(raw):
    """Return the exemptions file under the absolute path given by the user, or raise ValueError saying
    why the path cannot be used: <path>/Exemptions/thunder-plugin-exemptions.yaml, or
    <path>/thunder-plugin-exemptions.yaml when the path already is an Exemptions folder."""
    raw = raw.strip().strip('"').strip("'")
    if not raw:
        raise ValueError("no path given")
    base = Path(raw).expanduser()
    if not base.is_absolute():
        raise ValueError(f"'{raw}' is not an absolute path")
    if not base.is_dir():
        raise ValueError(f"'{base}' does not exist or is not a folder")
    base = base.resolve()
    folder = base if base.name == PLUGIN_EXEMPTIONS_DIRNAME else base / PLUGIN_EXEMPTIONS_DIRNAME
    if folder.exists() and not folder.is_dir():
        raise ValueError(f"'{folder}' exists but is not a folder")
    target = folder / PLUGIN_EXEMPTIONS_FILENAME
    if target.resolve() == RULE_SETS["interface"]["exemptions_file"].resolve():
        raise ValueError("that is the local interface exemptions file")
    return target


def create_exemptions_file(path):
    """Create the Exemptions folder and an empty exemptions file if they are not there yet."""
    if not path.parent.is_dir():
        path.parent.mkdir()
        print(f"Created folder: {path.parent}")
    if not path.exists():
        save_exemptions(path, [])
        print(f"Created file:   {path}")


def find_repo_root(start):
    """The nearest folder at or above start that holds a .git folder or file, or None."""
    for folder in [start, *start.parents]:
        if (folder / ".git").exists():
            return folder
    return None


def find_existing_exemption_files(root):
    """Every Exemptions/thunder-plugin-exemptions.yaml under root, skipping .git and other hidden folders."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        if Path(dirpath).name == PLUGIN_EXEMPTIONS_DIRNAME and PLUGIN_EXEMPTIONS_FILENAME in filenames:
            found.append((Path(dirpath) / PLUGIN_EXEMPTIONS_FILENAME).resolve())
    return sorted(found)


def one_file_per_repository(path):
    """Keep a single exemptions file per repository: if the repository of path already has one somewhere
    else, use that file instead. Exits if the repository already has more than one."""
    root = find_repo_root(path.parent if path.parent.exists() else path.parent.parent)
    if root is None:
        print("Note: this path is not inside a git repository, so it cannot be checked for an existing "
              "exemptions file.")
        return path
    existing = find_existing_exemption_files(root)
    if not existing or existing == [path]:
        return path
    if len(existing) == 1:
        print(f"This repository already has its exemptions file: {existing[0]}")
        print("A repository has only one exemptions file (it covers every plugin in the repository), "
              "so that file is used.")
        return existing[0]
    print(f"Error: this repository has {len(existing)} exemptions files, but it should have only one:",
          file=sys.stderr)
    for f in existing:
        print(f"  {f}", file=sys.stderr)
    print("Merge them into one file and delete the others, then run this again.", file=sys.stderr)
    sys.exit(1)


ONE_FILE_NOTE = f"""\
Plugin exemptions are kept in ONE file per repository:
  <path>/{PLUGIN_EXEMPTIONS_DIRNAME}/{PLUGIN_EXEMPTIONS_FILENAME}
That single file covers every plugin in the repository, also when the repository has several plugins;
each exemption's scope says which plugins it applies to. If the repository already has this file, the
script finds it and uses it, wherever you point.
"""


def ask_exemptions_file():
    """Ask for the file location until a usable absolute path is given; empty input quits."""
    print(ONE_FILE_NOTE)
    while True:
        try:
            raw = input(f"Under which absolute path should the {PLUGIN_EXEMPTIONS_DIRNAME} folder be created? (Enter to quit): ").strip()
        except EOFError:
            print()
            print("Error: no --path given and no input to read it from.", file=sys.stderr)
            sys.exit(1)
        if not raw:
            print("Cancelled.")
            sys.exit(0)
        try:
            return resolve_exemptions_file(raw)
        except ValueError as e:
            print(f"Error: {e}. Try again.")


def exemptions_path(rule_set, plugin_path, create=True):
    """The file to operate on: the plugin's own file for plugin rules, the local file for interfaces.
    With create=False (a pure read such as `list`) a missing folder or file is not created."""
    if rule_set == "interface":
        if plugin_path:
            print("Error: --path is only used with the plugin rule set.", file=sys.stderr)
            sys.exit(1)
        return RULE_SETS["interface"]["exemptions_file"]
    if plugin_path:
        try:
            path = resolve_exemptions_file(plugin_path)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        path = ask_exemptions_file()
    path = one_file_per_repository(path)
    if create:
        try:
            create_exemptions_file(path)
        except OSError as e:
            print(f"Error: could not create {path}: {e}", file=sys.stderr)
            sys.exit(1)
    elif not path.exists():
        print(f"Exemptions file: {path} (not created yet)")
        return path
    print(f"Exemptions file: {path}")
    return path


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.command is None:
        # Interactive mode: ask up front if --rule-set wasn't given explicitly.
        rule_set = args.rule_set or ("plugin" if args.plugin_path else ask_rule_set())
        interactive_menu(rule_set, exemptions_path(rule_set, args.plugin_path))
        return

    # One-shot subcommands: keep defaulting to plugin when not specified,
    # since --rule-set is already available right there on the command line.
    args.rule_set = args.rule_set or "plugin"
    if args.rule_set == "interface" and getattr(args, "reason", None) is not None:
        print("Error: --reason is only used with the plugin rule set (interface exemptions have no reason).",
              file=sys.stderr)
        sys.exit(1)
    path = exemptions_path(args.rule_set, args.plugin_path, create=args.command != "list")

    if args.command == "list":
        cmd_list(args, path)
    elif args.command == "add":
        cmd_add(args, path)
    elif args.command == "update":
        cmd_update(args, path)
    elif args.command == "remove":
        cmd_remove(args, path)
    elif args.command == "clear":
        cmd_clear(args, path)


if __name__ == "__main__":
    main()
