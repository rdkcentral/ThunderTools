# Design: Thunder Plugin QA System

## Architecture Overview

The system uses VS Code Copilot Chat slash commands backed by `.prompt.md` files.
Rules are stored in separate YAML files and loaded at runtime — prompts contain
behaviour logic, YAML files contain the rule data. This separation means rules
can be updated without touching prompt logic.

```
User types /thunder-plugin-review Dictionary
       │
       ▼
thunder-plugin-review.prompt.md
       │
       ▼
rules/thunder-plugin-rules.yaml   ← 92 unified rules (rule_01 to rule_92)
       │
       ▼
Plugin files in ThunderNanoServices/Dictionary/
       │
       ▼
Chat report: Issue Summary table, failures only
       │
       ▼
Reports/plugin/Dictionary_2026-06-05.html   <- HTML report with clickable issue navigation and syntax-highlighted code blocks
```

```
User types /thunder-plugin-rule-manager
       │
       ▼
thunder-plugin-rule-manager.prompt.md   ← behaviour: questionnaire + file sync logic
       │ collects via vscode_askQuestions
       ▼
User answers (or pastes filled template)
       │
       ▼
Atomically updates 4 files:
  thunder-plugin-rules.yaml
  thunder-plugin-review.prompt.md
  README.md
  specs/plugin/spec.md
```

## Delivery Mechanism

**File type:** VS Code Copilot Chat prompt files (`.prompt.md`)
**Registration:** `chat.promptFilesLocations` key in VS Code `settings.json`
  set to `ThunderTools/PluginQualityAdvisor/Prompts: true`
**Invocation:** User types `/thunder-plugin-review`, `/thunder-interface-review`,
  `/thunder-generate-plugin`, `/thunder-plugin-rule-manager`,
  `/thunder-interface-rule-manager`, `/thunder-plugin-rule-catalog`, or
  `/thunder-interface-rule-catalog` in Copilot Chat

**Prompt file frontmatter (optional, not required for the command to function):**

```markdown
---
title: Thunder Plugin Rule Review
description: Semantic code review for Thunder plugins — understand first, then check
---
```

Some prompt files in this delivery include this block (both rule-manager prompts, both rule-catalog
prompts) and some don't (`thunder-plugin-review.prompt.md`, `thunder-interface-review.prompt.md`,
`thunder-generate-plugin.prompt.md`) — all of them register and run correctly as slash commands either
way. Where present, frontmatter gives the command a nicer name/description in the Copilot Chat command
picker; it is not load-bearing for basic invocation.

## Unified Review Methodology (ALL 92 rules)

Every rule — whether it targets a specific block (the 40 phase checkpoints:
`rule_01`–`rule_38`, `rule_85` and `rule_92`) or a broader concern (`rule_39`–`rule_84` and `rule_86`–`rule_91`)
— uses the same "understand first, then check" approach:

1. **UNDERSTAND** — Read ALL plugin source files first. Build a complete mental model
   of the plugin's architecture: lifecycle flow, threading model, ownership patterns,
   data flow, and how Initialize/Deinitialize relate.
2. **FOCUS** — For the specific rule, examine the relevant code block WITH full context
   already understood. Never examine a block in isolation.
3. **REASON** — Ask the rule's question. If the specific block looks wrong in isolation
   but is correct given the full plugin architecture, it's not a real violation.
4. **JUDGE** — A rule FAILs only when the code is genuinely unsafe or incorrect in the
   context of the whole plugin. If the developer's approach is valid in context →
   downgrade severity and explain in the `reasoning` field.
5. **CITE** — exact [File:line] for any genuine failure
6. **FIX** — show corrected code block, not the whole file

This means: no block-wise pattern matching, no checking one line without understanding
its surrounding lifecycle. The reviewer must reason like a senior developer who has
read the entire plugin before commenting on any single line.

## Contextual Judgment

The JUDGE step implements severity downgrade logic:

| Scenario | Effective status |
|---|---|
| Rule satisfied → PASS | `PASS` |
| Rule violated, no mitigating context → FAIL | `VIOLATION` (or `WARNING`/`SUGGESTION` per YAML) |
| Rule technically violated but developer's approach is valid in context | downgrade one level; add `reasoning` |
| Rule violated with residual risk but approach is reasonable | downgrade to `WARNING`; add `reasoning` |

The `reasoning` field in the output block is **required** when severity is downgraded;
it is omitted when no downgrade occurs. Severity is never escalated above the level
defined in the YAML source.

