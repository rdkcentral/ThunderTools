# Tasks: Thunder Plugin QA System

## Phase 1: YAML rule definitions

- [x] 1.1 Create `ThunderTools/PluginQualityAdvisor/rules/thunder-plugin-rules.yaml` (v3.11.0)
      - metadata block: version, description, approach,
        total_rules: 92, total_phase_checkpoints: 40, total_general_rules: 52,
        organization: "Phase1:3, Phase2:10, Phase3:3, Phase4:12, Phase5:3, Phase5C:2, Phase6:3, Phase7:3, Phase8:1"
      - validation_approach block: principles list + 5-step workflow (including
        Step 3b JUDGE: contextual judgment — if developer's approach technically
        violates a rule but is valid and reasonable in context, downgrade severity
        (violation→suggestion or →warning) and populate reasoning field)
      - CRITICAL: ALL rules (both automated and manual) use SEMANTIC code review.
        Never pattern-match. Always read the full relevant code context (control flow,
        ownership, lifecycle, threading) before deciding PASS/FAIL.

      YAML STRUCTURE — PHASE RULES (40 rules: rule_01 to rule_38, plus rule_85 and rule_92 in Phase 7):
        - rule_id, name (Title Case), severity, phase
        - extraction: { target, method, code_block }
        - bounded_query: { question: "...", expected_answer: "Yes" }  ← MUST be object, NOT plain string
        - verification_logic: YAML list of strings (- "1. ...", - "2. ..."), NOT multiline block
          MUST describe semantic reasoning ("read the code and understand..."), NEVER regex/pattern
        - violation_pattern: single-line string
        - fix_template: multiline block showing WRONG + Correct pattern
        - conditional: true/false
        - skip_condition: string or null
        - citation: { line_format: "[PluginName.cpp:LINE] ...", rule: "thunder-plugin-rules.yaml / {id}" }

      YAML STRUCTURE — HOLISTIC RULES (semantic review, 52 rules: rule_39 to rule_84, plus rule_86 to rule_91):
        - rule_id (e.g. "rule_39"), name (Title Case), severity, category: "<sub-phase>" (conventions|lifecycle_integrity|concurrency|com_safety|resource_management|jsonrpc_compliance|inter_plugin_design|code_quality_security)
        - review_question: semantic question describing what to verify
        - review_method: "Read the full relevant code context (control flow, ownership,
          lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST.
          Do not use pattern-only checks."
        - evidence_requirement: "Provide exact [File:line] citation for any failure."
        NOTE: Manual rules require holistic code understanding — they cannot be reduced
        to a single block check. They require understanding the full plugin architecture — concurrency,
        security, and General concerns that span multiple code paths.

      - phase_1_checkpoints (3):
        rule_01 (suggestion): "MODULE_NAME Plugin_ Prefix" — checks #define MODULE_NAME in Module.h starts with Plugin_
        rule_02 (violation): "MODULE_NAME_DECLARATION" — MODULE_NAME_DECLARATION(BUILD_REFERENCE) present in Module.cpp
        rule_03 (warning): "Module.h Uses #pragma once" — not legacy #ifndef guard
      - phase_2_checkpoints (10):
        rule_04 (violation): "VARIABLE_IS_NOT_USED Accuracy" — wraps only genuinely unused params
        rule_05 (violation): "Error Code Preservation" — conditional error not unconditionally overwritten
        rule_06 (warning): "NULL vs nullptr" — nullptr used not NULL
        rule_07 (violation): "No delete on COM Interface Pointers" — use Release()
        rule_08 (violation): "nullptr After Release" — nullptr assigned immediately after Release()
        rule_09 (violation conditional): "No QueryInterfaceByCallsign as Member" (raw member storage or missing nullptr check) — transient use only
        rule_10 (violation): "No Smart Pointers on COM Objects" — no shared_ptr/unique_ptr on COM
        rule_11 (violation): "No SmartLinkType for COMRPC Plugins" — deprecated mechanism
        rule_12 (violation): "No delete on Plugin Object" — no delete this
        rule_13 (violation): "No throw Keyword in Plugin Code" — no exceptions across COM
      - phase_3_checkpoints (3):
        rule_14 (warning): "Special Members Deleted (Main Class)" — all 4 deleted, main class only
        rule_15 (violation): "Plugin Metadata Registration" — Plugin::Metadata<PluginName> in .cpp
        rule_16 (violation conditional): "JSONRPC Inheritance When Used" — when JSON-RPC handlers registered
      - phase_4_checkpoints (12):
        rule_17 (violation conditional): "IShell AddRef in Initialize"
        rule_18 (violation conditional): "IShell Release in Deinitialize"
        rule_19 (violation): "Information() Method" — string Information() const implemented
        rule_20 (violation conditional): "Root<T>() nullptr Check"
        rule_21 (violation conditional): "Root<T>() Release in Deinitialize"
        rule_22 (violation conditional): "Observer Cleanup in Deinitialize"
        rule_23 (violation conditional): "SubSystems() Release in Deinitialize"
        rule_24 (violation): "Constructor Must Be Empty"
        rule_25 (violation conditional): "service->Register/Unregister Pairing"
        rule_26 (violation): "Initialize Returns Error String on Failure"
        rule_27 (violation): "No Manual Deinitialize() in Initialize"
        rule_28 (violation): "No Plugin Lifecycle Dependencies in Destructor"
      - phase_5_checkpoints (3):
        rule_29 (violation conditional): "JSON-RPC Register/Unregister Pairing"
        rule_30 (violation conditional): "SinkType Pattern for Subscribers"
        rule_31 (violation): "No Hardcoded Paths"
      - phase_5C_checkpoints (2):
        rule_32 (violation conditional): OOP connection termination in Deinitialize
        rule_33 (violation conditional): connectionId checked first in IRemoteConnection callbacks
      - phase_6_checkpoints (3):
        rule_34 (violation conditional): startmode declaration
        rule_35 (violation conditional): Config Core::JSON::Container
        rule_36 (suggestion): no hardcoded numeric tuning params
      - phase_7_checkpoints (3):
        rule_37 (violation conditional): CXX_STANDARD uses ${CXX_STD}
        rule_85 (violation): Generated JSON-RPC headers require the Definitions library linked
        rule_92 (violation conditional): every included Thunder header has its library linked
      - phase_8_checkpoints (1): rule_38 (violation): "COM Methods Return Core::hresult"

      Holistic Rules (8 sub-phases) (52, all in general_rules section):
        rule_39 (suggestion, conventions): "#pragma once"
        rule_40 (suggestion, conventions): "Apache 2.0 Copyright Header"
        rule_41 (violation, lifecycle_integrity): "Reverse-Order Cleanup"
        rule_42 (violation, concurrency): "Observer Locking"
        rule_43 (violation, com_safety): "AddRef/Release Balance"
        rule_44 (suggestion, conventions): "CMake NAMESPACE Variable"
        rule_45 (violation, concurrency): "Handlers Must Not Block"
        rule_46 (violation, concurrency): "No Activate/Deactivate from Handlers"
        rule_47 (violation, concurrency): "Shared State Protected by CriticalSection"
        rule_48 (suggestion, concurrency): "No Lock Held During Framework Callbacks"
        rule_49 (warning, concurrency): "Worker Jobs Safe After Deinitialize"
        rule_50 (violation, resource_management): "File Descriptors / Sockets Wrapped in RAII"
        rule_51 (violation, lifecycle_integrity): "Config Errors Return Non-Empty from Initialize"
        rule_52 (violation, jsonrpc_compliance): "interface->Register/Unregister Pairing"
        rule_53 (violation, jsonrpc_compliance): "Handler Registration Order in Initialize/Deinitialize"
        rule_54 (violation, jsonrpc_compliance): "Use Core::ERROR_* for Handler Failure Codes"
        rule_55 (warning, jsonrpc_compliance): "Event Constants and Typed JSON Payloads"
        rule_56 (violation, com_safety): "COM Reference Counting Correctness"
        rule_57 (warning, inter_plugin_design): "No Hard Inter-Plugin Dependencies"
        rule_58 (violation, concurrency): "JSON-RPC Handlers Are Re-entrant Safe"
        rule_59 (violation, concurrency): "IPlugin::INotification Callbacks Must Not Block"
        rule_60 (suggestion, concurrency): "Lock Scope Minimized"
        rule_61 (violation, concurrency): "Plugin Threads Joined in Deinitialize"
        rule_62 (violation, lifecycle_integrity): "Deinitialize Pointer Safety"
        rule_63 (violation, com_safety): "hresult Return Values Checked"
        rule_64 (warning, code_quality_security): "ASSERT Only for Programmer Invariants"
        rule_65 (violation, code_quality_security): "Security: Logging, Shell, Path, and Error Exposure"
        rule_66 (warning, code_quality_security): "Config Completeness and Resource Cleanup"
        rule_67 (suggestion, conventions): "Observer Classes Private and Nested"
        rule_68 (violation, jsonrpc_compliance): "No Deprecated JSON-RPC APIs"
        rule_69 (violation, conventions): "INTERFACE_MAP Mandatory"
        rule_70 (warning, code_quality_security): "Logging Uses Thunder TRACE Only (No printf)"
        rule_71 (violation, inter_plugin_design): "No ILocalDispatcher Usage"
        rule_72 (violation, com_safety): "No AddRef/Release/QueryInterface Override"
        rule_73 (warning, inter_plugin_design): "Use PluginSmartInterfaceType for Persistent COMRPC Proxies"
        rule_74 (warning, concurrency): "Prefer WorkerPool for Background Tasks"
        rule_75 (warning, concurrency): "No COMRPC Call Inside COMRPC Notification"
        rule_76 (warning, inter_plugin_design): "No IController::Persist Calls"
        rule_77 (warning, code_quality_security): "No Direct curl / libcurl Usage"
        rule_78 (violation, code_quality_security): "No Process Spawning from Plugins"
        rule_79 (warning, inter_plugin_design): "No Hardcoded Plugin Callsigns"
        rule_80 (warning, com_safety): "Use ProxyType for COM Interface Parameters"
        rule_81 (violation, code_quality_security): "Use Core::GetEnvironment / SetEnvironment"
        rule_82 (warning, concurrency): "No sleep() in Plugin Code"
        rule_83 (violation, lifecycle_integrity): "No Heavy Work in Initialize()"
        rule_84 (warning, jsonrpc_compliance): "No Override of JSONRPC Dispatch Methods"
        rule_86 (violation, inter_plugin_design): "No RPC Client Loopback to Thunder for Inter-Plugin Access"
        rule_87 (suggestion, inter_plugin_design): "Use Subsystems Instead of a Provider Plugin for Availability"
        rule_88 (warning, com_safety): "No Acquired-but-Unused COM Interfaces"
        rule_89 (violation, concurrency): "Mutex Unlocked Only by the Locking Thread"
        rule_90 (warning, inter_plugin_design): "Single Root() Per Plugin With Complete OOP Handling"
        rule_91 (violation, inter_plugin_design): "No Activating Other Plugins From Plugin Code"

