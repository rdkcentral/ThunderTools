# Delta for Plugin Validation

## ADDED Requirements

---

### Requirement: PluginQualityAdvisor folder created inside ThunderTools
A `PluginQualityAdvisor/` directory MUST be created inside the existing `ThunderTools/` folder,
containing all prompts, rules, setup script, and documentation for the QA system.

#### Scenario: Directory structure created
- GIVEN the ThunderTools repository
- WHEN the PluginQualityAdvisor system is delivered
- THEN the following structure MUST exist inside `ThunderTools/`:

```
ThunderTools/PluginQualityAdvisor/
├── README.md
├── setup-prompts.py               (cross-platform Python 3)
├── exempt_manager.py               (standalone exemption CLI, no AI required)
├── Update-Template-Guide/
│   ├── plugin-rule-template-guide.md
│   └── interface-rule-template-guide.md
├── Prompts/
│   ├── thunder-plugin-review.prompt.md
│   ├── thunder-interface-review.prompt.md
│   ├── thunder-generate-plugin.prompt.md
│   ├── thunder-plugin-rule-manager.prompt.md
│   ├── thunder-interface-rule-manager.prompt.md
│   ├── thunder-plugin-rule-catalog.prompt.md
│   └── thunder-interface-rule-catalog.prompt.md
├── skills/
│   └── code-review/
│       └── SKILL.md                 (PQA steps for the Copilot pull request review)
├── Exemptions/                      (local-only; *.local.yaml is git-ignored. Plugin exemptions are
│                                     committed in each plugin repository as Exemptions/thunder-plugin-exemptions.yaml)
└── rules/
    ├── thunder-plugin-rules.yaml
    └── thunder-interface-rules.yaml
```

#### Scenario: Rules files are the source of truth
- GIVEN the two YAML files under `ThunderTools/PluginQualityAdvisor/rules/`
- WHEN any prompt runs
- THEN it MUST load rules at runtime from those YAML files
- AND rules MUST NOT be embedded directly inside the prompt files
- AND updating a YAML file updates validation behaviour without touching prompt logic

#### Scenario: Prompt files are registered with VS Code
- GIVEN `ThunderTools/PluginQualityAdvisor/Prompts/` containing the seven `.prompt.md` files
- WHEN `setup-prompts.py` is run
- THEN it modifies VS Code `settings.json` to add the absolute path to `PluginQualityAdvisor/Prompts`
- AND the seven slash commands (`/thunder-plugin-review`, `/thunder-interface-review`,
  `/thunder-generate-plugin`, `/thunder-plugin-rule-manager`, `/thunder-interface-rule-manager`,
  `/thunder-plugin-rule-catalog`, `/thunder-interface-rule-catalog`) become available in VS Code Copilot Chat
- AND the script is safe to run multiple times (idempotent, creates backup of settings)

---

### Requirement: Setup script modifies VS Code settings.json to register prompt location
The `setup-prompts.py` script MUST modify the user-level VS Code `settings.json` to add the absolute path to the `PluginQualityAdvisor/Prompts` folder (using forward slashes), with value `true`, under `chat.promptFilesLocations`.

#### Scenario: Resulting settings.json structure
- GIVEN VS Code `settings.json` before the script runs (may be empty `{}` or have existing entries)
- WHEN `setup-prompts.py` completes successfully
- THEN `settings.json` MUST contain the following merged entry:

```json
{
  "chat.promptFilesLocations": {
    "/full/path/to/ThunderTools/PluginQualityAdvisor/Prompts": true
  }
}
```

- AND any pre-existing keys in `settings.json` MUST be preserved unchanged

#### Scenario: settings.json is not plain JSON
- GIVEN a `settings.json` containing comments or trailing commas (allowed by VS Code, rejected by a strict JSON parser)
- WHEN the setup script runs
- THEN it MUST NOT write to `settings.json` or create a backup
- AND it MUST print the exact `chat.promptFilesLocations` entry to add by hand, and exit with a non-zero status

#### Scenario: Settings.json location per platform
- GIVEN the platform the script is running on
- THEN the script MUST locate `settings.json` at:
  - **Windows**: `%APPDATA%\Code\User\settings.json`
    (also check `%APPDATA%\Code - Insiders\User\settings.json`)
  - **macOS**: `~/Library/Application Support/Code/User/settings.json`
    (also check `~/Library/Application Support/Code - Insiders/User/settings.json`)
  - **Linux**: `~/.config/Code/User/settings.json`
    (also check `~/.config/Code - Insiders/User/settings.json`)
- AND if the file does not exist, the script MUST create it with `{}` as the starting content

#### Scenario: Script creates a timestamped backup before modifying
- GIVEN an existing `settings.json`
- WHEN the setup script runs
- THEN it MUST copy `settings.json` to `settings.json.backup.{timestamp}` before any write
- AND the backup MUST be in the same directory as `settings.json`
- AND if the backup already exists from a previous run, it MUST NOT be overwritten

#### Scenario: Script is idempotent
- GIVEN `chat.promptFilesLocations` already contains the absolute `PluginQualityAdvisor/Prompts` path with value `true`
- WHEN the setup script is run again
- THEN it MUST NOT add a duplicate entry
- AND it MUST print a message indicating the entry is already present

#### Scenario: Script prints next steps after success
- GIVEN the script completes without error
- THEN it MUST print:
  1. Confirmation that `settings.json` was updated
  2. The path to the backup file
  3. Instructions to reload the VS Code window:
     `Press Ctrl+Shift+P → "Developer: Reload Window"` (or equivalent for platform)
  4. All seven slash commands now available (review, generate, rule manager, and rule catalog commands)

---

### Requirement: thunder-plugin-rules.yaml (v3.11.0) created under PluginQualityAdvisor/rules/
The file `ThunderTools/PluginQualityAdvisor/rules/thunder-plugin-rules.yaml` MUST exist
with version `3.11.0` and contain all 92 rules numbered sequentially (rule_01 to rule_92, with
`rule_85` to `rule_92` appended after `rule_84`; `rule_85` and `rule_92` sit in Phase 7).

