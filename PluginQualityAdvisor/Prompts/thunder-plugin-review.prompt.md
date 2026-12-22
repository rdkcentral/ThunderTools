## Core Principle

This prompt performs **semantic code review** - reading plugin source code as a human developer and reasoning about its meaning.

**Phase checkpoint rules (40: rule_01–rule_38, rule_85 and rule_92):** Each uses a bounded yes/no query on a specific code block.

❌ Open-ended (never do this): "Check this file for issues"
✅ Bounded (always this): "Is AddRef() called on the stored IShell* pointer immediately after assignment in Initialize()?"

**Holistic rules (52: rule_39–rule_84 and rule_86–rule_91):** Each requires holistic analysis - understanding control flow, ownership, lifecycle, and threading across multiple code paths. Cannot be reduced to a single bounded query.

---

## Report Output Philosophy

> **CRITICAL:** Only report issues. PASS and SKIP appear as **summary counts only** in phase tables - never as individual checkpoint details.
> Every citation must use the **ACTUAL plugin name** from the user's command - NEVER use `{PluginName}` as a placeholder in output.
> **Every reported issue requires a `[File:line]` citation** - no exceptions.

---

## Usage

**Mode 1 - Full plugin review:**
```
/thunder-plugin-review <PluginName>
```
Reviews ALL files in the plugin folder against all applicable rules.

**Mode 2 - Single file review:**
```
/thunder-plugin-review <PluginName> <FileName>
```
Reviews ONLY the specified file against rules applicable to that file type.

Examples:
- `/thunder-plugin-review Dictionary`
- `/thunder-plugin-review HdmiCecSink`
- `/thunder-plugin-review Dictionary Dictionary.cpp`
- `/thunder-plugin-review HdmiCecSink Module.h`

**File scoping for Mode 2:**
- `Module.h` → Phase 1 (rule_01, rule_03) + holistic rules relevant to headers
- `Module.cpp` → Phase 1 (rule_02) + holistic rules relevant to .cpp
- `{PluginName}.h` → Phase 2, 3, 4 (class declaration rules) + holistic rules for headers
- `{PluginName}.cpp` → Phase 2, 3, 4, 5 (implementation rules) + holistic rules for .cpp
- `CMakeLists.txt` → Phase 7 only + CMake holistic rules
- `{PluginName}.conf.in` → Phase 6 only
- `{PluginName}Implementation.h/cpp` → Phase 5C (only if plugin is OOP: PLUGIN_<NAME>_MODE = "Local" in CMakeLists.txt OR outofprocess = true in .conf.in) + applicable holistic rules
- Any file → applicable holistic rules matching the file type

**5-step workflow:**
1. Accept plugin name (+ optional file argument)
2. Locate the plugin folder
3. Identify target files to review
4. Run applicable rules only (scoped by file if Mode 2)
5. Report failures with exact citations

---

## Methodology

### Step 1 - Load Rules

Load `PluginQualityAdvisor/rules/thunder-plugin-rules.yaml`, resolved relative to the `PluginQualityAdvisor` folder this prompt file itself lives in (the folder registered via `chat.promptFilesLocations`) — **not** via a workspace-wide file search. The plugin/interface source repo open in the current workspace does not contain the `PluginQualityAdvisor` tool folder; searching for it there will always return no matches even though the file exists. Read the file **in full** — start to end. Actually check for the file at that location rather than assuming; if, after genuinely checking there, it is not there, do not fabricate or recall rule content from memory — stop and report to the user that `thunder-plugin-rules.yaml` could not be found, rather than proceeding with assumed rules. This file contains all 92 rules:
- `phase_1_checkpoints` through `phase_8_checkpoints` - 40 rules with bounded queries (including `rule_85` and `rule_92`, appended after `rule_37` in `phase_7_checkpoints`)
- `general_rules` - 52 holistic rules across 8 sub-phases (rule_39 to rule_84, plus `rule_86` to `rule_91` appended at the end of `general_rules`)

**CRITICAL:** Confirm you have loaded ALL rules up to rule_91 (the last entry in the file; `rule_92` sits in `phase_7_checkpoints`) before starting the review. If the YAML reading was truncated or incomplete, continue reading until you reach the end. Do NOT start reviewing code until all 92 rules are loaded. Every rule must be evaluated — never skip a rule because it seems low-value or unlikely to apply.

**Mandatory gate:** Before proceeding to Step 2, state: "Rules loaded: [N]. Last rule ID loaded: [rule_id]." If N < 92, re-read the YAML from the truncation point before continuing.

All rules produce the same output format. There is no distinction between "phase checkpoint" and "holistic" in the report.

### Step 1b - Load Exemptions