## YAML Rule Structures

The YAML file contains two sections that produce identical report output:

**Phase checkpoints** (40 rules, under `phase_X_checkpoints` keys):
- Fields: `rule_id`, `name`, `severity`, `phase`, `extraction`, `bounded_query`, `verification_logic`, `conditional`, `skip_condition`, `citation`, `fix_template`

**Holistic Rules (8 sub-phases)** (52 rules, under `general_rules` key):
- Fields: `rule_id`, `name`, `severity`, `category`, `review_question`, `review_method`, `evidence_requirement`

Both types produce the same kind of finding in the report. The structural
difference is an internal implementation detail — users see one unified Issue
Summary table, sorted by severity, with a linked Detailed Findings section per issue.

## YAML Plugin Rule Structure

Each rule in `thunder-plugin-rules.yaml`:

```yaml
- rule_id: "rule_17"
  name: "IShell AddRef in Initialize"
  severity: "violation"         # violation | warning | suggestion
  phase: "lifecycle"

  extraction:
    target: "IShell* member assignment and AddRef() call in Initialize()"
    method: "Read Initialize() body looking for _service (or similar IShell* member) assignment"
    code_block: "Lines in Initialize() that assign the service pointer"

  bounded_query:
    question: "Is AddRef() called on the stored IShell* pointer immediately after assignment in Initialize()?"
    expected_answer: "Yes"

  verification_logic:
    - "1. Check if the class has an IShell* member variable (e.g. _service, _shell)"
    - "2. If no IShell* member → SKIP this checkpoint"
    - "3. If IShell* member exists: find the assignment in Initialize() (e.g. _service = service;)"
    - "4. Check that AddRef() is called on it immediately after: _service->AddRef();"
    - "5. If AddRef() is missing → VIOLATION"

  conditional: true    # true = SKIP if prerequisite not found
  skip_condition: "Class has no stored IShell* member variable"

  citation:
    line_format: "[PluginName.cpp:LINE] IShell* stored but AddRef() not called after assignment"
    rule: "thunder-plugin-rules.yaml / rule_17"

  fix_template: |
    const string Initialize(PluginHost::IShell* service) {
        ASSERT(service != nullptr);
        _service = service;
        _service->AddRef();   // ADD THIS — must AddRef when storing the pointer
        // ...
    }
```

## YAML Interface Rule Structure

Each rule in `thunder-interface-rules.yaml`:

```yaml
- id: "core_10_1"
  name: "@json Tag (CRITICAL)"
  severity: "warning"
  description: |
    Without the @json tag, ZERO JSON-RPC code is generated for the interface.
    This is the most common critical omission. The tag must appear immediately
    above the struct declaration as: // @json 1.0.0
  extraction_logic: |
    1. Read the comment lines immediately above the interface struct declaration and determine whether an @json tag is present
    2. Verify the @json tag is directly adjacent to the 'struct EXTERNAL I...' line (no blank lines)
  verification_logic: |
    1. Tag must appear as: // @json 1.0.0
    2. Must be immediately above the struct declaration (no blank lines between)
    3. If the interface should generate JSON-RPC code and the tag is missing → WARNING
    4. If the interface is intentionally not JSON-RPC (pure COM only) → acceptable to omit
  violation_pattern: "No @json comment found above interface struct — no RPC code will be generated"
  fix_template: |
    // @json 1.0.0            ← ADD THIS
    struct EXTERNAL IMyInterface : virtual public Core::IUnknown {
        enum { ID = RPC::ID_MY_INTERFACE };
        // ...
    };
  citation: |
    ThunderInterfaces/interfaces/IDictionary.h:LINE — @json 1.0.0 above struct
```

NOTE: No `category` field in interface rules — it was removed in v3.2.2 as unused by validation logic.

## Report Design Decisions

**Why show failures only?**
Developers fixing bugs need to see what's broken, not a list of 15 passing
checks before finding the 2 that fail. The report header shows pass/fail/skip totals
for completeness without clutter.

**Why an Issue Summary table plus Detailed Findings?**
The summary table (Issue No., Status, Rule, File, Line, Issue), sorted violations
first, makes the report easy to scan. Each row links to a self-contained detail
section: what's wrong in plain English, the code found with its [File:line], and
the fix. The reviewer still works through each rule's question internally; that
structured reasoning is not printed in the report.