#### Scenario: Metadata block
- GIVEN the YAML file
- THEN it MUST contain a `metadata` block with:
  `version: "3.11.0"`, `total_rules: 92`, `total_general_rules: 52`,
  `approach: "semantic code review — understand whole plugin first, then check specifics"`,
  and a `validation_approach` block listing the 5-step workflow
  (understand whole plugin → focus on specific concern → reason in context → cite if genuinely wrong → fix)

#### Scenario: All 40 phase checkpoints present with required fields
- GIVEN each phase checkpoint entry in the YAML (under phase sections)
- THEN it MUST contain: `rule_id`, `name` (Title Case), `severity`, `phase`,
  `extraction` block (target / method / code_block),
  `bounded_query` as an object with `question` and `expected_answer` fields (NOT a plain string),
  `verification_logic` as a YAML list of numbered step strings (NOT a multiline block scalar)
  that describe SEMANTIC reasoning ("read the code and understand..."), NEVER regex/pattern,
  `violation_pattern` (single-line string), `fix_template`, and
  `citation` object with `line_format` and `rule` fields
- AND conditional rules MUST include a `conditional: true` flag and
  a `skip_condition` describing when to skip

#### Scenario: All 52 holistic rules (8 sub-phases) present with required fields
- GIVEN each General rule entry in the YAML (under `general_rules` section)
- THEN it MUST contain: `rule_id` (e.g. "rule_39"), `name` (Title Case),
  `severity`, `category: "<sub-phase>" (conventions|lifecycle_integrity|concurrency|com_safety|resource_management|jsonrpc_compliance|inter_plugin_design|code_quality_security)`,
  `review_question` (semantic question about what to verify),
  `review_method` (must state "Read the full relevant code context...
  Do not use pattern-only checks."),
  `evidence_requirement` (must state "Provide exact [File:line] citation")
- AND Holistic Rules (8 sub-phases) MUST NOT have `extraction`, `bounded_query`, or `verification_logic` fields

#### Scenario: Report output is unified — no "automated" vs "manual" split
- GIVEN any review run completing all 92 rules
- THEN the report MUST present ONE unified Issue Summary table of findings, sorted by severity
- AND there MUST NOT be separate "Part 1" / "Part 2" or "Automated" / "Manual" sections
- AND the report header MUST reflect all 92 rules via its Passed/Failed/Skipped/Exempted totals — there
  is no separate per-phase breakdown table

#### Scenario: Phase breakdown matches spec
- GIVEN the 40 checkpoints distributed across phases
- THEN the counts MUST be:
  Phase 1 (module_structure): 3 — `rule_01`, `rule_02`, `rule_03`
  Phase 2 (code_style): 10 — `rule_04`, `rule_05`, `rule_06`,
                              `rule_07`,
                              `rule_08`, `rule_09`, `rule_10`, `rule_11`, `rule_12`,
                              `rule_13`
  Phase 3 (class_registration): 3 — `rule_14`,
                                     `rule_15`, `rule_16`
  Phase 4 (lifecycle): 12 — `rule_17`, `rule_18`, `rule_19`,
                             `rule_20`, `rule_21`, `rule_22`, `rule_23`,
                             `rule_24`, `rule_25`, `rule_26`, `rule_27`,
                             `rule_28`
  Phase 5 (implementation): 3 — `rule_29`, `rule_30`, `rule_31`
  Phase 5C (oop): 2 — `rule_32`, `rule_33`
  Phase 6 (configuration): 3 — `rule_34`, `rule_35`, `rule_36`
  Phase 7 (cmake): 3 — `rule_37`, `rule_85`, `rule_92`
  Phase 8 (interfaces): 1 — `rule_38`

---

### Requirement: thunder-interface-rules.yaml (v3.2.2) created under PluginQualityAdvisor/rules/
The file `ThunderTools/PluginQualityAdvisor/rules/thunder-interface-rules.yaml` MUST exist
with version `3.2.2` and contain all 19 interface rule definitions (16 core + 3 advisory).

#### Scenario: File header present
- GIVEN the YAML file
- THEN it MUST contain a YAML front-matter header (not a metadata block) with:
  `version: 3.2.2`, `title`, `description` including the full CHANGELOG
  covering v3.2.2, v3.2.1, v3.2.0, v3.1.0, and v3.0.2

#### Scenario: All 16 core rules present with required fields
- GIVEN the `core_rules` list
- THEN it MUST contain exactly these IDs in order:
  `core_1_1`, `core_2_1`, `core_3_1`, `core_4_1`, `core_5_1`, `core_6_1`,
  `core_7_1`, `core_8_1`, `core_9_1`, `core_10_1`, `core_11_1`,
  `core_12_1`, `core_13_1`, `core_14_1`, `core_15_1`, `core_16_1`
- AND each rule MUST contain: `id`, `name`, `severity`,
  `description`, `extraction_logic`, `verification_logic`, `violation_pattern`,
  `fix_template`, `citation` (with real Thunder interface file references)

#### Scenario: All 3 advisory rules present with required fields
- GIVEN the `advisory_rules` list
- THEN it MUST contain exactly these IDs:
  `advisory_m1_1` (SRP — warning), `advisory_m2_1` (enum underlying types — warning),
  `advisory_m3_1` (no exceptions — violation)
- AND each advisory rule MUST contain the same fields as core rules

---


### Requirement: Plugin validation command with unified output
The system MUST provide a `/thunder-plugin-review <PluginName>` slash command
in VS Code Copilot Chat that validates a Thunder plugin against all 92 rules
using semantic code review, producing a single unified report.

#### Scenario: Plugin found and reviewed
- GIVEN the user types `/thunder-plugin-review Dictionary`
- WHEN the prompt runs
- THEN it locates `ThunderNanoServices/Dictionary/` automatically
- AND identifies Dictionary.h, Dictionary.cpp, Module.h, Module.cpp, CMakeLists.txt,
  Dictionary.conf.in, and any OOP implementation files
- AND executes all 92 rules in order (phase checkpoints first, then General)
- AND outputs a single unified report showing ONLY failures with exact line citations

#### Scenario: No plugin name provided
- GIVEN the user types `/thunder-plugin-review` with no argument
- WHEN the prompt runs
- THEN it asks "Which plugin would you like to review?"
- AND proceeds normally once the user supplies a name

#### Scenario: Plugin not in ThunderNanoServices
- GIVEN the user types `/thunder-plugin-review MyPlugin`
- AND `ThunderNanoServices/MyPlugin/` does not exist
- WHEN the prompt runs
- THEN it searches the workspace for a folder named `MyPlugin`
- AND if still not found, asks the user for the location

---

### Requirement: Report shows failures only in Issue Summary table
The report MUST show violations, warnings, and suggestions in the Issue Summary table.
PASS and SKIP rules MUST NOT appear as individual rows — only the header totals reflect them.

#### Scenario: All rules pass for a phase
- GIVEN Phase 1 (Module Structure) has 3 passing checkpoints
- WHEN the report is generated
- THEN Phase 1 rules do not appear in the Issue Summary table
- AND the header totals reflect the passes

#### Scenario: Rules with failures
- GIVEN Phase 4 (Lifecycle) has rule_17 failing
- WHEN the report is generated
- THEN the Issue Summary table shows a row with clickable rule link
- AND the Detailed Findings section shows: What's wrong, Code found, Fix

---

### Requirement: Output status field reflects effective severity after contextual judgment
The status of every reported finding MUST reflect the **effective** severity
after contextual judgment — not always the raw YAML severity.

#### Scenario: Status field maps from YAML severity by default
- GIVEN a checkpoint with `severity: violation` fires and the developer's approach is genuinely wrong
- THEN the output block MUST show `status: VIOLATION`
- GIVEN a checkpoint with `severity: warning` fires
- THEN the output block MUST show `status: WARNING` (or lower if context permits)
- GIVEN a checkpoint with `severity: suggestion` fires
- THEN the output block MUST show `status: SUGGESTION`

#### Scenario: Severity downgraded when developer's approach is valid in context
- GIVEN a checkpoint with `severity: violation` fires
- AND the validator reasons that the developer's actual approach is valid, safe, and achieves
  the same safety goal as the rule intends
- THEN the output block MUST show `status: SUGGESTION` (downgraded from VIOLATION)
- AND the output block MUST include a `reasoning` field that:
  1. States why the rule normally exists
  2. Describes what the developer did instead
  3. Explains why their approach is valid in this context
  4. Notes any residual risk, if any
- GIVEN the approach is acceptable but has a residual risk
- THEN the output block MUST show `status: WARNING` (downgraded from VIOLATION)

#### Scenario: Severity MUST NOT be escalated
- GIVEN a checkpoint with `severity: warning`
- THEN the output MUST NOT show `status: VIOLATION`
- GIVEN a checkpoint with `severity: suggestion`
- THEN the output MUST NOT show `status: WARNING` or `status: VIOLATION`

#### Scenario: Section heading emoji matches effective severity
- GIVEN a failing checkpoint of any severity
- THEN the heading for that issue block MUST use the corresponding emoji:
  `❌` for VIOLATION, `⚠️` for WARNING, `💡` for SUGGESTION

---

### Requirement: 92 unified rules organised across phase groups and General concerns
The prompt MUST load rule definitions from
`ThunderTools/PluginQualityAdvisor/rules/thunder-plugin-rules.yaml` at runtime.
Each rule definition includes sufficient information for semantic validation.
All 92 rules produce the same output format.

Phase breakdown: Phase 1: 3, Phase 2: 10, Phase 3: 3, Phase 4: 12, Phase 5: 3,
Phase 5C: 2, Phase 6: 3, Phase 7: 3, Phase 8: 1 = 40 phase rules + 52 holistic rules = 92 total.

---

### Requirement: All checkpoint verification MUST use semantic reasoning — no regex or text search
Every checkpoint verification step MUST be performed by reading the relevant source
code in full as a human code reviewer would and reasoning about its meaning —
NOT by running regular expressions or keyword searches against raw text.

#### Scenario: Correct semantic verification approach
- GIVEN any checkpoint that needs to detect a pattern in plugin source code
- WHEN the validator processes that checkpoint
- THEN it MUST read the complete relevant function bodies, class declarations, or file contents
- AND reason about the semantic meaning of the code (types, lifetimes, control flow, ownership)
- AND apply domain knowledge about Thunder/COM conventions to determine compliance
- AND MUST NOT use regex patterns, text searches, or string matching as the primary detection method

#### Scenario: New checkpoints added in future
- GIVEN a new checkpoint is being authored (added to the YAML or prompt)
- THEN the `extraction.method` field in the YAML MUST describe reading code as a human developer
  (e.g. "Read the full function body as a human developer — understand the context")
- AND the `verification_logic` steps MUST describe semantic reasoning steps
  (e.g. "Reason about whether the pointer is a COM interface type from its name and usage context")
- AND ANY use of "search for", "find pattern", or "match regex" language in a checkpoint's
  `extraction.method` or `verification_logic` is a spec violation and MUST be corrected to
  semantic reasoning language

#### Scenario: Verifier encounters an ambiguous case
- GIVEN a code pattern that is not immediately clear from a surface read
- WHEN the verifier applies semantic reasoning
- THEN it MUST consider: the variable's declared type, the class hierarchy, the call context,
  and the surrounding logic — not just the presence or absence of a keyword
- AND apply reasonable judgment: if the semantic intent is clear and compliant, report PASS;
  if the semantic intent is clearly non-compliant, report VIOLATION/WARNING with a citation

---

#### Scenario: Phase 1 - Module Structure (3 checkpoints)
- GIVEN Module.cpp of a Thunder plugin
- WHEN checkpoint rule_01 runs (suggestion)
- THEN it checks MODULE_NAME in Module.h starts with `Plugin_` prefix
- WHEN checkpoint rule_02 runs (violation)
- THEN it checks Module.cpp contains `MODULE_NAME_DECLARATION(BUILD_REFERENCE)`
- WHEN checkpoint rule_03 runs (warning)
- THEN it checks Module.h uses `#pragma once` instead of a legacy `#ifndef/#define/#endif` guard

#### Scenario: Phase 2 - Code Style (10 checkpoints)
- GIVEN plugin .cpp and .h files
- WHEN checkpoint rule_04 runs (violation)
- THEN it flags any parameter annotated `VARIABLE_IS_NOT_USED` that is actually used in the function body;
  the validator MUST read each function in its entirety (signature + body) and reason semantically
  about whether the parameter is used — NOT by regex or text search, but by understanding the code
  as a human reviewer would; covers all annotation forms (inline in signature, macro call in body, etc.)
- WHEN checkpoint rule_05 runs (violation)
- THEN it flags any function that conditionally sets an error code but then
  unconditionally overwrites it with ERROR_NONE/SUCCESS
- WHEN checkpoint rule_06 runs (warning)
- THEN it flags any use of `NULL` as a null pointer literal (must be `nullptr`);
  the validator MUST read each function body and variable declaration as a human reviewer,
  reasoning about the semantic meaning of each null expression — NOT by regex search;
  NULL inside string literals and comments MUST be excluded by context understanding
- WHEN checkpoint rule_07 runs (violation)
- THEN it flags any `delete` or `delete[]` used on a COM interface pointer type;
  the validator MUST read each function body and reason about the type of the deleted pointer
  from context (declarations, naming, class hierarchy) — NOT by pattern matching
- WHEN checkpoint rule_08 runs (violation)
- THEN it flags every `->Release()` on a member variable not immediately followed by `= nullptr`;
  the validator MUST read each function in full and reason about what follows each Release call,
  and whether the pointer is a member variable with lifetime beyond the current scope
- WHEN checkpoint rule_09 runs (violation, conditional)
- THEN it flags any `QueryInterfaceByCallsign()` result stored as a raw member variable, or used
  without a `nullptr` check; the validator MUST read function bodies and class declarations and
  reason about the result's lifetime — transient local use (acquired, null-checked, used, released in
  same scope) and storage via `PluginSmartInterfaceType` are acceptable; each offending call site is
  its own rule_09 finding
