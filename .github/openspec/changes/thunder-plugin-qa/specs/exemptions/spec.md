# Delta for Rule Exemptions

## ADDED Requirements

### Requirement: Plugin exemptions are kept in one file per plugin repository

Plugin exemptions MUST be stored in the plugin's own repository, in a single committed file named `thunder-plugin-exemptions.yaml` inside a folder named `Exemptions`. The folder MAY be anywhere in the repository. One file MUST cover every plugin in the repository; each entry's `scope` says which plugins it applies to.

`/thunder-plugin-review`, `/thunder-plugin-rule-catalog` and the Copilot pull request review (`skills/code-review/SKILL.md`) MUST find the file by searching the repository (skipping `.git` and other hidden folders). If none is found, nothing is exempted and this is not an error. If more than one is found, all of them MUST be read, and the pull request review MUST say in its overview that they should be merged into one.

`/thunder-plugin-review` and `/thunder-plugin-rule-catalog` MUST also read the older local file `PluginQualityAdvisor/Exemptions/thunder-plugin-exemptions.local.yaml`, when it exists, and add its entries to the same lookup.

### Requirement: Interface exemptions stay local and ignored

Interface exemptions MUST be stored in `PluginQualityAdvisor/Exemptions/thunder-interface-exemptions.local.yaml`. Files matching `PluginQualityAdvisor/Exemptions/*.local.yaml` MUST be ignored by Git (`.gitignore` at the ThunderTools root), and local state MUST NOT transfer through a fresh clone.

### Requirement: Exemption files are created only when written

`exempt_manager.py` MUST create the `Exemptions` folder and an empty `exemptions:` file only when it writes (e.g. `add`), never on a pure read (`list`). The review and catalog prompts MUST NOT create a folder or file: when one is missing they MUST treat every rule as not exempted for that run and continue, leaving the filesystem untouched.

### Requirement: Exemption entries use a small schema

Each entry in the `exemptions:` list MUST contain exactly one selector, `rule_id`, `phase`, or `category`, and a `scope`, which is either `"global"` or a list of names.

- A rule selector matches one rule. `phase: "phase_6"` matches every rule under the YAML section `phase_6_checkpoints` (`phase_6_checkpoints` is also accepted). `category: "concurrency"` matches every holistic rule with that `category:`. For interface rules, `category: "core_rules"` or `"advisory_rules"` matches that whole list.
- In the plugin repository file, a scope name matches a plugin by its plugin name (`MODULE_NAME` in `Module.h` without `Plugin_`) or by its folder name. Names MUST be compared without regard to case. Interface scope names are interface names.
- A plugin repository entry MAY contain `reason` (why the rule is accepted). Interface entries MUST NOT contain `reason`.
- An entry MAY contain `description`, which the CLI fills in from the rules file (rule name and severity, or group name and number of rules) for people reading the file. It MUST NOT be used to match rules.
- Entries MUST NOT contain `added_by`, `added_date`, `expires`, or other audit metadata.

Example:

```yaml
exemptions:
  - rule_id: "rule_06"
    description: "NULL vs nullptr (warning)"
    scope: ["AppGateway"]
    reason: "Legacy C API needs NULL"
  - phase: "phase_6"
    description: "Phase 6 - Configuration (3 rules)"
    scope: "global"
```

### Requirement: Exemptions use the standalone Python CLI

`PluginQualityAdvisor/exempt_manager.py` MUST be the only authoring tool for exemption files. It MUST use only the Python standard library and support `list`, `add`, `update`, `remove`, and `clear`, with the global options `--rule-set plugin|interface` and `--path`.