- [x] 1.2 Create `ThunderTools/PluginQualityAdvisor/rules/thunder-interface-rules.yaml` (v3.2.2)
      - File header: version (unquoted number: 3.2.2, NOT quoted string "3.2.2"), title, description
        with full CHANGELOG using format: `v3.2.2 (current):` (NOT dates like `v3.2.2 (2026-06-08):`)
      - Section headers use `# ===...===` style (NOT `# ───...───`)
      - Rule names use Title Case (e.g. "File and Namespace Structure" not "File and namespace structure")
      - core_rules list (16 rules):
        core_1_1 ("File Structure" — suggestion), core_2_1 ("Interface Declaration Shape" — warning),
        core_3_1 ("Interface ID Registration"), core_4_1 ("Pure Virtual Methods Only" — warning),
        core_5_1 ("Return Type Conventions" — Core::hresult mandatory for @json in Thunder 5.0+; SKIP for pre-5.0),
        core_6_1 ("Const Correctness"), core_7_1 ("Thunder Type Conventions" — string not std::string),
        core_8_1 ("Register/Unregister Patterns" — INotification 1:many + ICallback 1:1),
        core_9_1 ("Event Interfaces" — @event tag, EXTERNAL, ID required),
        core_10_1 ("@json Tag (CRITICAL)" — warning),
        core_11_1 ("No IUnknown/IReferenceCounted Methods in Interfaces"), core_12_1 ("No std::map in Interfaces"),
        core_13_1 ("Explicit Integer Widths"), core_14_1 ("@restrict Mandatory with std::vector"),
        core_15_1 ("No Method Overloads in @json Interfaces"), core_16_1 ("No Reserved JSON-RPC Method Names")
      - advisory_rules list (3 rules):
        advisory_m1_1 ("Single Responsibility Principle" — warning),
        advisory_m2_1 ("Enum Underlying Types" — warning, exclude anonymous ID enum),
        advisory_m3_1 ("No Exceptions" — violation)
      - Every "→ VIOLATION/WARNING/SUGGESTION" outcome in verification_logic matches the rule's severity
        (lower outcomes only as explicit conditional downgrades)
      - Each rule structure: id, name, severity, description (multiline), extraction_logic (numbered steps),
        verification_logic (numbered steps), violation_pattern (single-line string NOT bullet list),
        fix_template (shows // WRONG: + // Correct: pattern), citation (reference to real Thunder file)
      - NO category field (removed in v3.2.2)

## Phase 2: Prompt files

- [x] 2.1 Create `ThunderTools/PluginQualityAdvisor/Prompts/thunder-plugin-review.prompt.md`
      Frontmatter: title: "Thunder Plugin Rule Review", description (mention 92 unified rules, semantic review)
      Sections (in order):
      - Core Principle: semantic code review for all 92 rules. NEVER pattern-match.
        ❌ open-ended vs ✅ bounded examples. All rules produce the same output format.
      - Report Output Philosophy: CRITICAL note — only report issues; PASS/SKIP as summary counts only;
        line numbers always required; always use ACTUAL plugin name in citations, NEVER {PluginName}
      - Usage: command syntax supporting TWO modes:
        Mode 1 (full plugin): `/thunder-plugin-review <PluginName>`
          — reviews ALL files in the plugin folder against all applicable rules
          Examples: `/thunder-plugin-review Dictionary`, `/thunder-plugin-review HdmiCecSink`
        Mode 2 (single file): `/thunder-plugin-review <PluginName> <FileName>`
          — reviews ONLY the specified file against rules applicable to that file
          — skips phases/rules that target other files
          Examples: `/thunder-plugin-review Dictionary Dictionary.cpp`,
                    `/thunder-plugin-review HdmiCecSink Module.h`
        File scoping logic for Mode 2:
          - If file is Module.h → run Phase 1 rules (rule_01, rule_03) + Holistic Rules (8 sub-phases) relevant to headers
          - If file is Module.cpp → run Phase 1 rules (rule_02) + Holistic Rules (8 sub-phases) for .cpp
          - If file is {PluginName}.h → run Phase 2, 3, 4 (class declaration), Holistic Rules (8 sub-phases) for headers
          - If file is {PluginName}.cpp → run Phase 2, 3, 4, 5 (implementation), Holistic Rules (8 sub-phases) for .cpp
          - If file is CMakeLists.txt → run Phase 7 only + CMake Holistic Rules (8 sub-phases)
          - If file is {PluginName}.conf.in → run Phase 6 only
          - If file is {PluginName}Implementation.h/cpp → run Phase 5C (OOP) + applicable Holistic Rules (8 sub-phases)
          - For any file: run applicable Holistic Rules (8 sub-phases) that match the file type
        5-step workflow (accept name + optional file → locate folder → identify target files
        → run applicable rules only → report)
      - Methodology: Step 1 (load YAML from ThunderTools/PluginQualityAdvisor/rules/thunder-plugin-rules.yaml —
        contains all 92 rules in phase_X_checkpoints and general_rules sections),
        Step 2 (identify plugin files — primary: ThunderNanoServices/{PluginName}/, fallback: workspace search,
        last resort: ask user; files table: Module.cpp, Module.h, {PluginName}.h, {PluginName}.cpp,
        CMakeLists.txt, {PluginName}.conf.in (optional), {PluginName}Implementation.h/cpp (optional)),
        Step 3 (execute all rules: read → reason → cite → fix)
      - CRITICAL FILE SCOPING RULES: Phase 1 applies ONLY to Module.h/Module.cpp;
        Class Registration (Phase 3) applies ONLY to main plugin class — internal helpers excluded
      - Contextual Judgment section: severity downgrade table with concrete example showing
        reasoning field (required on downgrade, omitted otherwise), no escalation rule
      - No rule data is embedded in the prompt: all 92 rule definitions (extraction, bounded_query,
        verification_logic, fix_template, review_question) are loaded from the YAML at runtime (source of truth).
        The prompt carries only rule counts and a Completeness sweep list of easily-missed patterns.
        For reference, the phase checkpoints are:
        Phase 1 Module Structure (3):
          rule_01 (suggestion): "MODULE_NAME Plugin_ Prefix"
          rule_02 (violation): "MODULE_NAME_DECLARATION"
          rule_03 (warning): "Module.h Uses #pragma once"
        Phase 2 Code Style (10):
          rule_04 (violation): "VARIABLE_IS_NOT_USED Accuracy"
          rule_05 (violation): "Error Code Preservation"
          rule_06 (warning): "NULL vs nullptr"
          rule_07 (violation): "No delete on COM Interface Pointers"
          rule_08 (violation): "nullptr After Release"
          rule_09 (violation conditional): "No QueryInterfaceByCallsign as Member" (raw member storage or missing nullptr check)
          rule_10 (violation): "No Smart Pointers on COM Objects"
          rule_11 (violation): "No SmartLinkType for COMRPC Plugins"
          rule_12 (violation): "No delete on Plugin Object"
          rule_13 (violation): "No throw Keyword in Plugin Code"
        Phase 3 Class Registration (3):
          rule_14 (warning): "Special Members Deleted (Main Class)"
          rule_15 (violation): "Plugin Metadata Registration"
          rule_16 (violation conditional): "JSONRPC Inheritance When Used"
        Phase 4 Lifecycle (12):
          rule_17 (violation conditional): "IShell AddRef in Initialize"
          rule_18 (violation conditional): "IShell Release in Deinitialize"
          rule_19 (violation): "Information() Method"
          rule_20 (violation conditional): "Root<T>() nullptr Check"
          rule_21 (violation conditional): "Root<T>() Release in Deinitialize"
          rule_22 (violation conditional): "Observer Cleanup in Deinitialize"
          rule_23 (violation conditional): "SubSystems() Release in Deinitialize"
          rule_24 (violation): "Constructor Must Be Empty"
          rule_25 (violation conditional): "service->Register/Unregister Pairing"
          rule_26 (violation): "Initialize Returns Error String on Failure"
          rule_27 (violation): "No Manual Deinitialize() in Initialize"
          rule_28 (violation): "No Plugin Lifecycle Dependencies in Destructor"
        Phase 5 Implementation (3):
          rule_29 (violation conditional): "JSON-RPC Register/Unregister Pairing"
          rule_30 (violation conditional): "SinkType Pattern for Subscribers"
          rule_31 (violation): "No Hardcoded Paths"
        Phase 5C Out-of-Process (2 conditional):
          rule_32: "OOP Connection Termination in Deinitialize"
          rule_33: "connectionId Checked in IRemoteConnection Callbacks"
        Phase 6 Configuration (3):
          rule_34 (violation conditional): startmode declaration
          rule_35 (violation conditional): Config Core::JSON::Container
          rule_36 (suggestion): no hardcoded numeric tuning params
        Phase 7 CMake (3):
          rule_37 (violation conditional): "CXX_STANDARD Uses Thunder Variable"
          rule_85 (violation): "JSON-RPC Definitions Library Linked"
          rule_92 (violation conditional): "Thunder Libraries Linked for Included Headers"
        Phase 8 COM Interface Rules (1):
          rule_38 (violation): "COM Methods Return Core::hresult"
      - Output Format: chat gets a short Issue Summary table; the full report is an HTML file
        (see Phase 5) with an Issue Summary table sorted VIOLATION → WARNING → SUGGESTION and numbered
        after sorting, a Detailed Findings section per issue (What's wrong, Code found, Fix, optional
        Note for JUDGE downgrades), a Skipped Rules table, and an Exempted Findings table when applicable.
        NO separate "Part 1" / "Part 2" sections — all findings in one list.
      - Summary Format: a single header line with Total Rules/Passed/Failed/Skipped/Exempted totals
        (no separate per-phase breakdown table — considered during design and not implemented, since
        the header totals plus the Issue Summary already cover it)
      - Key Advantages section, Important Notes section
      - Command Examples at end

- [x] 2.2 Create `ThunderTools/PluginQualityAdvisor/Prompts/thunder-interface-review.prompt.md`
      Frontmatter: title: "Thunder Interface Validator", description (mention 19 rules, 16 core + 3 advisory)
      Sections (in order):
      - Context: Thunder uses COM-style interfaces, rules in thunder-interface-rules.yaml (v3.2.2)
      - Quick Reference table: all 19 rules (16 core + 3 advisory) as a markdown table
        with ID, Rule name (Title Case matching YAML), Key Point
      - CRITICAL note: load ThunderTools/PluginQualityAdvisor/rules/thunder-interface-rules.yaml for full
        rule definitions, extraction logic, verification logic, and fix templates before validating
      - Your Task: 5 steps (identify file → load YAML → validate all 19 rules →
        report with Issue Summary table (❌/⚠️/💡) → provide specific fixes)
      - Step 4 — Validate Findings: eliminate false positives before reporting
      - Step 6 - Generate HTML Report: file path format, Issue Summary table with
        clickable navigation, Detailed Findings sections, write via terminal, open in preview
      - Post-generation action: write via terminal, verify non-empty, open in a browser or VS Code Simple Browser
      - Contextual Judgment: JUDGE step table with Status field mapping
      - Common Critical Issues: 5 bullet points (missing @json, vector without @restrict,
        std::map, missing nested IDs, ambiguous int types)
      - Important Notes: Thunder docs link, validation priorities numbered list
        (@json first through type conventions last)

- [x] 2.3 Create `ThunderTools/PluginQualityAdvisor/Prompts/thunder-plugin-rule-manager.prompt.md`
      Frontmatter: title: "Thunder Plugin Rule Manager",
        description: "Add, update, or remove Thunder plugin validation rules and keep related files in sync."
      Sections (in order):
      - Purpose: files kept in sync (YAML + review prompt counts/sweep + README counts + spec + Thunder-plugin-rules.md)
      - Step 0: document template fast path — user pastes filled .md template with sections:
        "What This Rule Checks", "Extraction Target", "Yes/No Question", "Verification Steps",
        "Violation Pattern", "Fix", "Conditional"; also runs Manual vs Automated Classification
        to verify Type is correct
      - Step 1: collect action via vscode_askQuestions using TEXTUAL descriptions (not JSON blocks):
        Question 1 (header: "action"): "What do you want to do?" with options Add/Update/Remove
        Question 2 (header: "rule_kind"): "Is this a phase checkpoint rule or a holistic rule?" with
          options: "Phase checkpoint rule (bounded yes/no query, one code block)" |
                   "Holistic rule (semantic review, requires full-plugin reasoning)"
          message explaining the difference:
          - Phase checkpoint: can be reduced to ONE yes/no question on ONE specific code block
          - Holistic: requires architectural judgment, threading analysis, security reasoning,
            or reading multiple code paths that cannot be bounded to a single question
        Question 3 (header: "phase"): (only if phase checkpoint) "Which phase does this rule belong to?"
          with options for all 9 phase groups
      - Step 2 branching:
        - REMOVE: ask for rule_id (rule_XX) → Step 4
        - UPDATE: (2a) ask for rule_id; (2b) display current rule annotated with numbered
          field labels; (2c) multi-select which fields to change; (2d) ask only new values
        - ADD (phase rule): ask all structured fields (extraction, question, verification
          logic, fix, conditional) with detailed messages including ✅/❌ guidance
        - ADD (holistic): ask only: rule_id, name, severity, review_question, review_method,
          evidence_requirement — simpler flow since holistic rules don't need extraction/bounded_query
      - Step 3 (ADD/UPDATE): apply to YAML (phase checkpoints go under phase_N section,
        Holistic Rules (8 sub-phases) go under general_rules section); update counts in metadata,
        the review prompt, README and the plugin catalog prompt; update spec + Thunder-plugin-rules.md
      - Step 4 (REMOVE): remove from YAML + spec + Thunder-plugin-rules.md; decrement every count
      - Step 5: confirmation report listing all files updated with new counts
      - Phase vs General Classification table at end: 5 phase checkpoint criteria vs 6
        General criteria; ambiguous cases prompt user before proceeding

- [x] 2.4 Create `ThunderTools/PluginQualityAdvisor/Prompts/thunder-interface-rule-manager.prompt.md`
      Frontmatter: title: "Thunder Interface Rule Manager",
        description: "Add, update, or remove COM interface validation rules via guided questionnaire — keeps YAML, prompt, and spec in sync"
      Sections (in order):
      - Purpose: files kept in sync (YAML + prompt + spec + Thunder-interface-rules.md)
      - Step 0: document template fast path — user pastes filled .md template with sections:
        "Description", "How to Find It (Extraction Logic)", "How to Verify It",
        "Violation Pattern", "Fix", "Example"; also runs Core vs Advisory Classification
      - Step 1: collect action via vscode_askQuestions using TEXTUAL descriptions (not JSON):
        Question 1 (header: "action"): "What do you want to do?" with options Add/Update/Remove
        Question 2 (header: "rule_list"): "Is this a core rule or an advisory rule?" with
        detailed message explaining difference between core (codegen/ABI/crash) and advisory
        (best practice/style)
      - Step 2 branching:
        - REMOVE: ask for rule_id only → Step 4
        - UPDATE: (2a) ask for rule_id; (2b) display current rule annotated with numbered
          field labels [1]–[9]; (2c) multi-select which fields to change; (2d) ask only new
          values for selected fields
        - ADD: ask all fields (id, name, severity, description, extraction_logic,
          verification_logic, violation_pattern, fix_template, citation) with detailed messages
      - Step 3 (ADD/UPDATE): update YAML (outcomes must match severity), update Quick Reference table row
        and rule counts in the prompt, update spec.md requirement line and Thunder-interface-rules.md
      - Step 4 (REMOVE): remove from all 4 files
      - Step 5: confirmation report listing all 4 files updated with new counts
      - Core vs Advisory Classification table at end: core = codegen/ABI/crash failures;
        advisory = best practice; wrong list auto-corrected with explanation

- [x] 2.5 Create `ThunderTools/PluginQualityAdvisor/Prompts/thunder-generate-plugin.prompt.md`
      Frontmatter: title: "Thunder Plugin Generator",
        description: "Interactive Thunder plugin skeleton generator using PluginSkeletonGenerator.py"
      Sections:
      - Overview: what the generator does; CRITICAL RULES (use vscode_askQuestions, NOT chat;
        only run PSG; auto-fix include paths; do not modify anything else; NO --config flag)
      - Required Inputs from User: table with columns Parameter | Format | Options | Default
        (all 10 parameters: PluginName, OutputDirectory, OutOfProcess, CustomConfig,
        InterfacePaths, SelectInterfaces, IncludeLocations, Preconditions, Terminations, Controls)
      - Step 1: Collect Parameters via vscode_askQuestions — JSON block with SIMPLER question text
        (e.g. "What is the name of your plugin? (PascalCase, e.g. HelloWorld)" not elaborate
        markdown formatting in the question text); options for Yes/No with descriptions;
        message fields for additional context
      - Answer processing rules: Yes/No → y/n, empty OutputDirectory → current working directory,
        SelectInterfaces → map names to PSG's numbered indices at [SELECT] prompt,
        IncludeLocations → send PATH for matching HEADER:PATH pairs at Location prompt,
        subsystems conditional (if any non-empty → PSG subsystems answer is y),
        subsystem entries one-per-line (not comma-separated),
        validation: OOP + no headers → error before running PSG
      - Workflow — Step 2 (locate PSG), Step 3 (run PSG interactively; feed answers to each
        PSG prompt in exact order; handle subsystems conditional)
      - Post-generation: auto-fix include paths bug workaround; list generated files
      - Error handling for PSG not found or generation failure

## Phase 3: Setup script

- [x] 3.1 Create `ThunderTools/PluginQualityAdvisor/setup-prompts.py` (cross-platform Python 3)
      - No external dependencies (stdlib only: json, os, sys, shutil, platform, datetime)
      - Detect platform (Windows/Mac/Linux) and find settings.json accordingly
      - Also detect VS Code Insiders variant
      - Backup: copy settings.json to settings.json.backup.{timestamp}
      - Parse JSON (handle missing or empty file: default to {}); if the file is not plain JSON
        (comments or trailing commas), make NO changes, print the entry to add by hand, exit non-zero
      - Merge: add the absolute ".../PluginQualityAdvisor/Prompts" path: true under chat.promptFilesLocations,
        and set any other PluginQualityAdvisor/Prompts path to false (avoids slash command collisions)
      - Write back with indent=4
      - Idempotent: skip if key already present
      - Print clear next steps and all seven slash commands
      NOTE: Only a single Python script is provided. No .ps1 or .sh variants.

## Phase 4: Documentation

- [x] 4.1 Create `ThunderTools/PluginQualityAdvisor/README.md`
      Sections (in order, as delivered):
      - Prerequisites (VS Code + Copilot Chat; register the Prompts folder manually via
        chat.promptFilesLocations or with setup-prompts.py; reload VS Code)
      - Commands table (all seven slash commands)
      - One section per command: /thunder-plugin-review, /thunder-interface-review,
        /thunder-generate-plugin, /thunder-plugin-rule-manager, /thunder-interface-rule-manager,
        /thunder-plugin-rule-catalog and /thunder-interface-rule-catalog
      - Exemption Management (Python CLI)
      - Project Structure tree
      - Severity Levels, Reports, Rule Exemptions

- [x] 4.2 Rule template guides under `ThunderTools/PluginQualityAdvisor/Update-Template-Guide/`
      (`plugin-rule-template-guide.md`, `interface-rule-template-guide.md`) for the rule managers'
      document fast path.
      NOTE: the separate `PLUGIN_GENERATOR_GUIDE.md` and `Prompts/README-interface-rules-manager.md`
      originally planned here are not part of the delivery; generator usage is documented in
      README.md and the rule template guides cover the rule managers.

## Phase 5: Report generation

- [x] 5.1 Add Step 6 (HTML report) to `ThunderTools/PluginQualityAdvisor/Prompts/thunder-plugin-review.prompt.md`
      - Appended after Command Examples section
      - File path: `ThunderTools/PluginQualityAdvisor/Reports/plugin/{PluginName}_{YYYY-MM-DD}.html`
      - Create folder if absent; never overwrite (append _2, _3 suffix)
      - Report structure: header with totals, Issue Summary table, Detailed Findings sections
      - Issue Summary table: Issue No. | Status | Rule (clickable link) | File | Line | Issue
      - Detailed Findings: ### Issue N heading, rule_XX bold, What's wrong, Code found, Fix
      - Status symbols: ❌ VIOLATION, ⚠️ WARNING, 💡 SUGGESTION (Unicode emoji only)
      - Write via terminal to avoid VS Code editor buffer conflicts
      - Verify non-empty after writing; open in a browser or VS Code Simple Browser (not the editor)
      - Empty report (all pass): header + "✅ All rules passed"

- [x] 5.2 Add Step 6 (HTML report) to `ThunderTools/PluginQualityAdvisor/Prompts/thunder-interface-review.prompt.md`
      - Same format as plugin report
      - File path: `ThunderTools/PluginQualityAdvisor/Reports/interface/{InterfaceName}_{YYYY-MM-DD}.html`
      - Same no-overwrite rule, same report structure, same post-generation actions

- [x] 5.3 Create spec `ThunderTools/.github/openspec/changes/thunder-plugin-qa/specs/reports/spec.md`
      - REQ-R1: plugin HTML report path + no-overwrite rule
      - REQ-R2: interface HTML report path + no-overwrite rule
      - REQ-R3: report header format with totals
      - REQ-R4: Issue Summary table with clickable navigation
      - REQ-R5: Detailed Findings sections format
      - REQ-R6: folder creation requirement
      - REQ-R7: file writing via terminal, verification, open in a browser or VS Code Simple Browser
      - REQ-R8: empty report format (all pass case)

## Phase 6: Rule exemptions

- [x] 6.1 Add local, git-ignored plugin and interface exemption storage under `PluginQualityAdvisor/Exemptions/`.
- [x] 6.2 Retain `PluginQualityAdvisor/exempt_manager.py` as the standard-library-only authoring CLI with `list`, `add`, `update`, `remove`, and `clear`.
- [x] 6.3 Define the minimal schema with exactly one of `rule_id`, `phase`, or `category`, plus `scope`; do not store reasons or audit metadata.
- [x] 6.4 Load exemptions without changing rule execution; apply `EXEMPT` only after the effective post-JUDGE status is finalized.
- [x] 6.5 Keep exempted findings visible in a separate table-only section with `Rule`, `Status`, `File`, `Line`, and concise `Issue` columns.
- [x] 6.6 Keep both rule catalogs (`thunder-plugin-rule-catalog.prompt.md`, `thunder-interface-rule-catalog.prompt.md`) read-only and remove obsolete exemption prompt/reply references from documentation.
- [x] 6.8 Create `thunder-interface-rule-catalog.prompt.md` to match the plugin catalog (it was missing after the merge — asymmetric with the plugin side), and document both catalog commands in `README.md`'s Commands table, a dedicated section, and the Project Structure tree.
- [x] 6.7 Validate the CLI, prompt/report diagnostics, generated report shape, and stale-reference scans.

## Phase 7: Rules from the RDKV Thunder usage review

- [x] 7.1 Add `rule_86` "No RPC Client Loopback to Thunder for Inter-Plugin Access" (holistic, inter_plugin_design,
      violation) from row 1 of `RDKV-Thunder-Usage.xlsx` (High priority): an in-process plugin opening an
      `RPC::CommunicatorClient` / JSON-RPC client link back to its own Thunder to reach another plugin's interface.
      Fix: `QueryInterfaceByCallsign` for transient use, `PluginSmartInterfaceType` for persistent dependencies.
      Not flagged: standalone programs, links to non-Thunder servers, server-side `RPC::Communicator` listeners.
      Updated: rules YAML (metadata 86 / 47), review prompt (counts + completeness sweep entry), README,
      plugin catalog prompt, rule template guide, exempt_manager.py (menu counts now read from the YAML),
      specs (plugin, reports, exemptions), Thunder-plugin-rules.md, design.md, proposal.md.
      (Row 2, SmartLinkType loopback, is already covered by rule_11.)
- [x] 7.2 Extend `rule_24` and `rule_29` for JSON-RPC methods registered in the plugin constructor
      (row 3 of `RDKV-Thunder-Usage.xlsx`, Medium: methods callable before `Initialize()`; reference ThunderNanoServices
      `Cobalt/Cobalt.cpp`). `rule_24` now names constructor registration as non-trivial logic; `rule_29` now
      checks the constructor too and no longer SKIPs a plugin that registers there. No new rule; total stays 86.
- [x] 7.3 Make `rule_74` strict about detached threads (row 4 of `RDKV-Thunder-Usage.xlsx`, Low: one-shot threads
      such as rdkservices `RDKShell.cpp:836`). Every `.detach()` / `pthread_detach()` thread is flagged, no exceptions;
      fix named as a member `Core::WorkerPool::JobType` (reference ThunderNanoServicesRDK `WebBridge/WebBridge.h:175`,
      plus `Revoke()` in `Deinitialize()`) or `Core::IWorkerPool::Instance().Submit()`. Review prompt sweep now searches
      `.detach(`. Severity stays warning; name unchanged; total stays 86.
- [x] 7.4 Add `rule_87` "Use Subsystems Instead of a Provider Plugin for Availability" (holistic,
      inter_plugin_design, suggestion) from row 7 of `RDKV-Thunder-Usage.xlsx` (Medium, nice to have).
      Based on a read-only survey: ThunderNanoServices consumers only declare preconditions (BackOffice, Cobalt,
      DIALServer, ...); RDK NetworkManager controls INTERNET (set once, never NOT_INTERNET; nobody sets NETWORK);
      RDK MaintenanceManager and TextToSpeech use org.rdk.Network only for isConnectedToInternet /
      onInternetStatusChange. Updated: rules YAML (v3.4.0, 87 / 48, inter_plugin_design 7), review prompt (counts +
      completeness sweep), catalog prompt, README, template guide (next free rule_88), specs (plugin, reports,
      exemptions), Thunder-plugin-rules.md, design.md, proposal.md.
- [x] 7.5 Add `rule_88` "No Acquired-but-Unused COM Interfaces" (holistic, com_safety, warning) from row 8 of
      `RDKV-Thunder-Usage.xlsx` (Medium): rdkcentral networkmanager `plugin/NetworkManager.cpp` stores
      `_networkManager->QueryInterface<PluginHost::IPlugin>()` and only releases it; the implementation's interface
      map has no IPlugin, so it is always nullptr (a keep-alive workaround instead of a root-caused refcount fix).
      Pattern found only in NetworkManager across rdkcentral. Updated: rules YAML (v3.5.0, 88 / 49, com_safety 6),
      review prompt (counts + completeness sweep), catalog prompt, README, template guide (next free rule_89),
      specs (plugin, reports, exemptions), Thunder-plugin-rules.md, design.md, proposal.md.
- [x] 7.6 Add `rule_89` "Mutex Unlocked Only by the Locking Thread" (holistic, concurrency, violation) from row 9 of
      `RDKV-Thunder-Usage.xlsx` (Medium): rdkcentral entservices-deviceanddisplay PowerManager `SetPowerState()` locks a
      `static std::mutex selfLock` and, for sync state changes, unlocks it in the completion handler passed to
      `_modeChangeController->Schedule()` (caller, ACK TIMER or last-acking client thread); its comment wrongly claims
      std::mutex allows this unlike Core::CriticalSection. Fix: Core::BinairySemaphore (reference ThunderNanoServices
      Snapshot). Updated: rules YAML (v3.6.0, 89 / 50, concurrency 14), review prompt (counts + completeness sweep),
      catalog prompt, README, template guide (next free rule_90), specs (plugin, reports, exemptions),
      Thunder-plugin-rules.md, design.md, proposal.md.
- [x] 7.7 Add `rule_90` "Single Root() Per Plugin With Complete OOP Handling" (holistic, inter_plugin_design, warning)
      from row 10 of `RDKV-Thunder-Usage.xlsx` (Medium): rdkcentral entservices-appgateway AppGateway calls
      `service->Root<>()` twice into one `mConnectionId` and declares `Deactivated()` without registering an
      `IRemoteConnection::INotification`; it works only because its production config is in-process (Thunder
      Shell.cpp: no root section → in-process, connection id 0). Same pattern in entservices-deviceinfo DeviceInfo
      (3 Root calls). Fix: one Root() + QueryInterface (reference ThunderNanoServices Cobalt). Evaluated even for
      in-process configs, unlike rule_32 / rule_33. Updated: rules YAML (v3.7.0, 90 / 51, inter_plugin_design 8),
      review prompt (counts + completeness sweep), catalog prompt, README, template guide (next free rule_91),
      specs (plugin, reports, exemptions), Thunder-plugin-rules.md, design.md, proposal.md.
- [x] 7.8 Add `rule_91` "No Activating Other Plugins From Plugin Code" (holistic, inter_plugin_design, violation),
      requested directly (not from the spreadsheet): a plugin must not start other plugins over COM-RPC
      (IShell::Activate via QueryInterfaceByCallsign<IShell>, IController::ILifeTime) or JSON-RPC (Controller
      "activate"). Read-only survey: rdkservices DisplaySettings, XCast, Telemetry, DeviceIdentification,
      FirmwareUpdate, Packager (Utils::activatePlugin, no-timeout wait), RDKShell restoreWrapper (JSON-RPC);
      ThunderNanoServices only in lifecycle-manager plugins (SwitchBoard, Commander, DIALServer), which are reported
      downgraded to WARNING. Updated: rules YAML (v3.8.0, 91 / 52, inter_plugin_design 9), review prompt (counts +
      completeness sweep), catalog prompt, README, template guide (next free rule_92), specs (plugin, reports,
      exemptions), Thunder-plugin-rules.md, design.md, proposal.md.
- [x] 7.9 Add `rule_92` "Thunder Libraries Linked for Included Headers" (Phase 7 checkpoint, violation,
      conditional), requested directly: every Thunder header a plugin includes must have its library linked.
      Header→library map taken from Thunder's own CMake (Plugins re-exports Core/COM/Messaging PUBLIC; WebSocket and
      Cryptalgo are PRIVATE; tracing/tracing.h is a Messaging legacy header). rule_85 keeps the generated JSON-RPC
      case. Read-only survey: rdkservices Messenger (Cryptalgo), XCast (SecurityUtil found but not linked),
      HdmiCecSink/HdmiCec_2 (unused websocket/URL.h); ThunderNanoServices NetworkControl (Cryptalgo). Updated: rules
      YAML (v3.9.0, 92 / 40 phase checkpoints, Phase 7: 3), review prompt (counts + completeness sweep), catalog prompt,
      rule-manager prompt, README, template guide (next free rule_93), specs (plugin, reports, exemptions),
      Thunder-plugin-rules.md, design.md, proposal.md.