- SKIP if no `QueryInterfaceByCallsign` calls found
- WHEN checkpoint rule_10 runs (violation)
- THEN it flags any COM interface pointer (`I*` type) wrapped in `shared_ptr` or `unique_ptr`;
  the validator MUST read class member declarations and reason about types from context
- WHEN checkpoint rule_11 runs (violation)
- THEN it flags any use of `SmartLinkType`; the validator MUST read class declarations
  and reason about member types — use a direct COMRPC interface instead
- WHEN checkpoint rule_12 runs (violation)
- THEN it flags any `delete this` in plugin code; the validator MUST read function bodies
  and reason about ownership — plugin lifetime is owned by the framework
- WHEN checkpoint rule_13 runs (violation)
- THEN it flags any `throw` statement in executable plugin code; the validator MUST read
  function bodies as a human reviewer and reason about error-handling patterns —
  exclude `throw` inside string literals and comments by context understanding

#### Scenario: Phase 3 - Class Registration (3 checkpoints)
- GIVEN the main plugin class (the one implementing PluginHost::IPlugin)
- WHEN checkpoint rule_14 runs (warning)
- THEN it checks all 4 special members are deleted in the MAIN class only
  (copy ctor, copy assign, move ctor, move assign) — internal helper classes excluded
- WHEN checkpoint rule_15 runs (violation)
- THEN it checks `Plugin::Metadata<PluginName>` exists exactly once in the main plugin `.cpp`
  AND that same file does NOT also contain `SERVICE_REGISTRATION` for the same class (the two mechanisms are mutually exclusive per file)
  AND `SERVICE_REGISTRATION(...)` is present in `ImplementationClass.cpp` if OOP
  AND all subdirectories (e.g. `legacy/`, `adapters/`) are scanned for `.cpp` files that register separate Thunder plugins — each such file is checked independently, and any file containing both `Plugin::Metadata` AND `SERVICE_REGISTRATION` for the same plugin class is a violation