**Citation format:** `[{ActualPluginName}.cpp:{LineNumber}]`
Always uses the real plugin name from the user's command. Never uses placeholder
text like `{PluginName}` in output.

**Severity indicators:**
- ❌ = Violation (must fix — causes bugs, crashes, or codegen failures)
- ⚠️ = Warning (should fix — best practice violation)
- 💡 = Suggestion (optional — style/consistency)

## File Scoping Rules (Critical for Correctness)

**Phase 1 (Module Structure):**
- rule_01 applies ONLY to `Module.h` — checks MODULE_NAME starts with Plugin_ prefix
- rule_02 applies ONLY to `Module.cpp` — checks MODULE_NAME_DECLARATION(BUILD_REFERENCE)
- rule_03 applies ONLY to `Module.h` — checks for `#pragma once` instead of legacy `#ifndef` guard

**Phase 3 (Class Registration):**
- rule_14 applies ONLY to the main Plugin class (implements PluginHost::IPlugin)
- Internal helper classes (Notification, Sink, Config, etc.) are excluded

**Conditional checkpoints:**
If the prerequisite is not found (e.g. no stored IShell pointer for rule_17), the checkpoint SKIPS — it does not fail.

## Plugin Generator Design

**Why `vscode_askQuestions` not chat?**
Parameters collected via VS Code's native dialog appear as a structured form,
not a back-and-forth conversation. This is faster and avoids parsing chat text.

**Why interactive PSG mode (not --config)?**
PSG's interactive mode is stable. The --config path has known bugs. Running PSG
interactively and feeding answers programmatically is more reliable.

**Include path fix:**
PSG has a known bug where generated .h files have incorrect include paths.
After PSG completes, the generator automatically fixes these — no other
modifications are made to generated files.