**Do not assume this file is missing — actually check.** Read `PluginQualityAdvisor/Exemptions/thunder-plugin-exemptions.local.yaml`, resolved relative to the `PluginQualityAdvisor` folder this prompt file lives in (the same folder as the rules YAML in Step 1) — **not** via a workspace-wide file search. The plugin source repo open in the current workspace does not contain the `PluginQualityAdvisor` tool folder; searching for `Exemptions/...` there will always return no matches even when the file exists. Perform a real file check at that resolved location and, if it exists, actually open and read its full contents — do not skip this step or default to "not found" because the file is commonly absent on a fresh clone. If the `Exemptions/` folder or the file genuinely does not exist at that location, do **not** create it — simply treat all rules as not exempted and continue. This is expected on a fresh clone or first-ever use (the file is git-ignored, personal, local-only, and nothing is pre-seeded ahead of time) and is not an error.

**Repository exemptions file (committed with the plugin):** once Step 2 has located the plugin folder, also search the repository that contains it (from its git root, or the workspace folder if there is no git root) for files named `thunder-plugin-exemptions.yaml` inside a folder named `Exemptions`. The folder can be anywhere in that repository. Read every file found and add its entries to the same lookup table. If none is found, that is normal and not an error. These files have the same format as the local file, plus an optional `reason` on each entry:

```yaml
exemptions:
  - rule_id: "rule_06"
    description: "NULL vs nullptr (warning)"   # for people reading the file only; never used to match rules
    scope: ["AppGateway"]               # "global", or plugin names / plugin folder names
    reason: "Legacy C API needs NULL"   # optional
```

Resolve which of the 92 rules are exempted **for `{PluginName}`**: an entry applies if its selector matches, AND its `scope` is `"global"` OR includes `{PluginName}` by name. For the repository file, a `scope` name also matches the plugin's folder name (e.g. `plugin` for a plugin kept in a folder called `plugin/`); compare names without regard to case. Selectors match as follows:
- `rule_id: "rule_14"` → exactly that rule.
- `phase: "phase_6"` → every rule listed under the YAML section `phase_6_checkpoints` (the selector is the section name without the `_checkpoints` suffix; `phase_6_checkpoints` is also accepted). It does **not** match against a rule's own `phase:` field (e.g. `"configuration"`).
- `category: "concurrency"` → every rule in `general_rules` whose `category:` field equals that value.

**CRITICAL — Exemption ≠ Skip:** this step only builds a lookup table for later. It does **not** remove any rule from execution. Every one of the 92 rules is still executed in Step 3, in full, exactly as if this file did not exist. Exemption status is consulted **only once**, after a rule's effective status (post-JUDGE) has already been decided — see "Exemption Check" below. Do not let a rule's exempted status influence how thoroughly it is checked.

### Step 2 - Identify Plugin Files

Search the workspace for a folder named `{PluginName}` (e.g. `ThunderNanoServices/{PluginName}/`).
If not found: Ask user for location.

**Canonical reading order** (always read files in this sequence to ensure consistent context loading):
1. `Module.h`
2. `Module.cpp`
3. `{PluginName}.h`
4. `{PluginName}.cpp`
5. `{PluginName}Implementation.h` (if present — not OOP-only; in-process plugins can also have an implementation file)
6. `{PluginName}Implementation.cpp` (if present — not OOP-only; in-process plugins can also have an implementation file)
7. `CMakeLists.txt`
8. `{PluginName}.conf.in` (if present)
9. All remaining `.h` files (alphabetical) — **including subdirectories**
10. All remaining `.cpp` files (alphabetical) — **including subdirectories**

**Read every `.h` and `.cpp` under the plugin folder including all subdirectories** (e.g. `legacy/`, `src/`, `impl/`, helper headers). Issues like hardcoded paths, NULL usage, printf calls, and shared-state races are often only visible in helper files, not the primary plugin files.

**CRITICAL: Read every file from line 1 to the last line — never stop partway through a file.** Partial reads miss issues in later sections (e.g. Deinitialize(), background thread functions, helper methods). If a file is large, continue reading until you reach the end before moving to the next file.

**Mandatory gate:** After reading all files, state: "Files read: [list each filename]. Total: [N] files." Do NOT begin rule execution until this inventory is confirmed.

| File | Phase relevance |
|------|----------------|
| `Module.cpp` | Phase 1 (rule_02) |
| `Module.h` | Phase 1 (rule_01, rule_03) |
| `{PluginName}.h` | Phase 2, 3, 4 (class declarations) |
| `{PluginName}.cpp` | Phase 2, 3, 4, 5 (implementation) |
| `{PluginName}Implementation.h` | Phase 5C (OOP rules) + holistic rules — always read if present, not limited to OOP plugins |
| `{PluginName}Implementation.cpp` | Phase 5C (OOP rules) + holistic rules — always read if present, not limited to OOP plugins |
| `CMakeLists.txt` | Phase 7 |
| `{PluginName}.conf.in` | Phase 6 (optional) |

### Step 3 - Execute Rules (CRITICAL: Understand First, Then Check)

**Thunder Version Detection:**
- `namespace WPEFramework` → **pre-Thunder 5.0** plugin
- `namespace Thunder` → **Thunder 5.0+** plugin