- WHEN checkpoint rule_16 runs (violation, conditional)
- IF the plugin registers JSON-RPC handlers (`Register(` calls in Initialize())
- THEN it checks the class inherits `PluginHost::JSONRPC`
- SKIP if no JSON-RPC handler registrations found

#### Scenario: Phase 4 - Lifecycle (12 checkpoints, some conditional)
- GIVEN Initialize() and Deinitialize() method bodies
- WHEN checkpoint rule_17 runs (violation, conditional)
- IF `IShell* _service` member exists: checks AddRef() called after assignment in Initialize
- IF no stored IShell pointer: SKIP
- WHEN checkpoint rule_18 runs (violation, conditional)
- IF `IShell* _service` stored: checks `_service->Release()` and `_service = nullptr`
  in Deinitialize
- WHEN checkpoint rule_19 runs (violation)
- THEN it checks the plugin `.cpp` implements `string Information() const`
- WHEN checkpoint rule_20 runs (violation, conditional)
- IF `service->Root<T>()` called in Initialize: checks return value is tested for nullptr
- SKIP if no Root<T>() calls
- WHEN checkpoint rule_21 runs (violation, conditional)
- IF `service->Root<T>()` result stored as member: checks it is Released and set to nullptr in Deinitialize
- SKIP if no Root<T>() calls
- WHEN checkpoint rule_22 runs (violation, conditional)
- IF observer container (`_observers`, `_sinks`) exists: checks Release loop + `.clear()` in Deinitialize
- IF no container: SKIP
- WHEN checkpoint rule_23 runs (violation, conditional)
- IF `service->SubSystems()` stored as member: checks it is Released in Deinitialize
- SKIP if SubSystems() not stored as member
- WHEN checkpoint rule_24 runs (violation)
- THEN it checks the plugin constructor body is empty (no logic, no calls) —
  all initialisation must be in `Initialize()`; exception: `SYSLOG`/`TRACE` lifecycle tracing calls are harmless and must NOT be flagged;
  JSON-RPC method registration in the constructor (`Register<>()`, `Property<>()`, `JXxx::Register(*this, ...)`,
  `registerMethod()`) IS flagged, because the methods become callable before `Initialize()` has run
  (also reported by rule_29)