- [x] 7.10 Add `rule_93` "Logging Uses Thunder TRACE Only" (holistic, code_quality_security, warning), requested
      directly; the team confirmed TRACE only (so Thunder SYSLOG is flagged too). Allowed: TRACE, TRACE_GLOBAL,
      TRACE_DURATION(_GLOBAL), TRACE_L1-L5, and helper macros that expand only to these (macro list checked in Thunder
      messaging/TraceControl.h, Logging.h, core/Trace.h). Flagged, one finding per mechanism: SYSLOG, RDK
      LOGINFO/LOGERR/LOGWARN/LOGDBG, plugin logger families (NMLOG_*, DSLOG_*, MIRACASTLOG_*, TTSLOG_*, SAPLOG_*,
      MM_LOG*), syslog(), RDK_LOG, GLib logging, std::clog, puts/perror. Direct printf/cout stay under rule_70, whose
      text now cross-references rule_93 (and no longer lists SYSLOG as allowed in Thunder-plugin-rules.md). Updated:
      rules YAML (v3.10.0, 93 / 53, code_quality_security 8), review prompt (counts + completeness sweep), catalog
      prompt, README, template guide (next free rule_94), specs (plugin, reports, exemptions), Thunder-plugin-rules.md,
      design.md, proposal.md.
