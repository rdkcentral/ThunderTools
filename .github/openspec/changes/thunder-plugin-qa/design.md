# Design: Thunder Plugin QA System

## Architecture Overview

The system uses VS Code Copilot Chat slash commands backed by `.prompt.md` files. `setup-prompts.py`
makes each command available as a prompt file (Local harness) and as an agent skill that points to the
same prompt file (Copilot harness).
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
rules/thunder-plugin-rules.yaml   ← 85 unified rules (rule_01 to rule_85)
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
**Registration (both done by `setup-prompts.py`):**
- Local harness: `chat.promptFilesLocations` key in VS Code `settings.json`, with the absolute
  `.../ThunderTools/PluginQualityAdvisor/Prompts` path set to `true`
- Copilot harness (the default for new chats, which runs agent skills but not prompt files): one skill
  per command in the user skills folder, `~/.copilot/skills/<command>/SKILL.md`. Each skill only tells
  Copilot to read and follow the matching prompt file in this ThunderTools folder, so the prompt files
  stay the single source
**Invocation:** User types `/thunder-plugin-review`, `/thunder-interface-review`,
  `/thunder-generate-plugin`, `/thunder-plugin-rule-manager`, `/thunder-interface-rule-manager`,
  `/thunder-plugin-rule-catalog`, or `/thunder-interface-rule-catalog` in Copilot Chat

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

## Unified Review Methodology (ALL 85 rules)

Every rule — whether it targets a specific block (the 39 phase checkpoints:
`rule_01`–`rule_38` and `rule_85`) or a broader concern (`rule_39`–`rule_84`)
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

**Phase checkpoints** (39 rules, under `phase_X_checkpoints` keys):
- Fields: `rule_id`, `name`, `severity`, `phase`, `extraction`, `bounded_query`, `verification_logic`, `conditional`, `skip_condition`, `citation`, `fix_template`

**Holistic Rules (8 sub-phases)** (46 rules, under `general_rules` key):
- Fields: `rule_id`, `name`, `severity`, `category`, `review_question`, `review_method`, `evidence_requirement`

Both types produce the same YAML output block in the report. The structural
difference is an internal implementation detail — users see one unified list
of findings grouped by file.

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
- id: "core_8_1"
  name: "@json Tag (CRITICAL)"
  severity: "violation"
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
    3. If the interface should generate JSON-RPC code and the tag is missing → VIOLATION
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

**Why YAML-style per-checkpoint output?**
The structured format (rule_id, question, answer, extracted_code, citation,
fix) makes it easy to scan. Each violation is self-contained: what was checked,
what was found, exactly where, and exactly how to fix it.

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
- Empty OutputDirectory → default to ThunderNanoServices
- Multiple interface paths → feed one per PSG prompt, then Enter on empty line
- "Does your plugin rely on Thunder subsystems?" → "y" if ANY of Preconditions,
  Terminations, or Controls is non-empty; "n" otherwise

## Setup Script Design

The `setup-prompts.py` script sets up every `/thunder-*` command in two ways.

**1. Prompt files (Local harness)**

1. Detect VS Code settings.json location (platform-specific paths, also checks VS Code Insiders;
   `VSCODE_SETTINGS_PATH` overrides)
2. Parse the JSON (missing or empty file → `{}`). If the file is not plain JSON (VS Code allows
   comments and trailing commas), stop without writing and print the entry to add by hand,
   because rewriting it would lose the comments or the existing settings
3. Create a timestamped backup of existing settings.json
4. Merge the new entry: the absolute `.../PluginQualityAdvisor/Prompts` path set to `true`, and set
   any other `PluginQualityAdvisor/Prompts` path to `false` to avoid slash command collisions
5. Write back to settings.json

**2. Agent skills (Copilot harness)**