- WHEN checkpoint rule_25 runs (violation, conditional)
- IF `service->Register(observer)` called in Initialize: checks matching `service->Unregister(observer)` in Deinitialize
- SKIP if no service->Register() calls
- WHEN checkpoint rule_26 runs (violation)
- THEN it checks every failure return in Initialize() returns a non-empty diagnostic string
  (the success return MUST be `return string();` or `return EMPTY_STRING;`)
- WHEN checkpoint rule_27 runs (violation)
- THEN it checks Initialize() does NOT manually call `Deinitialize()` on failure paths;
  ADDITIONALLY it checks that on failure paths, framework member pointers (e.g. `_service`)
  that were assigned BEFORE the failing step are NOT set to `nullptr` — Thunder does not call
  `Deinitialize()` after a failed `Initialize()`, so nulling them is redundant and breaks
  `Deinitialize()`'s `ASSERT(_service == service)` if ever reached;
  exception: it IS correct to `Release()` and null pointers acquired AT the failing step
  (e.g. undoing a `Root()` or `QueryInterface()` result)
- WHEN checkpoint rule_28 runs (violation)
- THEN it checks the main plugin class destructor contains no logic that depends on the plugin
  lifecycle — no `Release()` on COM interfaces acquired in `Initialize()`, no `Unregister()` calls,
  no `service->*` interactions; that cleanup must be in `Deinitialize()`;
  general C++ cleanup that does not depend on framework or lifecycle state is acceptable;
  `SYSLOG`/`TRACE` lifecycle tracing calls are harmless and must NOT be flagged
#### Scenario: Phase 5 - Implementation (3 checkpoints, mostly conditional)
- GIVEN plugin implementation files
- WHEN checkpoint rule_29 runs (violation, conditional)
- IF any JSON-RPC handler is registered in the constructor (`Register<>()`, `Property<>()`,
  `Exchange::J*::Register`, `registerMethod()`): VIOLATION — methods are callable before `Initialize()`;
  registration must move into `Initialize()` (reference: ThunderNanoServices `Cobalt/Cobalt.cpp`); also reported by rule_24
- IF handlers are registered in Initialize: checks matching `Unregister` / `Exchange::J*::Unregister` in Deinitialize
  (unregistration only in the destructor does not count)
- SKIP if the plugin registers no JSON-RPC handlers anywhere
- WHEN checkpoint rule_30 runs (violation, conditional)
- SKIP if the plugin is a **publisher** — i.e. it only exposes `Register(INotification* sink)` /
  `Unregister()` methods and stores incoming external `INotification*` pointers in an ObserverMap.
  That pattern means callers register with the plugin, NOT that the plugin subscribes to anything.
- ONLY CHECK if the plugin is a **subscriber** — i.e. it defines its OWN inner class
  (e.g. `class NetworkNotification : public Exchange::INetwork::INotification`) to listen
  to an external service. That inner class member MUST be `Core::SinkType<ClassName>`,
  NOT a raw pointer (`ClassName* _member`)
- IF any `Core::SinkType<>` subscriber class found: checks each class implements `void Unavailable()`;
  the validator MUST read the full class declaration and reason about whether the method exists —
  NOT by searching for the string "Unavailable"
- SKIP if no Core::SinkType<> subscriber classes in plugin
- WHEN checkpoint rule_31 runs (violation)
- THEN it checks for hardcoded absolute paths; the validator MUST read function bodies and
  reason about how paths are constructed from context — NOT by searching for path substrings
#### Scenario: Phase 8 - COM Interface Rules (1 checkpoint)
- GIVEN interface struct definitions in the plugin
- WHEN checkpoint rule_38 runs (violation)
- THEN it checks that action/non-getter virtual methods on COM interfaces return `Core::hresult`
- NOTE: The "no delete on COM interface pointers" rule is enforced in Phase 2
  as checkpoint `rule_07` (applies to all .cpp files, not only interface structs)

#### Scenario: Phase 5C - Out-of-Process (2 checkpoints, conditional)
- GIVEN Deinitialize() and IRemoteConnection::INotification callbacks of an OOP plugin
- IF plugin is in-process: SKIP the entire phase
- WHEN checkpoint rule_32 runs
- THEN it checks `service->RemoteConnection()` and `connection->Terminate()` and
  `connection->Release()` all present in Deinitialize()
- WHEN checkpoint rule_33 runs (violation, conditional)
- THEN it checks that the very first action in every `Activated()` and `Deactivated()` callback is
  a guard checking `connection->Id() == _connectionId`
- SKIP if plugin has no IRemoteConnection::INotification implementation

- WHEN checkpoint rule_34 runs (violation, conditional)
  note that `autostart` is not the same as `startmode`;
  exception: for pre-Thunder 5.0 plugins (`namespace WPEFramework`), if `autostart` is present and `startmode` is absent, downgrade to `suggestion` (autostart is the valid legacy equivalent);
  for Thunder 5.0+ plugins (`namespace Thunder`), `startmode` is mandatory regardless of `autostart`
- WHEN checkpoint rule_35 runs (violation, conditional)
- IF `service->ConfigLine()` is called in Initialize(): checks that a typed
  `Config : public Core::JSON::Container` struct exists and its `FromString()` is called
- SKIP if plugin does not call `service->ConfigLine()`
- WHEN checkpoint rule_36 runs (violation)
- THEN it checks for hardcoded numeric tuning parameters (timeouts, retry counts, buffer sizes)
  as inline literals; the validator MUST read Initialize() in full and reason about the semantic
  meaning of each numeric value in context — NOT by searching for number patterns;
  apply judgment: protocol constants (e.g. port 80) are acceptable, deployment tuning values are not