- **Plugin rule set:** `--path` (or an answer to the CLI's question) gives an absolute, existing folder; the file is `<path>/Exemptions/thunder-plugin-exemptions.yaml`, or `<path>/thunder-plugin-exemptions.yaml` when the path already is an `Exemptions` folder. If the repository (found through its `.git`) already has an exemptions file elsewhere, the CLI MUST use that file instead, and if it already has more than one, the CLI MUST stop and ask for them to be merged.
- **Interface rule set:** the CLI MUST use the local interface file, and MUST refuse `--path` and `--reason`.
- `add` MUST require `--scope` and accept a rule ID, `--phase`, or `--category`; `--reason` is optional. `update` MUST change the scope and/or reason of the entry selected by index. `remove` MUST accept one or more indexes. `clear` MUST support `--all`, a rule ID, or `--scope NAME`.
- `clear --scope NAME` MUST remove that name from every entry's scope (compared without regard to case) and delete an entry only when no names are left, so the other plugins it names keep their exemption. `clear --scope global` deletes the entries scoped `"global"`.
- Running the script without arguments MUST start interactive mode.

Example commands:

```text
python PluginQualityAdvisor/exempt_manager.py --path C:\work\entservices-appgateway list
python PluginQualityAdvisor/exempt_manager.py --path C:\work\entservices-appgateway add rule_06 --scope AppGateway --reason "Legacy C API"
python PluginQualityAdvisor/exempt_manager.py --path C:\work\entservices-appgateway add --phase phase_6 --scope global
python PluginQualityAdvisor/exempt_manager.py --path C:\work\entservices-appgateway clear --scope AppAction
python PluginQualityAdvisor/exempt_manager.py --rule-set interface add core_13_1 --scope IDictionary
```

### Requirement: Exemptions do not change review execution

The plugin and interface review prompts MUST load their exemptions after loading the rules and before evaluating rules. Every rule MUST still execute in full and receive semantic contextual JUDGE processing.

Exemption status MUST be checked only after the effective status is finalized:

- PASS and SKIP remain unchanged.
- A non-exempted VIOLATION, WARNING, or SUGGESTION remains a normal finding.
- A matching VIOLATION, WARNING, or SUGGESTION becomes `EXEMPT`.

### Requirement: Exempted findings are concise and separate

An exempted finding MUST be omitted from the blocking Issue Summary and MUST NOT receive an individual Detailed Findings block. It MUST appear in a separate `Exempted Findings` section after Skipped Rules.

The section MUST contain one table with exactly these columns: `Rule`, `Status`, `File`, `Line`, and `Issue`. The `Issue` value MUST be a concise one-line description of the finding; when the matching plugin repository entry has a `reason`, ` (reason: <reason>)` MUST be appended to it. The table MUST NOT contain a separate `Reason` or `Exemption Reason` column, and MUST NOT contain expanded `What's wrong`, `Code found`, or `Fix` content.

The report header MUST include an `Exempted` count, and `PASS + FAIL + SKIP + EXEMPT` MUST reconcile to 92 plugin rules or 19 interface rules. Chat summaries MUST report exempted findings separately from blocking issues.

In the Copilot pull request review, an exempted finding MUST be reported as an inline comment with `[Exempted Violation]`, `[Exempted Warning]` or `[Exempted Suggestion]`, ending with `(exempted: <reason>)` or `(exempted)`, and the review overview MUST name the exemptions file(s) used.

### Requirement: Rule catalog remains read-only

The `thunder-plugin-rule-catalog.prompt.md` and `thunder-interface-rule-catalog.prompt.md` prompts MAY display rule definitions and current exemption status, but MUST NOT modify any exemption file. The plugin catalog MUST read the same sources as `/thunder-plugin-review` (every repository exemptions file in the open workspace and the older local file), so the catalog and the review agree. Exemption management MUST NOT depend on either catalog prompt.

### Requirement: CLI global options precede the subcommand

`--rule-set` and `--path` MUST be supplied before the subcommand name (e.g. `--path C:\work\repo add rule_14 --scope Dictionary`), because they are defined on the top-level argument parser rather than on each subcommand's parser. Supplying them after the subcommand MUST fail with an "unrecognized arguments" error rather than being silently accepted. Every documented example (README, this spec, and the review prompts' exemption hints) MUST use this ordering.

When `--rule-set` is omitted for a one-shot subcommand, the CLI MUST default to `plugin` without prompting. When it is omitted while launching interactive mode (no subcommand at all) and no `--path` is given, the CLI MUST ask the user to choose `plugin` or `interface` before showing any menu.

### Requirement: Interactive add flow stages across groups before writing

Interactive mode's Add flow MUST present rule groups one at a time (a "phase cart"): the user picks a group, selects one or more rules from it via a numbered list, and is returned to the group menu — never writing to the exemptions file at that point. This MUST repeat for as many groups as the user chooses, in any order.

Confirming the group menu with no input typed (an empty response) MUST be treated as the deliberate finish action — equivalent to a "Submit" choice — and MUST NOT be treated as an accidental dismissal or trigger silently redisplaying the menu. Only after this finish action does the flow ask for scope once for the whole staged batch (and, for the plugin rule set, an optional reason) and write every staged entry in a single pass.

Each group's displayed rule count MUST include both rules already exempted in the file and rules staged earlier in the same interactive session (deduplicated), recomputed every time the group menu is shown — never a count computed once and cached. Within a group's rule list, an already-exempted or already-staged rule MUST be visibly labeled as such, not left to be inferred from a checkbox or highlight alone.

The flow MUST NOT ask a separate "apply to all selected or answer individually" question: one scope and one reason apply to the whole staged batch.