- [x] 7.11 Merge `rule_93` into `rule_70` (v3.11.0). The two rules had the same goal (log only through Thunder TRACE),
      severity (warning), category and fix, but split by call type, which made them disagree: a printf-wrapping macro
      could land in either; rule_93's DO NOT FLAG list (standalone tools, test/mock code, vendored sources) did not apply
      to rule_70; the rule_70 sweep searched sprintf/snprintf, which rule_93 explicitly does not flag; and only rule_93
      grouped findings per mechanism. rule_70 keeps its upstream ID and now carries rule_93's ALLOWED / FLAG / DO NOT FLAG
      lists, renamed "Logging Uses Thunder TRACE Only (No printf)"; direct console output (printf, vprintf, fprintf to
      stdout/stderr, vfprintf, std::cout, std::cerr) is one more FLAG mechanism; sprintf/snprintf and fprintf to data
      files are DO NOT FLAG. rule_93 removed (it was the last ID, so no renumbering) and retired, not reused (next free
      stays rule_94). Updated: rules YAML (v3.11.0, 92 / 52, code_quality_security 7), review prompt (counts, last-rule
      gate rule_91, merged completeness-sweep line), catalog prompt, README, template guide, specs (plugin, reports,
      exemptions), Thunder-plugin-rules.md, design.md, proposal.md.