#### Scenario: Phase 7 - CMake (3 checkpoints)
- GIVEN CMakeLists.txt
- WHEN checkpoint rule_37 runs
- THEN it checks `CXX_STANDARD` is set to `${CXX_STD}` (Thunder variable), not a literal like `11` or `14`;
  the validator MUST read CMakeLists.txt in full and reason about each target's property settings
- WHEN checkpoint rule_85 runs (violation, conditional)
- IF the plugin includes a generated JSON-RPC header (`interfaces/json/J*.h`, `interfaces/json/JsonData_*.h`,
  `qa_interfaces/json/*`, or `example_interfaces/json/*`): checks CMakeLists.txt calls
  `find_package(${NAMESPACE}Definitions REQUIRED)` and links
  `${NAMESPACE}Definitions::${NAMESPACE}Definitions` to the plugin target (a `WPEFrameworkDefinitions`
  compatibility shim providing the same target is also acceptable)
- SKIP if the plugin includes no generated JSON-RPC header
- WHEN checkpoint rule_92 runs (violation, conditional)
- THEN for every Thunder header the plugin includes it checks that the providing library reaches the target
  that compiles the file: `core/`, `com/`, `messaging/`, `plugins/` and legacy `tracing/` come with
  `${NAMESPACE}Plugins`; `websocket/`, `cryptalgo/`, `localtracer/`, `privilegedrequest/`, `processcontainers/`,
  `bluetooth/`, `definitions/` and ThunderClientLibraries headers need their own library linked
- AND a package that is `find_package`d but never linked, or linked only in another `if()` branch, is a VIOLATION;
  a header that is included but unused is reported with the fix "remove the include"
- SKIP if the plugin includes only headers provided by `${NAMESPACE}Plugins`, header-only `interfaces/I*.h`,
  or generated JSON-RPC headers (those are rule_85)
---
---

### Requirement: 52 holistic rules (8 sub-phases) loaded from YAML and reported in unified output
After the 40 phase checkpoints, the validator MUST also run the 52 holistic rules (8 sub-phases)
loaded from the `general_rules` section of `thunder-plugin-rules.yaml`.
All rules produce the same output format — there is no separate section for these rules.

#### Scenario: Holistic Rules (8 sub-phases) integrated into unified output
- GIVEN the phase checkpoint evaluation is complete
- WHEN the validator runs the 52 holistic rules (8 sub-phases)
- THEN any failures appear in the same Issue Summary table as phase checkpoint failures
- AND holistic-rule PASS/FAIL/SKIP/EXEMPT outcomes are reflected in the same header totals as phase
  checkpoints — there is no separate "Holistic Rules" row, since there is no per-phase table at all
- AND there is NO separate "Part 2" or "Manual Review" heading in the output
  `rule_id`, `rule` (name), `status` (PASS/FAIL/SUGGEST), `severity`,
  `extracted_code` (with [File:line] prefix where applicable), `violation_line`,
  `citation`, `fix`, `reasoning`
- AND PASS rules are NOT listed individually — they appear only as counts in the summary table
- Holistic Rules (rule_39–rule_84, plus rule_86 to rule_91) are, as defined in the `general_rules` section of the YAML
  (rule ID, name, severity, category):
  - `rule_39` #pragma once (suggestion, conventions)
  - `rule_40` Apache 2.0 Copyright Header (suggestion, conventions)
  - `rule_41` Reverse-Order Cleanup (violation, lifecycle_integrity)
  - `rule_42` Observer Locking (violation, concurrency)
  - `rule_43` AddRef/Release Balance (violation, com_safety)
  - `rule_44` CMake NAMESPACE Variable (suggestion, conventions)
  - `rule_45` Handlers Must Not Block (violation, concurrency)
  - `rule_46` No Activate/Deactivate from Handlers (violation, concurrency)
  - `rule_47` Shared State Protected by CriticalSection (violation, concurrency)
  - `rule_48` No Lock Held During Framework Callbacks (suggestion, concurrency)
  - `rule_49` Worker Jobs Safe After Deinitialize (warning, concurrency)
  - `rule_50` File Descriptors / Sockets Wrapped in RAII (violation, resource_management)
  - `rule_51` Config Errors Return Non-Empty from Initialize (violation, lifecycle_integrity)
  - `rule_52` interface->Register/Unregister Pairing (violation, jsonrpc_compliance)
  - `rule_53` Handler Registration Order in Initialize/Deinitialize (violation, jsonrpc_compliance)
  - `rule_54` Use Core::ERROR_* for Handler Failure Codes (violation, jsonrpc_compliance)
  - `rule_55` Event Constants and Typed JSON Payloads (warning, jsonrpc_compliance)
  - `rule_56` COM Reference Counting Correctness (violation, com_safety)
  - `rule_57` No Hard Inter-Plugin Dependencies (warning, inter_plugin_design)
  - `rule_58` JSON-RPC Handlers Are Re-entrant Safe (violation, concurrency)
  - `rule_59` IPlugin::INotification Callbacks Must Not Block (violation, concurrency)
  - `rule_60` Lock Scope Minimized (suggestion, concurrency)
  - `rule_61` Plugin Threads Joined in Deinitialize (violation, concurrency)
  - `rule_62` Deinitialize Pointer Safety (violation, lifecycle_integrity)
  - `rule_63` hresult Return Values Checked (violation, com_safety)
  - `rule_64` ASSERT Only for Programmer Invariants (warning, code_quality_security)
  - `rule_65` Security: Logging, Shell, Path, and Error Exposure (violation, code_quality_security)
  - `rule_66` Config Completeness and Resource Cleanup (warning, code_quality_security)
  - `rule_67` Observer Classes Private and Nested (suggestion, conventions)
  - `rule_68` No Deprecated JSON-RPC APIs (violation, jsonrpc_compliance)
  - `rule_69` INTERFACE_MAP Mandatory (violation, conventions)
  - `rule_70` Logging Uses Thunder TRACE Only (No printf) (warning, code_quality_security)
  - `rule_71` No ILocalDispatcher Usage (violation, inter_plugin_design)
  - `rule_72` No AddRef/Release/QueryInterface Override (violation, com_safety)
  - `rule_73` Use PluginSmartInterfaceType for Persistent COMRPC Proxies (warning, inter_plugin_design)
  - `rule_74` Prefer WorkerPool for Background Tasks (warning, concurrency)
  - `rule_75` No COMRPC Call Inside COMRPC Notification (warning, concurrency)
  - `rule_76` No IController::Persist Calls (warning, inter_plugin_design)
  - `rule_77` No Direct curl / libcurl Usage (warning, code_quality_security)
  - `rule_78` No Process Spawning from Plugins (violation, code_quality_security)
  - `rule_79` No Hardcoded Plugin Callsigns (warning, inter_plugin_design)
  - `rule_80` Use ProxyType for COM Interface Parameters (warning, com_safety)
  - `rule_81` Use Core::GetEnvironment / SetEnvironment (violation, code_quality_security)
  - `rule_82` No sleep() in Plugin Code (warning, concurrency)
  - `rule_83` No Heavy Work in Initialize() (violation, lifecycle_integrity)
  - `rule_84` No Override of JSONRPC Dispatch Methods (warning, jsonrpc_compliance)
  - `rule_86` No RPC Client Loopback to Thunder for Inter-Plugin Access (violation, inter_plugin_design)
  - `rule_87` Use Subsystems Instead of a Provider Plugin for Availability (suggestion, inter_plugin_design)
  - `rule_88` No Acquired-but-Unused COM Interfaces (warning, com_safety)
  - `rule_89` Mutex Unlocked Only by the Locking Thread (violation, concurrency)
  - `rule_90` Single Root() Per Plugin With Complete OOP Handling (warning, inter_plugin_design)
  - `rule_91` No Activating Other Plugins From Plugin Code (violation, inter_plugin_design)