**Answer mapping:**
- "Yes"/"No" from VS Code dialog → "y"/"n" for PSG prompts
- Empty OutputDirectory → current working directory (PSG's default)
- Multiple interface paths → feed one per PSG prompt, then Enter on empty line
- "Does your plugin rely on Thunder subsystems?" → "y" if ANY of Preconditions,
  Terminations, or Controls is non-empty; "n" otherwise

## Setup Script Design

The `setup-prompts.py` script does the following:

1. Detect VS Code settings.json location (platform-specific paths, also checks VS Code Insiders;
   `VSCODE_SETTINGS_PATH` overrides)
2. Parse the JSON (missing or empty file → `{}`). If the file is not plain JSON — VS Code allows
   comments and trailing commas — stop without writing and print the entry to add by hand,
   because rewriting it would lose the comments or the existing settings
3. Create a timestamped backup of existing settings.json
4. Merge the new entry: the absolute `.../PluginQualityAdvisor/Prompts` path set to `true`, and set
   any other `PluginQualityAdvisor/Prompts` path to `false` to avoid slash command collisions
5. Write back to settings.json
6. Print success message, next steps (Ctrl+Shift+P → Reload Window), and all seven slash commands

**Idempotent:** Running the script multiple times does not duplicate entries.
**Non-destructive:** All other existing settings are preserved; an unparseable file is never touched.

## YAML File Versioning

- `thunder-plugin-rules.yaml`: version 3.11.0
  - 40 checkpoints, organisation: Phase1:3, Phase2:10, Phase3:3, Phase4:12, Phase5:3,
    Phase5C:2, Phase6:3, Phase7:3, Phase8:1; plus 52 holistic rules
  - rule_86 (holistic, inter_plugin_design, violation): no RPC client
     loopback to Thunder for inter-plugin access
  - rule_87 (holistic, inter_plugin_design, suggestion): use Thunder
    subsystems (preconditions / IsActive) instead of a provider plugin when only availability is needed
  - rule_88 (holistic, com_safety, warning): no COM interface acquired,
    stored and released without ever being used (e.g. NetworkManager's QueryInterface<IPlugin> keep-alive)
  - rule_89 (holistic, concurrency, violation): a mutex must be unlocked by the
    thread that locked it (e.g. PowerManager's std::mutex released in a completion handler); use Core::BinairySemaphore
  - rule_90 (holistic, inter_plugin_design, warning): one Root() per plugin plus
    QueryInterface, with complete IRemoteConnection handling, checked even for in-process configs (e.g. AppGateway)
  - rule_91 (holistic, inter_plugin_design, violation): a plugin must not start other plugins over COM-RPC
    (IShell::Activate, IController) or JSON-RPC (Controller activate); lifecycle-manager plugins downgraded to warning
  - rule_92 (Phase 7 checkpoint, violation, conditional): every Thunder header the plugin includes must have its
    library linked (websocket, cryptalgo, localtracer, ...; Plugins already re-exports Core/COM/Messaging);
    generalises rule_85, which keeps the generated JSON-RPC / Definitions case
  - v3.11.0: rule_70 (holistic, code_quality_security, warning) renamed "Logging Uses Thunder TRACE Only (No printf)"
    and extended to all non-TRACE logging: only TRACE, TRACE_GLOBAL, TRACE_DURATION and TRACE_L1-L5 are allowed;
    SYSLOG, LOGINFO/LOGERR, plugin logger macros, syslog(), RDK_LOG, GLib logging and direct console output
    (printf/fprintf(stderr)/cout/cerr) are flagged, one finding per mechanism; tests, tools and vendored code are
    not flagged
  - New checkpoints added over v1.0.0: rule_08 (nullptr after Release), rule_09–10 (COM ownership + no-throw), rule_16
    rule_33 (connectionId guard),
    rule_35 (JSON::Container configuration), rule_36 (no hardcoded numeric tuning parameters)

- `thunder-interface-rules.yaml`: version 3.2.2
  - 16 core rules + 3 advisory = 19 total
  - No `category` field — removed in v3.2.2

## Exemption Architecture

Exemption handling is an extension of the existing review flow, not a separate prompt or service. The standalone Python CLI writes the exemptions file, and the reviews read it. Plugin exemptions are shared team policy, committed in the plugin's own repository; interface exemptions stay local.

```text
python PluginQualityAdvisor/exempt_manager.py --path C:\work\entservices-appgateway add rule_06 --scope AppGateway --reason "Legacy C API"
       |
       v
<plugin repository>/<any folder>/Exemptions/thunder-plugin-exemptions.yaml   (one per repository, committed)
       |
       +--> /thunder-plugin-review and /thunder-plugin-rule-catalog (search the workspace; also read the
       |    older local PluginQualityAdvisor/Exemptions/thunder-plugin-exemptions.local.yaml)
       +--> Copilot pull request review (skills/code-review/SKILL.md; searches the PR's repository)
       |
       v
Load rules -> load exemptions -> execute all rules -> JUDGE -> apply exemption -> report
                                                        |
                         +------------------------------+------------------------------+
                         v                                                             v
              EXEMPT table-only row                               normal Issue Summary + Detailed Findings
```

The interface review uses the same flow with the local `PluginQualityAdvisor/Exemptions/thunder-interface-exemptions.local.yaml` and the 19-rule set. `*.local.yaml` files are ignored by Git (`.gitignore` at the ThunderTools root). Only `exempt_manager.py` creates a folder or file, and only when it actually writes (e.g. `add`) — never on a pure read such as `list`. No review or catalog prompt creates anything: if the folder or file is missing, it treats every rule as not exempted and continues, leaving the filesystem untouched.

## Exemption Schema and CLI

Each entry contains exactly one selector (`rule_id`, `phase`, or `category`) and `scope`. Scope is `global` or a list of names: plugin names or plugin folder names (compared without regard to case) for plugin rules, interface names for interface rules. A plugin repository entry may also carry an optional `reason`; interface entries have none. The CLI also writes a `description` (rule name and severity, or group name and size) for people reading the file; it is never used to match rules. There is no expiry, author, or other audit metadata.

`PluginQualityAdvisor/exempt_manager.py` is the only authoring tool. It uses the Python standard library and supports `list`, `add`, `update`, `remove`, and `clear`, with `--rule-set plugin|interface` and `--path` (plugin repository folder). It keeps one exemptions file per repository: if the repository already has one elsewhere, that file is used. `clear --scope NAME` takes the name out of each entry's scope and deletes an entry only when no names are left. The read-only rule catalogs may display exemption status but never change any file.

## Exemption Report Boundary

PASS and SKIP remain unchanged. A non-exempt failure stays in the normal Issue Summary and receives a detailed finding. A matching VIOLATION, WARNING, or SUGGESTION is reclassified as `EXEMPT` only after JUDGE, omitted from the blocking Issue Summary, and rendered once in a separate table with exactly `Rule`, `Status`, `File`, `Line`, and `Issue` columns. The Issue value is concise and one line, with ` (reason: <reason>)` appended when the plugin repository entry has one; no expanded `What's wrong`, `Code found`, or `Fix` block and no separate reason column is generated for exempted findings.