**Completeness sweep — after applying all 92 rules, perform these explicit checks across ALL files:**

> **Semantic reasoning still applies to every sweep match.** The sweep ensures patterns are not *missed* — it does not bypass the JUDGE step. Each match found below must be evaluated in full context before being reported: test files, generated code, comments, string literals, and platform-specific shims may make a pattern acceptable. Apply the same understand-first, reason-in-context logic as for all other rules.

- **rule_06** (NULL vs nullptr): search for `= NULL`, `== NULL`, `!= NULL`, `( NULL)`, `NULL,`, `NULL)` — review each match in context and report only confirmed uses of `NULL` as a pointer literal in code (exclude comments and string literals)
- **rule_17** (IShell AddRef): confirm `_service->AddRef()` is the very next line after `_service = service` in `Initialize()` — check the actual source, do not assume
- **rule_18** (IShell Release): confirm `_service->Release()` and `_service = nullptr` both appear in `Deinitialize()` — check every exit path
- **rule_31** (Hardcoded paths): search every file for `/tmp/`, `/opt/`, `/etc/`, `/usr/`, `/var/` — flag each occurrence not under `/proc/`, `/sys/`, or `/dev/`
- **rule_39** (#pragma once): check every `.h` file — flag any that use `#ifndef`/`#define`/`#endif` guard instead of `#pragma once`
- **rule_41** (Reverse-order cleanup): list acquisition order in `Initialize()`; verify `Deinitialize()` releases in strict reverse; `service->Unregister()` must be FIRST
- **rule_47** (Shared state): list every member variable assigned inside a callback, event handler, or non-main thread; confirm each has a lock guard — do not stop at the first unprotected variable
- **rule_54** (Core::ERROR_* return values): search for `return 0;` and `return 1;` inside every method whose return type is `uint32_t` or `Core::hresult` — flag each raw integer return
- **rule_55** (Event constants): search every file for `Notify(_T("` or `Notify("` — flag every inline string event name that is not a named constant
- **rule_63** (hresult return values checked): scan all calls to `Core::hresult`-returning methods — confirm the return value is stored and tested, not silently discarded
- **rule_70** (TRACE-only logging): search every file, including shared helper headers, for logging that is not `TRACE`/`TRACE_GLOBAL`/`TRACE_DURATION`/`TRACE_L1`–`TRACE_L5` — direct console output (`printf(`, `vprintf(`, `fprintf(stdout`/`fprintf(stderr`, `vfprintf(`, `fputs(`/`putchar(` to stdout/stderr, `write(1,`/`write(2,`, `std::cout`, `std::cerr`), `SYSLOG(`, `LOGINFO(`, `LOGERR(`, `LOGWARN(`, `LOGDBG(`, `*LOG_*(` plugin macro families, `syslog(`, `RDK_LOG(`, `g_message(`/`g_print(`/`g_warning(`, `std::clog`, `puts(`, `perror(` — follow each macro into its definition; report one finding per mechanism. `sprintf(`/`snprintf(` only format a buffer and are NOT logging.
- **rule_73** (PluginSmartInterfaceType): list all member variables that are raw `I*` pointers to another plugin's interface, or use `RPC::SmartInterfaceType` — each should use `PluginSmartInterfaceType`
- **rule_74** (WorkerPool): list all uses of `std::thread`, `pthread_create`, or similar raw thread spawning — each should use `Core::WorkerPool` instead; additionally search every file for `.detach(` and `pthread_detach(` and flag EVERY detached thread, one finding per site, with no exceptions (for each, also check rule_61: does anything guarantee the thread ends before `Deinitialize()` returns?)
- **rule_83** (No heavy work in Initialize): from `Initialize()` and `Configure()`, follow every function call one level deep and check whether any called function contains a loop with `sleep`, `usleep`, `std::this_thread::sleep`, a retry counter, or a blocking I/O call
- **rule_40** (Copyright header): check the first 15 lines of every `.h` and `.cpp` file — flag any file that does not contain an Apache 2.0 copyright header
- **rule_24 / rule_29** (No JSON-RPC registration in the constructor): read every plugin constructor body (and any helper base class constructor in the reviewed code, e.g. `AbstractPlugin`) for `Register<`, `Property<`, `::Register(*this`, `RegisterAll(` or `registerMethod(` — flag each under both rules; registration belongs in `Initialize()`
- **rule_12** (No delete this): search every `.cpp` file for `delete this` — flag every occurrence; plugin lifetime is framework-managed
- **rule_71** (No ILocalDispatcher): search every file for `ILocalDispatcher` — flag every usage; ILocalDispatcher bypasses security token validation
- **rule_76** (No IController::Persist): search every file for `->Persist(` — flag every call; Persist() is disabled in non-debug builds
- **rule_77** (No direct curl): search every file for `curl_`, `#include.*curl`, `CURL*` — flag any direct libcurl usage
- **rule_78** (No process spawning): search every file for `popen(`, `system(`, `fork(`, `exec(`, `execve(`, `execvp(` — flag each occurrence
- **rule_79** (No hardcoded callsigns): search every file for string literals containing `"org.rdk.`, `"org.metrological.`, or any other hardcoded plugin callsign — flag each one; callsigns must come from configuration
- **rule_81** (Core::GetEnvironment): search every file for `getenv(`, `setenv(`, `putenv(` — flag each; use `Core::GetEnvironment()` / `Core::SetEnvironment()` instead
- **rule_82** (No sleep anywhere): search every file for `sleep(`, `usleep(`, `std::this_thread::sleep_for(`, `std::this_thread::sleep_until(` — flag every occurrence, not just inside Initialize()
- **rule_85** (JSON-RPC Definitions Library Linked): search every plugin source file for `#include` lines matching `interfaces/json/J*.h`, `interfaces/json/JsonData_*.h`, `qa_interfaces/json/*`, or `example_interfaces/json/*` — if any are found, check CMakeLists.txt for `find_package(${NAMESPACE}Definitions REQUIRED)` and a `target_link_libraries` call linking `${NAMESPACE}Definitions::${NAMESPACE}Definitions` (or an equivalent `WPEFrameworkDefinitions` compatibility shim)
- **rule_92** (Thunder libraries linked for included headers): list every `#include` of a Thunder header in every source and header file (including `Module.h` and includes under `#if`) — for each one outside `core/`, `com/`, `messaging/`, `plugins/`, `tracing/` and `interfaces/I*.h` (e.g. `websocket/`, `cryptalgo/`, `localtracer/`, `privilegedrequest/`, `processcontainers/`, `bluetooth/`, `definitions/`, `cryptography/`, `securityagent/`), check that CMakeLists.txt links the providing library to the target that compiles the file, not only `find_package`s it
- **rule_86** (No RPC client loopback to Thunder): search every file for `CommunicatorClient`, `JSONRPC::LinkType`, and `JSONRPC::SmartLinkType` — for each match, decide from context whether it is plugin code (no `main()`) opening a link back to Thunder's own endpoint to reach another plugin (flag), a standalone program or a link to a different server (do not flag), or an address that cannot be resolved from the code (report downgraded to WARNING)
- **rule_87** (Subsystems instead of a provider plugin): search every file for `isConnectedToInternet`, `IsConnectedToInternet`, `getInternetConnectionState`, `onInternetStatusChange`, `onConnectionStatusChanged`, `"org.rdk.Network`, `"org.rdk.NetworkManager`, `INetworkManager`, and activation checks on a provider callsign — for each, decide whether the plugin uses the provider only to learn availability (suggest a `precondition` / `IsActive()` on the subsystem; RDK NetworkManager provides `INTERNET` only) or uses real provider features (do not flag); also check that every `ISubSystem::Set(X)` call has X in the plugin's `Metadata<>` Controls
- **rule_88** (Acquired-but-unused COM interfaces): list every COM interface member the plugin stores (results of `QueryInterface<`, `QueryInterfaceByCallsign<`, `Root<`, `Acquire<`) and every read of it — flag each one whose only uses are a nullptr check and `Release()`; for each `QueryInterface<T>()` on an object whose class is in the reviewed code (e.g. the `Root<>()` implementation), check that class's interface map really contains T (e.g. `QueryInterface<PluginHost::IPlugin>()` on a non-plugin implementation always returns nullptr)
- **rule_89** (Mutex unlocked only by the locking thread): search every file for `std::mutex`, `std::recursive_mutex`, `pthread_mutex_`, `CriticalSection`, `.unlock(` and `.Unlock(` — for every lock, find each matching unlock and check whether it can run on another thread (inside a lambda/completion handler, timer, WorkerPool job, notification, or after the locking function has returned); flag each one, and flag comments claiming `std::mutex` may be unlocked from another thread
- **rule_90** (Single Root() with complete OOP handling): search every file for `->Root<` — if there is more than one call that can run in the same activation, or several calls share one connection-id variable, flag it; for any `Root<` use, check that the class implements `RPC::IRemoteConnection::INotification` and `Initialize()` calls `service->Register()` with it (a `Deactivated()` method alone is never called), and that `Deinitialize()` terminates every connection; evaluate this even when the plugin's config is in-process today
- **rule_91** (No activating other plugins): search every file for `->Activate(`, `QueryInterfaceByCallsign<PluginHost::IShell>`, `ILifeTime`, `activatePlugin`, `"activate"` and `Controller.1` — follow each helper into its definition, and flag every path that starts another plugin over COM-RPC or JSON-RPC (not the plugin's own IShell, not a JSON-RPC method the plugin registers under that name); note whether it is reached from `Initialize()` and whether the caller waits without a timeout
---

## CRITICAL FILE SCOPING RULES

- **Phase 1** (Module Structure) applies ONLY to `Module.h` and `Module.cpp` - never to the main plugin class files
- **Phase 3** (Class Registration) applies ONLY to the **main plugin class** (the one implementing `PluginHost::IPlugin`) - internal helper classes (Notification, Sink, Config, etc.) are explicitly excluded

---

## Contextual Judgment (JUDGE step)

**CRITICAL: The JUDGE step is ONLY allowed AFTER the verification logic produces a "No" answer. You MUST run the verification steps from the YAML first and get an explicit Yes/No before deciding PASS or FAIL. Never shortcut to PASS based on a quick impression — complete ALL verification logic steps before making any judgment.**

**CRITICAL: Downgrade ≠ Discard.** A downgraded finding MUST still appear in the report at its reduced severity. Never silently drop a finding that genuinely violates a rule — even if the developer's approach is reasonable, report it at the lower level so the developer is aware of the trade-off. Only discard when the rule's concern is entirely absent from the code (true false positive: the code is factually correct and the rule simply does not apply).

**Downgrade evidence requirement:** When downgrading severity, the `reasoning` field MUST cite the specific `[File:line]` that provides the mitigating evidence. Abstract reasoning without a code citation is NOT sufficient grounds for a downgrade — if you cannot point to a specific line, do not downgrade.

Severity is **never escalated** above the YAML-defined level. Downgrade one severity level when the developer's approach is valid in context — but always report the finding at the reduced level; never silently discard it. **The JUDGE step can never produce a PASS result — it can only downgrade severity.** If verification logic says "No", the finding must appear in the report at some severity level. Only omit a finding entirely when the rule's concern is factually absent from the code (the code is genuinely correct and the rule simply does not apply — this is a true skip, not a JUDGE outcome). The `reasoning` field is **required** when severity is downgraded; omit it when no downgrade occurs.

```yaml
rule_id: rule_17
status: SUGGESTION          # downgraded from VIOLATION
severity: violation
question: "Is AddRef() called on the stored IShell* pointer immediately after assignment in Initialize()?"
answer: "No"
extracted_code: |
  [Dictionary.cpp:45] _service = service;
  [Dictionary.cpp:46] // AddRef not called here - service pointer is used locally only
violation_line: "[Dictionary.cpp:45]"
citation: "[Dictionary.cpp:45] IShell* assigned without AddRef()"
fix: "_service->AddRef(); // add immediately after _service = service;"
reasoning: "The rule exists to prevent dangling pointers when the IShell* is stored across calls. In this plugin, _service is used only within Initialize() and does not persist - it is not a true member field storing the pointer for later use. The developer's approach is valid in this context with no residual lifetime risk."
```

```yaml
rule_id: rule_06
status: WARNING
severity: warning
question: "Is nullptr used exclusively - no NULL as a pointer value in code?"
answer: "No"
extracted_code: |
  [Dictionary.cpp:108] IPlugin* plugin = NULL;
violation_line: "[Dictionary.cpp:108]"
citation: "[Dictionary.cpp:108] NULL used as null pointer - NULL vs nullptr"
fix: "IPlugin* plugin = nullptr;"
reasoning:   # omit if no severity downgrade
```

---

## Exemption Check (runs AFTER the JUDGE step, on every rule)

This runs once per rule, immediately after its effective status (PASS/SKIP/VIOLATION/WARNING/
SUGGESTION) has been finalized by the JUDGE step above — never before, and never as a substitute for
running the rule.

- **PASS or SKIP** → no exemption logic applies. Report as normal.
- **VIOLATION / WARNING / SUGGESTION, rule is NOT in the Step 1b exemption lookup for `{PluginName}`**
  → report as normal, in the Issue Summary and Detailed Findings, exactly as today.
- **VIOLATION / WARNING / SUGGESTION, rule IS exempted for `{PluginName}`** → reclassify `status` as
  `EXEMPT`. Do **not** place this finding in the Issue Summary table or the main Detailed Findings.
  Instead route it to the **Exempted Findings** section (chat output and HTML report — see below) as a
  single short table row (rule, status, file, line, a one-line plain-English issue description) — no
  expanded detail block. Only an entry from the repository exemptions file can carry a `reason`; when
  it does, add it to the row (see Exempted Findings).

**This can only move a finding, never delete it.** A rule that would have failed and is exempted still
appears in the report — in Exempted Findings instead of Issue Summary. There is no code path that
causes an exempted violation to vanish from the output entirely.

---

## Output Format

### Chat Output - Brief Summary

In chat, provide a **concise summary table** of all issues found. Do NOT output full YAML blocks in chat - keep it brief and scannable:

```
## Thunder Plugin Review - {PluginName}

| Issue No. | Status | File | Line | Issue |
|-----------|--------|------|------|-------|
| 1 | ❌ VIOLATION | Dictionary.cpp | 45 | IShell* assigned without AddRef() |
| 2 | ⚠️ WARNING | Dictionary.cpp | 108 | NULL used as null pointer |
| 3 | 💡 SUGGESTION | Module.h | 1 | MODULE_NAME missing Plugin_ prefix |
```

Followed by a note pointing to the full report file.

### Chat Output Example

```
## Thunder Plugin Review - Dictionary

| Issue No. | Status | File | Line | Issue |
|-----------|--------|------|------|-------|
| 1 | ❌ VIOLATION | Dictionary.cpp | 45 | IShell* assigned without AddRef() |
| 2 | ⚠️ WARNING | Dictionary.cpp | 108 | NULL used as null pointer |
| 3 | 💡 SUGGESTION | Module.h | 1 | MODULE_NAME missing Plugin_ prefix |

📄 Full report: `PluginQualityAdvisor/Reports/plugin/Dictionary_2026-07-16.html`
```

### Status Symbols

**CRITICAL: Always use actual Unicode emoji characters, NEVER GitHub emoji shortcodes.**
- ❌ `VIOLATION` - blocking issue, must fix — use the character `❌` NOT `:x:`
- ⚠️ `WARNING` - should fix — use the character `⚠️` NOT `:warning:`
- 💡 `SUGGESTION` - optional improvement — use the character `💡` NOT `:bulb:`

GitHub shortcodes (`:x:`, `:warning:`, `:bulb:`) do NOT render in VS Code Markdown Preview and appear as raw text.

**🔕 EXEMPT** — reclassified from a real failure via a local exemption (see Exemption Check above).
Never shown in the main Issue Summary table; only in the Exempted Findings section.

End chat output with, **if there are no exempted findings**:
```
📄 Full report saved: PluginQualityAdvisor/Reports/plugin/{PluginName}_{YYYY-MM-DD}.html
   {N} issue(s) - {violations} violations, {warnings} warnings, {suggestions} suggestions
```

**If one or more findings were exempted**, add the exempted count:
```
📄 Full report saved: PluginQualityAdvisor/Reports/plugin/{PluginName}_{YYYY-MM-DD}.html
   {N} issue(s) - {violations} violations, {warnings} warnings, {suggestions} suggestions (+{E} exempted findings — see report)
```

**Always** end with, regardless of whether anything was exempted this run:
```
💬 To exempt a plugin finding, run: python PluginQualityAdvisor/exempt_manager.py --path <absolute path of the plugin repository> add {rule_id} --scope {PluginName}
```

---

## Key Advantages

- **Targeted:** Bounded questions focus analysis on specific constructs, reducing missed findings
- **Fast:** One code block per checkpoint - no whole-file analysis per rule
- **Actionable:** Each failure has an exact line, an explanation, and a fix
- **Contextual:** Severity downgrade logic handles valid alternative approaches

## Important Notes

1. Load `thunder-plugin-rules.yaml` at the start of every review run - rules may have been updated
2. Never embed rule data in this prompt - always load from YAML at runtime
3. If a plugin is not found, search the entire workspace before asking the user
4. Total: 92 rules (rule_01 to rule_92), all sequential, all producing unified output
5. Rule IDs in reports use the format `rule_XX` - no phase prefixes

## Command Examples

```
/thunder-plugin-review Dictionary
/thunder-plugin-review NetworkControl
/thunder-plugin-review HdmiCecSink
/thunder-plugin-review Dictionary Dictionary.cpp
/thunder-plugin-review NetworkControl Module.h
```

---

## Step 6 - Generate HTML Report

After reporting all results in chat, generate an HTML report file with clickable navigation and syntax-highlighted code blocks.
**File path:** `PluginQualityAdvisor/Reports/plugin/{PluginName}_{YYYY-MM-DD}.html`

- Create `PluginQualityAdvisor/Reports/plugin/` if it does not exist
- Never overwrite an existing file - append `_2`, `_3` etc. if a file with that name already exists

**Git Metadata (run before generating the report):**  
Run the following commands in the plugin's git root to populate the report header fields:
- Repo URL: `git remote get-url origin`
- Branch: `git rev-parse --abbrev-ref HEAD`
- Commit SHA: `git rev-parse --short HEAD`
If git is unavailable, use `unknown`.

**HTML shell (wrap the entire report content in this):**

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Thunder Plugin Review - {PluginName}</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/cmake.min.js"></script>
<script>hljs.highlightAll();</script>
<style>
  body { font-family: sans-serif; max-width: 1100px; margin: 40px auto; padding: 0 20px; color: #24292f; line-height: 1.6; }
  h1 { border-bottom: 2px solid #d0d7de; padding-bottom: 10px; }
  h2 { border-bottom: 1px solid #d0d7de; padding-bottom: 6px; margin-top: 40px; }
  h3 { margin-top: 30px; }
  table { border-collapse: collapse; width: 100%; margin: 16px 0; }
  th, td { border: 1px solid #d0d7de; padding: 8px 12px; text-align: left; }
  th { background: #f6f8fa; font-weight: 600; }
  tr:nth-child(even) { background: #f6f8fa; }
  pre { background: #f6f8fa; border: 1px solid #d0d7de; border-radius: 6px; padding: 16px; overflow-x: auto; }
  code { font-family: monospace; font-size: 13px; }
  p > code { background: #eef0f3; padding: 2px 5px; border-radius: 3px; }
  .back-link { font-size: 13px; color: #0969da; }
  hr { border: none; border-top: 1px solid #d0d7de; margin: 30px 0; }
</style>
</head>
<body>
<!-- report content here -->
</body>
</html>
```

### Report Template

```markdown
# Thunder Plugin Review - {PluginName}

**Date:** {YYYY-MM-DD}  
**Plugin:** {PluginName}  
**Repo:** {plugin-repo-url}  
**Branch:** {plugin-branch} | **Commit:** {plugin-sha}  
**Total Rules:** 92 | **Passed:** N | **Failed:** N | **Skipped:** N | **Exempted:** N

---

## Issue Summary

| Issue No. | Status | Rule | File | Line | Issue |
|-----------|--------|------|------|------|-------|
| 1 | ❌ VIOLATION | [rule_17 - AddRef on IShell*](#issue-1) | Dictionary.cpp | 45 | IShell* assigned without AddRef() |
| 2 | ⚠️ WARNING | [rule_06 - NULL vs nullptr](#issue-2) | Dictionary.cpp | 108 | NULL used as null pointer |
| 3 | 💡 SUGGESTION | [rule_01 - MODULE_NAME Prefix](#issue-3) | Module.h | 1 | MODULE_NAME missing Plugin_ prefix |

---

## Detailed Findings

### Issue 1

**rule_17 - AddRef on IShell***  
**Status:** ❌ VIOLATION | **File:** `Dictionary.cpp` | **Line:** 45

**What's wrong:**  
The `IShell*` pointer is stored as a member variable without calling `AddRef()`. This can lead to a dangling pointer if the framework releases the object while the plugin still holds a reference.

**Code found:**
```

// Dictionary.cpp:45
_service = service;
// AddRef() not called - pointer may become dangling
```

**Fix:**

```cpp
_service = service;
_service->AddRef();  // prevent dangling pointer
```

---

### Issue 2

**rule_06 - NULL vs nullptr**  
**Status:** ⚠️ WARNING | **File:** `Dictionary.cpp` | **Line:** 108

**What's wrong:**  
C++ code should use `nullptr` instead of the C macro `NULL` for null pointer values. `nullptr` is type-safe and avoids ambiguity with integer 0.

**Code found:**

```cpp
// Dictionary.cpp:108
IPlugin* plugin = NULL;
```

**Fix:**

```cpp
IPlugin* plugin = nullptr;
```

---

### Issue 3

**rule_01 - MODULE_NAME Plugin_ Prefix**  
**Status:** 💡 SUGGESTION | **File:** `Module.h` | **Line:** 1

**What's wrong:**  
The `MODULE_NAME` macro should use the `Plugin_` prefix convention for consistency across Thunder plugins.

**Code found:**

```cpp
// Module.h:1
#define MODULE_NAME Dictionary
```

**Fix:**

```cpp
#define MODULE_NAME Plugin_Dictionary
```

```

---

## Skipped Rules

| Rule | Reason |
|------|--------|
| rule_32 - OOP Connection Termination | Plugin is in-process (no PLUGIN_MODE = "Local" in CMakeLists.txt and no outofprocess = true in .conf.in) |
| rule_33 - connectionId Checked | Plugin is in-process |
| rule_34 - Configuration Class | No .conf.in file present |

---

## Exempted Findings

*Only present if one or more rules failed AND are exempted for {PluginName} in
`Exemptions/thunder-plugin-exemptions.local.yaml` or in the repository's `Exemptions/thunder-plugin-exemptions.yaml`. Omit this entire section if there are none — do not
show an empty table.*

**Table only — no per-finding detail blocks, no "What's wrong"/"Code found"/"Fix" expansion, and no
Exemption Reason column**. When the exemption has a `reason` (repository file only), append ` (reason: <reason>)` to the Issue column. Keep each row to one short line:

| Rule | Status | File | Line | Issue |
|------|--------|------|------|-------|
| rule_39 - #pragma once | 🔕 EXEMPT (would be 💡 SUGGESTION) | Module.h | 1 | Legacy include guard instead of #pragma once |
| rule_06 - NULL vs nullptr | 🔕 EXEMPT (would be ⚠️ WARNING) | Dictionary.cpp | 108 | NULL used as null pointer |

The **Issue** column is a short, single-line plain-English description of what's wrong — the same
level of brevity as the main Issue Summary table's Issue column, not a restatement of the rule name.
```

### Report Generation Rules

**CRITICAL — numbering order (read this before assigning any Issue No.):** Issue numbers MUST be
assigned **after** sorting, never during rule evaluation. The correct sequence is:
1. Evaluate all 92 rules and collect every non-exempted failure (VIOLATION/WARNING/SUGGESTION), in
   whatever order they were checked (typically rule_01 → rule_92).
2. **Sort that entire collected list by severity — VIOLATIONS first, then WARNINGS, then SUGGESTIONS**
   — before writing anything to the report.
3. **Only then** walk the sorted list top to bottom and assign `Issue 1`, `Issue 2`, `Issue 3`, ...
   sequentially, in that final sorted order.
Do NOT number a finding at the moment it is discovered during evaluation and then reorder the rows by
severity afterward — that produces a summary table whose visible Issue No. column is a scrambled
subsequence (e.g. `2, 4, 5, 7...`) instead of `1, 2, 3...`, because the numbers were frozen before the
sort. The Issue No. in the summary table, the `#issue-N` anchor, the Rule-column link, and the
`### Issue N` detail heading for a given finding MUST always be the same N, computed once from the
final sorted position — never four numbers that drift apart.

- Each issue in the summary table links to its detailed section via the Rule column using `[rule_XX - Name](#issue-N)` anchors
- Each detailed section heading uses `### Issue N` (creates the `#issue-n` anchor automatically)
- Each detailed section must end with a back-link to the summary table: `[\u2B06 Back to Issue Summary](#issue-summary)` — this allows readers to click back to the table after reading a finding
- The rule ID and name appear as bold text on the first line under the heading (e.g. `**rule_17 - AddRef on IShell***`)
- **"What's wrong"** must be a plain-English explanation a junior developer can understand - not just restating the rule name
- **"Code found"** must show the actual code from the plugin with file:line comment
- **"Fix"** must show the corrected code with a brief comment explaining the change
- If severity was downgraded (JUDGE step), add a **"Note:"** paragraph after the fix explaining why
- After Detailed Findings, include a **Skipped Rules** table listing rules that were not applicable and why
- After Skipped Rules, include an **Exempted Findings** section for any rule that failed but is exempted for `{PluginName}` (see Exemption Check) — a table only, one short row per finding (rule, status, file, line, one-line issue description); no per-finding detail block, and no Exemption Reason column (a `reason` from the repository file goes at the end of the Issue column). Omit this section entirely if there are none — never render it empty
- Exempted findings are never counted in **Failed** in the header — they have their own **Exempted** count instead, and `Passed + Failed + Skipped + Exempted` must equal 92
- UTF-8 encoding, LF line endings

**If no blocking issues found and no exempted findings either** (a true clean run), generate:

```markdown
# Thunder Plugin Review - {PluginName}

**Date:** {YYYY-MM-DD}  
**Plugin:** {PluginName}  
**Repo:** {plugin-repo-url}  
**Branch:** {plugin-branch} | **Commit:** {plugin-sha}  
**Total Rules:** 92 | **Passed:** N | **Failed:** 0 | **Skipped:** N | **Exempted:** 0

✅ All rules passed - no issues found.
```

**If there are no blocking issues but one or more exempted findings exist**, still generate the full
Issue Summary heading with an empty/omitted table, but keep the Exempted Findings section — a run is
never "all clear" purely because nothing is currently blocking; the exempted findings remain visible.

**Post-generation message in chat** — same message defined in "Output Format" above (do not duplicate
a different version here): if there are no exempted findings,
```
📄 Full report saved:
   PluginQualityAdvisor/Reports/plugin/{PluginName}_{YYYY-MM-DD}.html
   {N} issue(s) - {violations} violations, {warnings} warnings, {suggestions} suggestions
```
if one or more findings were exempted, add the exempted count:
```
📄 Full report saved:
   PluginQualityAdvisor/Reports/plugin/{PluginName}_{YYYY-MM-DD}.html
   {N} issue(s) - {violations} violations, {warnings} warnings, {suggestions} suggestions (+{E} exempted findings — see report)
```
and always end with, regardless of whether anything was exempted this run:
```
💬 To exempt a plugin finding, run: python PluginQualityAdvisor/exempt_manager.py --path <absolute path of the plugin repository> add {rule_id} --scope {PluginName}
```

### Post-Generation Action

**CRITICAL: Write report via terminal to avoid VS Code editor buffer conflicts.**

1. **Write the file using terminal** — do NOT use create_file or file editing tools for the report. Use:

```powershell
   [System.IO.File]::WriteAllText("<full-path-to-report>.html", $content, [System.Text.UTF8Encoding]::new($false))
```

This bypasses VS Code's editor buffer which can overwrite content with an empty file.

2. **Verify the file is not empty** — after writing, check the file size:

```powershell
   (Get-Item "<full-path-to-report>.html").Length
```

If the size is 0, the write failed — retry once.

3. **Open in browser** — run VS Code command `simpleBrowser.show` with the file URI, or open the `.html` file directly in a browser. highlight.js renders syntax highlighting and anchor links work natively.

4. **Do NOT open the report in the VS Code editor** — the editor shows raw HTML. Always open in browser or Simple Browser preview.