#### Scenario: rule_86 - RPC client loopback to Thunder
- GIVEN plugin code (no `main()` of its own) that creates an `RPC::CommunicatorClient`, `JSONRPC::LinkType`,
  or `JSONRPC::SmartLinkType` pointing back to its own Thunder instance to reach another plugin's interface
- WHEN rule_86 runs (violation)
- THEN it reports a VIOLATION citing the line that creates the link and the line that uses the other
  plugin's interface through it, and the fix recommends `QueryInterfaceByCallsign` (get, check, use,
  release) for transient use or `PluginSmartInterfaceType` for a persistent dependency
- AND standalone programs with their own `main()`, links to a different (non-Thunder) server, and
  server-side `RPC::Communicator` listeners are NOT flagged
- AND if the code does not show whether the link's address resolves to Thunder, the finding is
  reported downgraded to WARNING rather than dropped

#### Scenario: rule_87 - Subsystems instead of a provider plugin for availability
- GIVEN plugin code that reaches a specific provider plugin (interface, JSON-RPC link, event subscription,
  or activation check on its callsign) and uses it only to learn that a milestone is available
  (e.g. `isConnectedToInternet` + `onInternetStatusChange` on `org.rdk.Network`)
- WHEN rule_87 runs (suggestion)
- THEN it reports a SUGGESTION citing the line that reaches the provider and the lines that use it, and the
  fix recommends a subsystem precondition (`Metadata<>` Preconditions or config `precondition`), a
  Termination, or `service->SubSystems()->IsActive()` / `Get<I...>()` followed by `Release()`
- AND for RDK connectivity it recommends `INTERNET` (set by NetworkManager), not `NETWORK`, and notes that
  NetworkManager never sets `NOT_INTERNET`, so loss detection still needs the provider's event
- AND plugins that use the provider's real functionality (interface details, IP settings, Wi-Fi control)
  and the provider plugin itself are NOT flagged
- AND a plugin that calls `ISubSystem::Set(X)` without X in its `Metadata<>` Controls is also reported

#### Scenario: rule_88 - Acquired-but-unused COM interfaces
- GIVEN a plugin that stores a COM interface (`QueryInterface<T>()`, `QueryInterfaceByCallsign<T>()`,
  `Root<T>()`, `Acquire<T>()`) and whose only other uses of it are a nullptr check and `Release()`
- WHEN rule_88 runs (warning)
- THEN it reports a WARNING citing the acquisition and `Release()` lines, and the fix says to remove it,
  or — if it is a keep-alive for an object that was destroyed too early — to fix the AddRef/Release imbalance
- AND a `QueryInterface<T>()` on an object whose class is in the reviewed code but has no T in its interface
  map (e.g. `QueryInterface<PluginHost::IPlugin>()` on a `Root<>()` implementation) is reported as dead code
- AND interfaces that are used (calls, Register, passed on, aggregated), documented lifetime holders,
  `PluginSmartInterfaceType` members, and the plugin's own `IShell*` are NOT flagged

#### Scenario: rule_89 - Mutex unlocked only by the locking thread
- GIVEN a plugin that locks a mutex (`std::mutex`, `pthread_mutex_t`, `Core::CriticalSection`, ...) and places the
  matching unlock in code that can run on another thread (completion handler, timer, WorkerPool job, notification),
  or keeps the lock after the locking function returns for someone else to release
- WHEN rule_89 runs (violation)
- THEN it reports a VIOLATION citing the mutex, the lock line, the unlock line, and the code showing the other thread,
  and the fix recommends `Core::BinairySemaphore` (reference: ThunderNanoServices `Snapshot/Snapshot.cpp`) or
  `std::binary_semaphore`, a flag + condition variable, or restructuring to scoped locking
- AND it is reported even when the current parameters make the handler run on the locking thread (e.g. timeout 0),
  if the handler is written or documented to also run on another thread
- AND a comment claiming `std::mutex` may be unlocked from another thread (unlike `CriticalSection`) is called out as incorrect
- AND scoped locking on one thread, and semaphores / events / condition variables, are NOT flagged