1. Use the user skills folder `~/.copilot/skills` (`PQA_SKILLS_DIR` overrides)
2. For each of the seven commands, write `<command>/SKILL.md`: front matter with the command name,
   description (taken from the prompt file's front matter, or a built-in one when it has none) and
   argument hint. The review, generate and catalog skills set `disable-model-invocation: false` and add
   a "use it when the user asks to…" sentence to the description, so Copilot can also start them when
   the user asks in plain words ("review the DeviceInfo plugin"); generate and the catalogs first ask
   the user in a VS Code dialog, so starting one by mistake changes nothing. The two rule-manager skills
   set `disable-model-invocation: true` and run only when the user types the command, because they
   change the rule files. The body tells Copilot to read the matching prompt file in full and follow it,
   and names the `PluginQualityAdvisor` folder the prompt file refers to
3. Mark each skill with a "Generated by ThunderTools PluginQualityAdvisor/setup-prompts.py" line that
   records the ThunderTools folder it points to. A skill folder without this marker (or whose `SKILL.md`
   is not valid UTF-8) was not made by the script and is never overwritten (it is reported instead)
4. A skill that points to another PluginQualityAdvisor folder is switched to this one and reported, so two
   copies never provide the same command
5. A command whose prompt file is missing is skipped and reported

Finally print the result, next steps (Ctrl+Shift+P → Reload Window) and all seven slash commands.
The script exits with a non-zero status if either part did not complete.

**Idempotent:** Running the script multiple times does not duplicate entries or rewrite unchanged skills.
**Non-destructive:** All other existing settings are preserved; an unparseable settings.json and skills
the script did not create are never touched.
**Single source:** The skills only point to the prompt files, so updating ThunderTools (`git pull`,
switching branches) updates the commands without running the script again.

## YAML File Versioning

- `thunder-plugin-rules.yaml`: version 3.3.0
  - 39 checkpoints, organisation: Phase1:3, Phase2:10, Phase3:3, Phase4:12, Phase5:3,
    Phase5C:2, Phase6:3, Phase7:2, Phase8:1; plus 46 holistic rules
  - New checkpoints added over v1.0.0: rule_08 (nullptr after Release), rule_09–10 (COM ownership + no-throw), rule_16
    rule_33 (connectionId guard),
    rule_35 (JSON::Container configuration), rule_36 (no hardcoded numeric tuning parameters)

- `thunder-interface-rules.yaml`: version 3.2.2
  - 16 core rules + 3 advisory = 19 total
  - advisory_m3_1 explicitly excludes std::vector (core_12_1 covers that)
  - No `category` field — removed in v3.2.2

## Exemption Architecture

Exemption handling is an extension of the existing review flow, not a separate prompt or service. The standalone Python CLI writes local state, and the review prompts read that state.

```text
python PluginQualityAdvisor/exempt_manager.py --rule-set plugin add rule_14 --scope Dictionary
       |
       v
PluginQualityAdvisor/Exemptions/thunder-plugin-exemptions.local.yaml
       |
       v
Load rules -> load exemptions -> execute all rules -> JUDGE -> apply exemption -> report
                                                        |
                         +------------------------------+------------------------------+
                         v                                                             v
              EXEMPT table-only row                               normal Issue Summary + Detailed Findings
```

The interface review uses the same flow with its own local file and 19-rule set. Only `exempt_manager.py` creates the folder/file, and only when it actually writes (e.g. `add`) — never on a pure read. Neither review prompt creates anything: if the folder or file is missing when a review runs, it simply treats every rule as not exempted and continues, leaving the filesystem untouched. Local files are ignored by Git and are not shared policy.

## Exemption Schema and CLI

Each entry contains exactly one selector (`rule_id`, `phase`, or `category`) and `scope`. Scope is `global` or a list of plugin/interface names. The schema has no reason, expiry, author, or other audit metadata.

`PluginQualityAdvisor/exempt_manager.py` is the only authoring interface. It uses the Python standard library and supports `list`, `add`, `update`, `remove`, and `clear` with `--rule-set plugin|interface`. The read-only rule catalog may display exemption status but never changes local state.

## Exemption Report Boundary

PASS and SKIP remain unchanged. A non-exempt failure stays in the normal Issue Summary and receives a detailed finding. A matching VIOLATION, WARNING, or SUGGESTION is reclassified as `EXEMPT` only after JUDGE, omitted from the blocking Issue Summary, and rendered once in a separate table with exactly `Rule`, `Status`, `File`, `Line`, and `Issue` columns. The Issue value is concise and one line; no expanded `What's wrong`, `Code found`, `Fix`, or reason block is generated for exempted findings.