#### Scenario: rule_90 - Single Root() per plugin with complete OOP handling
- GIVEN a plugin that calls `service->Root<>()` more than once in one activation, or several times into the same
  connection-id variable, or uses `Root<>()` without a registered `RPC::IRemoteConnection::INotification`
- WHEN rule_90 runs (warning), even if the plugin's config is in-process today
- THEN it reports a WARNING citing every `Root<>()` call and its connection-id variable, the notification / `Register()`
  status, the `Deinitialize()` termination lines, and the current root mode
- AND the fix recommends one `Root<>()` plus `QueryInterface<>()` for the other interfaces (reference: ThunderNanoServices
  `Cobalt/Cobalt.cpp`), a registered `IRemoteConnection::INotification` that checks the one connection id, termination
  of the connection in `Deinitialize()`, or splitting into separate plugins
- AND a single `Root<>()` with complete handling, and `Root<>()` calls on mutually exclusive code paths, are NOT flagged

#### Scenario: rule_91 - No activating other plugins from plugin code
- GIVEN plugin code that starts another plugin — `QueryInterfaceByCallsign<PluginHost::IShell>(callsign)->Activate(...)`,
  `IController::ILifeTime::Activate`, the Controller JSON-RPC `activate` method, or a helper such as `Utils::activatePlugin()`
- WHEN rule_91 runs (violation)
- THEN it reports a VIOLATION citing the activation call (and the helper call site), the target callsign, the function the
  path starts from, and whether the caller waits without a timeout, and the fix recommends configuration (autostart /
  startuporder) plus waiting via a precondition, `IPlugin::INotification`, or `PluginSmartInterfaceType`
- AND a plugin whose primary purpose is managing other plugins' lifecycle on explicit request (e.g. ThunderNanoServices
  SwitchBoard, Commander, DIALServer) is reported downgraded to WARNING — but as VIOLATION if it activates from
  `Initialize()` or waits without a timeout
- AND reading another plugin's state or properties, the plugin (de)activating itself, the Controller itself, standalone
  programs, and a JSON-RPC method the plugin registers under the name "activate" are NOT flagged

#### Scenario: rule_70 - Logging uses Thunder TRACE only
- GIVEN plugin code that logs through anything other than `TRACE`, `TRACE_GLOBAL`, `TRACE_DURATION` or `TRACE_L1`–`TRACE_L5`
  — e.g. direct `printf`/`fprintf(stderr)`/`std::cout`, `SYSLOG`, the RDK `LOGINFO`/`LOGERR`/`LOGWARN` macros, a plugin
  logger family such as `NMLOG_*`, `syslog()`, `RDK_LOG`, or GLib `g_message`
- WHEN rule_70 runs (warning)
- THEN it reports one WARNING per logging mechanism, citing the macro definition (if any), up to 5 call sites and the total
  count, and the `TRACE` replacement with the matching `Trace::` category (or the one-line change to a shared helper macro)
- AND all direct console output (`printf`, `vprintf`, `fprintf` to stdout/stderr, `vfprintf`, `std::cout`, `std::cerr`) is
  reported as ONE mechanism
- AND a helper macro that expands only to `TRACE`, formatting into a buffer (`sprintf`, `snprintf`, `std::ostringstream`),
  `fprintf` to a data file, standalone programs, test/mock code and vendored third-party sources are NOT flagged
---
---

### Requirement: Findings reported in a severity-sorted Issue Summary with exact line numbers
Every failing, non-exempt rule MUST be reported as one row in the Issue Summary table and one
matching Detailed Findings section, as defined in `thunder-plugin-review.prompt.md` (Report Template)
and `specs/reports/spec.md`. Findings are sorted by severity — VIOLATIONs, then WARNINGs, then
SUGGESTIONs — and numbered only after sorting, so the Issue No., the `#issue-N` anchor, the Rule-column
link, and the `### Issue N` heading always carry the same N.

Issue Summary columns: `Issue No. | Status | Rule | File | Line | Issue`.

Each Detailed Findings section contains: the rule ID and name, effective status, file and line,
**What's wrong** (plain English), **Code found** (actual code with a `// File:line` comment),
**Fix** (corrected code), a **Note** explaining any JUDGE-step downgrade, and a back-link to the
Issue Summary.

#### Scenario: Findings across several files
- GIVEN a plugin review that finds issues in Dictionary.cpp, Dictionary.h, and CMakeLists.txt
- WHEN the report is generated
- THEN every finding appears as one Issue Summary row whose File and Line columns give its exact location
- AND rows are ordered by severity, not by file
- AND files with no failures do not appear anywhere in the report

#### Scenario: Lifecycle violation output
- GIVEN checkpoint rule_17 (IShell AddRef in Initialize) fails in Dictionary.cpp at line 45
- WHEN the report is generated
- THEN the Issue Summary row reads `❌ VIOLATION | [rule_17 - IShell AddRef in Initialize](#issue-N) | Dictionary.cpp | 45 | ...`
  (using the actual plugin file name, never a `{PluginName}` placeholder)
- AND its Detailed Findings section shows the code found with a `// Dictionary.cpp:45` comment and the fix
---
---

### Requirement: PASS and SKIP totals appear only in the report header
The report MUST NOT list individual PASS or SKIP checkpoints anywhere. Their counts appear only as
the aggregate `Passed`/`Skipped` numbers in the single report header line, alongside `Total Rules`,
`Failed`, and `Exempted`. There is no separate per-phase breakdown table — a phase-by-phase PASS/FAIL/
SKIP/EXEMPT table was considered during design and explicitly not implemented, since the header totals
plus the Issue Summary and Detailed Findings already give the developer everything needed to act, without an
additional table to scan past.

#### Scenario: Header totals are the only summary-level counts
- GIVEN a completed review
- THEN the report header MUST read in the form
  `Total Rules: 92 | Passed: N | Failed: N | Skipped: N | Exempted: N`
- AND `Passed + Failed + Skipped + Exempted` MUST equal 92
- AND no other section of the report MAY restate these counts broken down by phase