# 🔍 PQA Rule Consistency Review

> **The question this review answers:** which PQA rules can give *different answers on the same code* from one run to the next, and what to change in the rules so they give one answer.

| | |
|---|---|
| 📄 **Rules file** | `ThunderTools/PluginQualityAdvisor/rules/thunder-plugin-rules.yaml` **v3.11.0** |
| 🔢 **Rules checked** | **92 of 92** (40 phase checkpoints, 52 holistic rules) |
| 🎯 **Scope** | Consistency only: wording, contradictions and overlaps that let runs disagree. Whether a finding is right or wrong is out of scope. |
| ✅ **How it was checked** | Every rule's question, steps and skip condition were read in full. Every rule quoted here is copied as-is from v3.11.0. Thunder behaviour was checked against Thunder `master` @ `7456f45` and ThunderNanoServices `master`. |

> [!NOTE]
> **Risk levels** 🔴 High · 🟡 Medium · 🟢 Low come from **reading the rule text**, not from measured rates.
> A rule is high risk when it relies on subjective words ("properly", "appropriate", "minimum", "hard", "sensitive", "e.g.") instead of concrete criteria (named API lists, FLAG / DO NOT FLAG lists, explicit SKIP / VIOLATION steps).
> "relevant" and "where applicable" were not counted: they come from the `review_method` text shared by every holistic rule.

---

## 📑 Contents

1. [Summary](#-1-summary)
2. [Rules with vague wording (15 rules)](#-2-rules-with-vague-wording)
3. [Rules that need a correction (7 rules)](#-3-rules-that-need-a-correction)
4. [Overlapping rules (3 overlaps)](#-4-overlapping-rules)
5. [Suggested order of work](#-5-suggested-order-of-work)
6. [Change log](#-6-change-log)

---

## 📊 1. Summary

Runs disagree for **three reasons**. Each has its own section:

| Reason | What happens | Section | How many |
|---|---|:-:|:-:|
| 🗯️ **Vague wording** | The rule leaves a word undefined, so each run draws the line in a different place | [2](#-2-rules-with-vague-wording) | 15 rules |
| ⚖️ **Rule needs a correction** | The rule contradicts itself, another rule or Thunder, or leaves one key decision open | [3](#-3-rules-that-need-a-correction) | 7 rules |
| 🔀 **Overlapping rules** | Two or three rules check the same code with different criteria, so one run passes what another fails | [4](#-4-overlapping-rules) | 3 overlaps |

### 🗯️ The 15 rules with vague wording

| Card | Rule | Name | The vague part | Risk |
|:-:|---|---|---|:-:|
| [2.1](#21) | **rule_57** | No Hard Inter-Plugin Dependencies | "**hard** dependency" is never defined; overlaps rules 79, 86, 87, 90, 91 | 🔴 |
| [2.2](#22) | **rule_65** | Security: Logging, Shell, Path, Error Exposure | "**sensitive**", "**unsanitized**", "**internal** error details"; 4 checks in one rule | 🔴 |
| [2.3](#23) | **rule_60** | Lock Scope Minimized | "held for the **minimum** time necessary" | 🔴 |
| [2.4](#24) | **rule_45** | Handlers Must Not Block | Its own "blocking" list, different from rule_59's and rule_83's | 🔴 |
| [2.4](#24) | **rule_59** | IPlugin::INotification Callbacks Must Not Block | "mutex acquisitions that **could be contended**" | 🔴 |
| [2.5](#25) | **rule_64** | ASSERT Only for Programmer Invariants | "conditions that can **legitimately** occur at runtime" | 🔴 |
| [2.6](#26) | **rule_68** | No Deprecated JSON-RPC APIs | "**e.g.** the legacy Register overloads", with no list | 🔴 |
| [2.7](#27) | **rule_63** | hresult Return Values Checked | "errors handled **appropriately**" | 🔴 |
| [2.8](#28) | **rule_42** | Observer Locking | "**appropriate** locking" | 🔴 |
| [2.8](#28) | **rule_47** | Shared State Protected by CriticalSection | "the **relevant** code paths": which threads, which members? | 🔴 |
| [2.8](#28) | **rule_58** | JSON-RPC Handlers Are Re-entrant Safe | "**properly** locking shared state" | 🔴 |
| [2.9](#29) | **rule_48** | No Lock Held During Framework Callbacks | Framework calls given only as "**e.g.**" | 🔴 |
| [2.10](#210) | **rule_50** | File Descriptors / Sockets Wrapped in RAII | "prefer Thunder abstractions **wherever Thunder provides an equivalent**" | 🔴 |
| [2.11](#211) | **rule_41** | Reverse-Order Cleanup | Strict reverse order, or only where order matters? | 🔴 |
| [2.12](#212) | **rule_66** | Config Completeness and Resource Cleanup | "**properly** released" | 🟡 |

### ⚖️ The 7 rules that need a correction

| Priority | Card | Rule | The problem in one line |
|:-:|:-:|---|---|
| 🔴 Must | [3.1](#31) | **rule_80** Use ProxyType for COM Interface Parameters | Asks for `Core::ProxyType<T>` where Thunder's COM-RPC convention is a raw `IFoo*&` `/* @out */` |
| 🔴 Must | [3.2](#32) | **rule_53** Handler Registration Order | "`Unregister()` the **FIRST** operation": is a `TRACE` or a lock before it a violation? |
| 🔴 Must | [3.3](#33) | **rule_34** Startmode Declaration | Step 4 calls `autostart` "valid" for pre-5.0 plugins, yet says "downgrade to SUGGESTION" |
| 🔴 Must | [4.3](#43) | **rule_62** Deinitialize Pointer Safety | Part (1) repeats rule_08/rule_18; part (2) needs Thunder knowledge. Handled with its overlap. |
| 🟡 Should | [3.4](#34) | **rule_04** VARIABLE_IS_NOT_USED Accuracy | Does use inside `ASSERT` / `TRACE_L*` count as "use"? |
| 🟡 Should | [3.5](#35) | **rule_27** No Manual Deinitialize() in Initialize | Flag cleanup in `Initialize()` "**only if it causes incorrect behavior**" |
| 🟡 Should | [3.6](#36) | **rule_30** SinkType Pattern for Subscribers | The name says "SinkType", the steps never require it |

### 🔀 The 3 overlaps

| Card | Rules | The conflict in one line |
|:-:|---|---|
| [4.1](#41) | rule_45 ↔ rule_59 (↔ rule_47) | A callback that locks fails rule_59; a callback that doesn't lock fails rule_47 |
| [4.2](#42) | rule_41 ↔ rule_53 | The prompt runs rule_53's "Unregister first" check under rule_41's name |
| [4.3](#43) | rule_08 ↔ rule_18 ↔ rule_62 | One missing `= nullptr` is reported under up to three rule IDs |

### 📐 How this maps to the team's slide

| Rule type (slide) | Slide rate | Rules | Risk | What is needed |
|---|:---:|:---:|:---:|---|
| **Binary / structural** | ~98% | 31 | 🟢 | Nothing: already tight (includes rule_70, the single TRACE-only logging rule) |
| **Threshold / pairing** | ~92% | 24 | 🟢 / 🟡 | Small wording fixes |
| **Contextual judgment** | ~65–70% | 26 | 🔴 for 12 | Define the subjective words |
| **Broad design smell** | ~60–70% | 11 | 🔴 for rule_57 | Add concrete indicators |
| **Total** | | **92** | | |

> [!IMPORTANT]
> **The slide's two examples, checked against the YAML**
> - **"No heavy work in Initialize()" is rule_83. The fix the slide proposes is already in the YAML.** rule_83 says *"These are the only things that count as 'heavy work'"*, then lists `popen`/`system`/`fork`/`exec`, synchronous network calls, `sleep`/`usleep`/`sleep_for`, blocking D-Bus/GLib calls, waits with no timeout and large file scans. It also has a DO NOT FLAG list and an OOP `Configure()` procedure. Only the word "large" is still vague.
> - **"No hard inter-plugin dependency" is rule_57, the weakest rule in the file.** "Hard" is never defined, there is no FLAG list, and five newer, concrete rules overlap it. See [2.1](#21).

---

## 🗯️ 2. Rules with vague wording

Every card in this section has the same six parts:

| Part | What it gives |
|---|---|
| 📜 **Rule text** | The rule's full entry, copied as-is from v3.11.0 (unchanged for these 15 rules since v3.10.0) |
| 🎯 **What it is for** | The problem the rule tries to prevent, in plain words |
| 🔀 **Why runs differ** | What the wording leaves open |
| 🧪 **Example** | One piece of code and the different answers runs can give for it |
| 💡 **Suggested fix** | What to change, with YAML wording that can be pasted in |
| ✅ **After the fix** | The one answer the example should get |

All 15 are holistic rules. Apart from the `review_question`, they have only the shared `review_method` / `evidence_requirement` text and no FLAG / DO NOT FLAG lists, so the rule text shown is the whole rule.

<a id="21"></a>
<details open>
<summary><b>2.1 · rule_57 · No Hard Inter-Plugin Dependencies</b> · <code>warning</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_57"
    name: "No Hard Inter-Plugin Dependencies"
    severity: "warning"
    category: "inter_plugin_design"
    review_question: "Using semantic reasoning over all plugin interactions, does the plugin use the observer pattern and dynamic interface acquisition (QueryInterfaceByCallsign, IPlugin::INotification) for inter-plugin communication, rather than hard compile-time or startup-time dependencies on other specific plugins being present?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What it is for**
A plugin should keep working, or fail gracefully, when another plugin it talks to is missing, not started yet, or restarted. It should pick that plugin up when it appears (via `IPlugin::INotification::Activated()`), not assume it is always there.

**🔀 Why runs differ**
- Everything depends on the word **"hard"**, which is never defined. Is calling `QueryInterfaceByCallsign` in `Initialize()` "hard"? A hardcoded callsign? A `precondition` in the config? Each run draws the line somewhere else.
- The rule names `QueryInterfaceByCallsign` as the *good* pattern, so the same call can be read as "dynamic acquisition" (PASS) or as a "startup-time dependency" (FAIL), depending on where it is called.
- There is no FLAG or DO NOT FLAG list, so the model makes up its own criteria each time.
- Five newer rules check parts of the same thing in detail: rule_79 (No Hardcoded Plugin Callsigns), rule_86 (No RPC Client Loopback to Thunder), rule_87 (Use Subsystems Instead of a Provider Plugin), rule_90 (Single Root() Per Plugin With Complete OOP Handling) and rule_91 (No Activating Other Plugins). The same code can land under rule_57 on one run and rule_79 on the next.

**🧪 Example**: `Initialize()` calls `QueryInterfaceByCallsign<IFoo>("org.rdk.Foo")` and returns `"Foo not available"` when it gets `nullptr`.

| Run | Result |
|:-:|---|
| A | **FAIL** rule_57: "hard startup dependency" |
| B | **PASS** rule_57, **FAIL** rule_79: "hardcoded callsign" |
| C | **PASS**: "it checks for nullptr, so it is handled" |

**💡 Suggested fix**: replace "hard" with concrete signs, and send the overlapping cases to their own rules.

```yaml
FLAG (WARNING):
  1. Initialize() fails (returns a non-empty string) only because another plugin's interface is nullptr,
     while the plugin could instead wait for it via IPlugin::INotification::Activated().
  2. CMakeLists.txt links another PLUGIN's library, or the code includes another plugin's private headers
     (anything not under interfaces/).
  3. Another plugin's interface is acquired once in Initialize() and never re-acquired after that plugin
     restarts (no Deactivated()/Activated() handling).
DO NOT FLAG:
  - Optional use that tolerates nullptr and connects later on Activated().
  - Hardcoded callsigns (rule_79), JSON-RPC loopback (rule_86), availability checks (rule_87),
    Root()/OOP handling (rule_90), activating other plugins (rule_91): report those under their own rule.
```

**✅ After the fix**: **FAIL rule_57** (sign 1: activation fails only because Foo is not there yet). The hardcoded callsign is reported once, under rule_79.
</details>

<a id="22"></a>
<details>
<summary><b>2.2 · rule_65 · Security: Logging, Shell, Path, and Error Exposure</b> · <code>violation</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_65"
    name: "Security: Logging, Shell, Path, and Error Exposure"
    severity: "violation"
    category: "code_quality_security"
    review_question: "Using semantic reasoning over all logging, error reporting, and external command execution, does the plugin avoid: logging sensitive data (passwords, tokens, PII), executing shell commands with unsanitized input, exposing internal error details through JSON-RPC responses, and path traversal via external inputs?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What it is for**
Four separate security problems: secrets in logs, shell commands built from outside input, internal details leaking to API callers, and file paths that let a caller reach files outside the intended folder.

**🔀 Why runs differ**
- **Four checks in one question.** A run that finds one problem often stops there, so the four parts get uneven attention from run to run.
- Each part has an undefined word. "PII" is named but not defined: is a device serial number or MAC address PII? Is a value read from the config file **"unsanitized"**? Is an error code an **"internal error detail"**?
- The shell part overlaps rule_78 (No Process Spawning from Plugins, `violation`), so a `system()` call can land under either rule.

**🧪 Example**: `TRACE(Trace::Information, (_T("Token: %s"), token.c_str()))`, plus `system(("ping " + host).c_str())` where `host` comes from a JSON-RPC parameter.

| Run | Result |
|:-:|---|
| A | The token log only |
| B | The `system()` call only, under rule_78 |
| C | Both, under rule_65 |

**💡 Suggested fix**: split the rule into four checks (or four rules), each with its own trigger.

| Check | FLAG when | DO NOT FLAG |
|---|---|---|
| 🔑 Secrets in logs | Tokens, passwords, keys, `Authorization` headers, security-agent tokens or account IDs are passed to TRACE or any log | Logging that a token exists, or its length |
| 🐚 Shell injection | `system` / `popen` / `exec*` with a command built from a JSON-RPC parameter, config value or file content | Spawning itself: that stays under rule_78 |
| 📤 Error exposure | A JSON-RPC response contains `strerror()` text, file system paths, exception messages or raw library error strings | Returning a `Core::ERROR_*` code |
| 📁 Path traversal | A JSON-RPC parameter is used in `open` / `fopen` / `Core::File` without rejecting `..` and absolute paths | Paths built only from config or constants |

**✅ After the fix**: **two findings under rule_65**, on every run: secrets in logs (the token) and shell injection (`host` from JSON-RPC). The spawning itself is reported once, under rule_78.
</details>

<a id="23"></a>
<details>
<summary><b>2.3 · rule_60 · Lock Scope Minimized</b> · <code>suggestion</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_60"
    name: "Lock Scope Minimized"
    severity: "suggestion"
    category: "concurrency"
    review_question: "Using semantic reasoning over all locking patterns in the plugin, are all critical sections held for the minimum time necessary — covering only the actual shared state access, not blocking operations, callbacks, or I/O while holding the lock? Flag any pattern where the lock scope extends beyond the minimum shared-state window as a SUGGESTION and advise the developer to reconsider — either narrow the lock scope or confirm through careful analysis that the extended scope is safe and intentional."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What it is for**
While a lock is held, every other thread that needs it waits. Slow work inside the lock (I/O, calls to other plugins) slows the whole plugin and can cause deadlocks.

**🔀 Why runs differ**
- The rule names the real problems ("blocking operations, callbacks, or I/O"), but its trigger is much wider: **"any pattern where the lock scope extends beyond the minimum shared-state window"**. Almost every lock covers *some* line that could move outside, so the model decides each time whether that line matters.
- One run calls three extra assignments inside the lock "too wide"; another accepts them.

**🧪 Example**

```cpp
_adminLock.Lock();
_state = newState;
string name = BuildName(newState);   // cheap string work
_adminLock.Unlock();
```

| Run | Result |
|:-:|---|
| A | **SUGGESTION**: "`BuildName` does not need the lock" |
| B | **PASS**: "trivial work" |

**💡 Suggested fix**: flag only specific slow or risky work done **while the lock is held**.

```yaml
FLAG (SUGGESTION) only if, while the lock is held, the code does one of:
  file or socket I/O · sleep/usleep · a COM-RPC or JSON-RPC call (including Notify/events) ·
  iterating observers and calling them · Submit/Activate/Deactivate · waiting on an event, semaphore or condition variable
DO NOT FLAG: extra local computation, string building or container operations inside the lock.
Framework calls under a lock are rule_48: report them there, not here.
```

**✅ After the fix**: **PASS** (string building only).
</details>

<a id="24"></a>
<details>
<summary><b>2.4 · rule_45 and rule_59 · Notification handlers must not block</b> · <code>violation</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_45"
    name: "Handlers Must Not Block"
    severity: "violation"
    category: "concurrency"
    review_question: "Using semantic reasoning over all notification handler implementations (IPlugin::INotification callbacks, IRemoteConnection::INotification callbacks), do none of the handlers perform blocking operations (network calls, file I/O, sleep, synchronous waiting) on the framework's callback thread?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."

  - rule_id: "rule_59"
    name: "IPlugin::INotification Callbacks Must Not Block"
    severity: "violation"
    category: "concurrency"
    review_question: "Using semantic reasoning over all IPlugin::INotification callback implementations (Activated, Deactivated, Unavailable), do none of them block the calling thread — no synchronous waits, no mutex acquisitions that could be contended, no I/O?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What they are for**
Notification callbacks (`Activated()`, `Deactivated()`, `Unavailable()` and the `IRemoteConnection` events) run on Thunder's own threads. If a callback blocks, Thunder stalls and other plugins wait or deadlock.

**🔀 Why runs differ**
- **Two rules, two lists, one idea.** rule_45 covers `IPlugin::INotification` **and** `IRemoteConnection::INotification`, with "network calls, file I/O, sleep, synchronous waiting". rule_59 covers only `IPlugin::INotification` (a subset of rule_45), with "synchronous waits, mutex acquisitions that **could be contended**, I/O". rule_83 (No Heavy Work in Initialize) has a third, much more precise list.
- **"could be contended"** is a guess: almost every lock *could* be contended.
- The same `IPlugin::INotification` callback can be reported under rule_45, rule_59, or both.

**🧪 Example**: `Activated()` takes `_adminLock` briefly to update a member.

| Run | Result |
|:-:|---|
| A | **PASS** |
| B | **FAIL** rule_59: "mutex could be contended" |
| C | **FAIL** rule_45 and rule_59 |

**💡 Suggested fix**
1. Use **one definition of "blocking"**: rule_83's list (`popen`/`system`/`fork`/`exec`, synchronous network calls, `sleep`/`usleep`/`nanosleep`/`sleep_for`, blocking GDBus/GLib calls, waits on a condition variable or semaphore with no timeout, reading a large file or scanning a directory tree).
2. Add a clear exception:
   ```yaml
   NOT blocking: a Core::CriticalSection that only protects member reads/writes
   and is never held (by anyone) across one of the blocking operations above.
   ```
3. Make rule_59 the `IPlugin::INotification` case of rule_45 (or merge them), and say "report under rule_45 only". Details in [4.1](#41).

**✅ After the fix**: **PASS** under both rules (a short lock around a member update is not blocking).
</details>

<a id="25"></a>
<details>
<summary><b>2.5 · rule_64 · ASSERT Only for Programmer Invariants</b> · <code>warning</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_64"
    name: "ASSERT Only for Programmer Invariants"
    severity: "warning"
    category: "code_quality_security"
    review_question: "Using semantic reasoning over all ASSERT usages, is ASSERT used only for conditions that represent programmer errors (invariants that should never be false in correct code) and never for conditions that can legitimately occur at runtime (user input errors, network failures, missing configuration)?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What it is for**
Thunder's `ASSERT` (`Source/core/Trace.h`) aborts only in Debug builds (`__DEBUG__`), only logs in Production builds (`_THUNDER_PRODUCTION`), and is empty in plain Release builds. If it guards something that can really fail at runtime (a missing plugin, a bad file, bad user input), non-debug builds carry on with bad data and crash later.

**🔀 Why runs differ**
- **"conditions that can legitimately occur at runtime"** means the model must decide, for every `ASSERT`, whether the condition *can* happen. That often depends on framework guarantees outside the plugin's files. Example: `ASSERT(_service != nullptr)` inside `Deactivated()` is a true invariant, but a run that does not know Thunder's register/unregister guarantees reads it as a runtime check.
- Thunder code uses `ASSERT` in standard places, e.g. `ASSERT(_service == nullptr)` at the start of `Initialize()`: 48 source files in 41 plugin folders of ThunderNanoServices `master` do it (23 plugins, plus examples and tests). Some runs flag these, some don't.
- An `ASSERT` on the result of `Root<T>()` is also covered by rule_20 (Root<T>() nullptr Check, `violation`), so the same line can land under either rule.

**🧪 Example**: `_impl = service->Root<IFoo>(_connectionId, 2000, _T("FooImpl")); ASSERT(_impl != nullptr);`

| Run | Result |
|:-:|---|
| A | **FAIL**: "Root() can fail at runtime" |
| B | **PASS**: "the developer asserts an expectation" |

**💡 Suggested fix**: give closed lists.

```yaml
FLAG: ASSERT used as the ONLY check on the result of QueryInterfaceByCallsign, Root<T>() (also rule_20),
      fopen/open/socket, JSON/config parsing, a JSON-RPC parameter, or any external library call
      (these can fail at runtime and must be handled with an if + error).
DO NOT FLAG:
  - ASSERT on the plugin's own state and invariants, e.g. ASSERT(_service == nullptr) at the start of Initialize().
  - ASSERT on a pointer the plugin sets before registering an observer and clears only after Unregister(),
    inside that observer's callbacks (e.g. ASSERT(_service != nullptr) in Deactivated()).
  - ASSERT placed in addition to a real if-check.
```

**✅ After the fix**: the example is **FAIL** (ASSERT is the only check on `Root<T>()`). `ASSERT(_service != nullptr)` inside `Deactivated()` is **PASS**.
</details>

<a id="26"></a>
<details>
<summary><b>2.6 · rule_68 · No Deprecated JSON-RPC APIs</b> · <code>violation</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_68"
    name: "No Deprecated JSON-RPC APIs"
    severity: "violation"
    category: "jsonrpc_compliance"
    review_question: "Using semantic reasoning over all JSON-RPC registration and dispatch code, are there no uses of deprecated JSON-RPC APIs (e.g. the legacy Register overloads replaced by typed versions, deprecated event dispatch patterns)?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What it is for**
Old JSON-RPC registration and event APIs will be removed in later Thunder versions, so plugins should move to the current ones in good time.

**🔀 Why runs differ**
- The rule only says **"e.g. the legacy Register overloads … deprecated event dispatch patterns"**. There is no list.
- The model has to remember which Thunder APIs are deprecated. That memory is incomplete and may be out of date, and different runs "remember" different APIs.
- Thunder itself does not mark any `Register` overload as deprecated. In Thunder `master` (`7456f45`) the JSON-RPC headers mark only:
  - `Core::JSONRPC` … `ToCamelCase()` (`Source/core/JSONRPC.h:668`, `DEPRECATED`)
  - `PluginHost::JSONRPCErrorAssessor` (`Source/common/JSONRPC.h:1940` and `:1967`, `class EXTERNAL DEPRECATED`)
  - the old string-parameter form of the built-in `exists` call (`Source/common/JSONRPC.h:874`, "DEPRECATED signature"), which Thunder handles internally and is not plugin code

  So the rule's own example points at something Thunder does not mark as deprecated.

**🧪 Example**: a plugin uses `Register<JsonObject, JsonObject>("method", &Plugin::handler, this)`.

| Run | Result |
|:-:|---|
| A | **FAIL**: "legacy untyped Register" |
| B | **PASS**: "this is a valid Register overload" |

**💡 Suggested fix**
1. Put an explicit list in the YAML. Start from what Thunder actually marks, and let the team add what it has decided to retire for its target version:
   ```yaml
   DEPRECATED JSON-RPC APIs (Thunder R5.x):
     - PluginHost::JSONRPCErrorAssessor<...>  → <replacement, decided by the team>
     - Core::JSONRPC ... ToCamelCase()        → <replacement, decided by the team>
     - <team additions: API → replacement>
   FLAG ONLY APIs on this list. Do not flag anything else as deprecated.
   ```
2. Until the list exists, lower the severity to `suggestion`, so a guess does not become a violation.

**✅ After the fix**: the example is **PASS** (that `Register` overload is not on the list). A plugin deriving from `JSONRPCErrorAssessor` is **FAIL**.
</details>

<a id="27"></a>
<details>
<summary><b>2.7 · rule_63 · hresult Return Values Checked</b> · <code>violation</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_63"
    name: "hresult Return Values Checked"
    severity: "violation"
    category: "com_safety"
    review_question: "Using semantic reasoning over all COM interface method calls, are return values of Core::hresult-returning methods checked and errors handled appropriately — not silently discarded?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What it is for**
COM methods report failure through their `Core::hresult` return value. If the caller ignores it, the plugin carries on as if the call worked.

**🔀 Why runs differ**
- **"errors handled appropriately"** is not defined. Does logging the error count? `VARIABLE_IS_NOT_USED`? A comment saying "ignored on purpose"?
- Cleanup calls in `Deinitialize()` (`Unregister`, `Release`) are almost never checked. Some runs flag them, some don't.

**🧪 Example**: in `Deinitialize()`, `_impl->Unregister(&_notification);` with the result ignored.

| Run | Result |
|:-:|---|
| A | **FAIL**: "hresult discarded" |
| B | **PASS**: "cleanup, nothing to do on failure" |

**💡 Suggested fix**: write the policy down.

```yaml
An hresult is handled when it is compared with Core::ERROR_NONE and then:
  propagated to the caller, OR logged with TRACE(Trace::Error, ...), OR explicitly ignored with a comment.
DO NOT FLAG: Unregister()/Release() results in Deinitialize() (nothing useful can be done there).
```

**✅ After the fix**: **PASS** (an `Unregister()` result in `Deinitialize()`).
</details>

<a id="28"></a>
<details>
<summary><b>2.8 · rule_42, rule_47 and rule_58 · Protecting shared data between threads</b> · <code>violation</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_42"
    name: "Observer Locking"
    severity: "violation"
    category: "concurrency"
    review_question: "Using semantic reasoning over the notification observer pattern implementation, are observer lists protected by appropriate locking when iterated and when observers are added/removed, to prevent data races?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."

  - rule_id: "rule_47"
    name: "Shared State Protected by CriticalSection"
    severity: "violation"
    category: "concurrency"
    review_question: "Using semantic reasoning over the relevant code paths, is every member variable accessed from both the main thread and notification callbacks protected by a Core::CriticalSection lock?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."

  - rule_id: "rule_58"
    name: "JSON-RPC Handlers Are Re-entrant Safe"
    severity: "violation"
    category: "concurrency"
    review_question: "Using semantic reasoning over all JSON-RPC handler implementations and shared state they access, are all handlers safe for concurrent invocation — either accessing only local state or properly locking shared state?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What they are for**
A Thunder plugin runs code on several threads at once: JSON-RPC calls, notification callbacks and WorkerPool jobs. If two threads use the same member without a lock, data gets corrupted or the plugin crashes.

| Rule | Protects |
|---|---|
| rule_42 | The **observer list** (register, unregister, iterate) |
| rule_47 | Members shared between the **"main thread" and notification callbacks** |
| rule_58 | Members used by **JSON-RPC handlers**, which can run at the same time |

**🔀 Why runs differ**
- **"appropriate locking"**, **"properly locking"** and **"the relevant code paths"** are not defined. Is `std::atomic` enough? Is a member written only in `Initialize()` and only read afterwards safe?
- rule_47 talks about **"the main thread"**, but a plugin has no single main thread: `Initialize()`/`Deinitialize()`, JSON-RPC handlers, callbacks and WorkerPool jobs can all run on different threads. rule_47 also accepts only `Core::CriticalSection`, while rule_42 and rule_58 accept any "appropriate" lock.
- The model must work out which code runs on which thread. If it misses a path, the result changes.
- The three rules overlap: one unprotected member can land under 42, 47 or 58.

**🧪 Example**: `_currentVolume` is written in a JSON-RPC `setVolume` handler and read in a notification callback, with no lock.

| Run | Result |
|:-:|---|
| A | **FAIL** rule_58 |
| B | **FAIL** rule_47 |
| C | **PASS**: "int writes are atomic on this platform" |

**💡 Suggested fix**: name the threads, give one test, and give each rule one owner.

```yaml
Threads to consider: JSON-RPC handler threads (several, concurrently) · IPlugin::INotification and
  IRemoteConnection callbacks · WorkerPool jobs · threads the plugin creates · Initialize()/Deinitialize().
FLAG: a member WRITTEN on one of these threads and read or written on another, without the same
  Core::CriticalSection (or std::atomic for a single scalar) around both accesses.
DO NOT FLAG: members written only in Initialize() before any thread or handler can run, and read-only afterwards.
Owner: rule_42 = observer lists · rule_47 = callback paths · rule_58 = JSON-RPC handler paths (report once).
```

**✅ After the fix**: **FAIL, under rule_58 only** (written by a JSON-RPC handler, read by a callback, no lock).
</details>

<a id="29"></a>
<details>
<summary><b>2.9 · rule_48 · No Lock Held During Framework Callbacks</b> · <code>suggestion</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_48"
    name: "No Lock Held During Framework Callbacks"
    severity: "suggestion"
    category: "concurrency"
    review_question: "Using semantic reasoning over all lock acquisition and framework callback invocations, are any locks held at the point where the plugin calls back into the Thunder framework (e.g. service->Submit(), Activate(), Deactivate(), or notification dispatch)? Holding a lock across such a call risks deadlock if the framework re-enters the plugin on the same thread while the lock is still owned. Flag any such pattern as a SUGGESTION and advise the developer to reconsider: either release the lock before the framework call, or verify through careful analysis that re-entrancy on that code path is impossible."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure, citing the lock acquisition site and the framework call made while the lock is held."
```

**🎯 What it is for**
If the plugin calls into Thunder while holding its own lock, Thunder may need to call back into the plugin, and that callback needs the same lock. If the callback runs on another thread while the plugin waits for Thunder, the plugin deadlocks.

**🔀 Why runs differ**
- Framework calls are given only as **"e.g. Submit(), Activate(), Deactivate(), or notification dispatch"**. Is `Register()` a framework call? A call to another plugin's interface?
- **The stated reason is not quite right for Thunder.** `Core::CriticalSection` is a recursive mutex (`Source/core/Sync.cpp:168`, `PTHREAD_MUTEX_RECURSIVE`), so re-entry *on the same thread* does not deadlock. The real risk is a callback on **another** thread that needs the lock while the plugin thread is blocked in the framework call. A run that knows this may PASS same-thread cases the rule text says to flag.
- It overlaps rule_60, so the same lock can land under either.

**🧪 Example**: the plugin holds `_adminLock` while calling `_service->Register(&_notification)`.

| Run | Result |
|:-:|---|
| A | **SUGGESTION** rule_48 |
| B | **SUGGESTION** rule_60 |
| C | **PASS**: "Register is not a callback" |

**💡 Suggested fix**: give a closed list, correct the reason, and split the work with rule_60.

```yaml
Framework calls: Submit · Activate · Deactivate · Notify / event dispatch · Register/Unregister on IShell
  or on another plugin's interface · any COM-RPC call to another plugin · Root<T>().
Reason: the call may block until a callback into this plugin has run on ANOTHER thread; if that callback
  needs the same lock, both threads wait forever. (Core::CriticalSection is recursive, so same-thread
  re-entry alone is not the problem.)
rule_48 = a lock held across one of these calls. rule_60 = every other slow operation under a lock.
```

**✅ After the fix**: **SUGGESTION, under rule_48 only** (`Register` on IShell is on the list).
</details>

<a id="210"></a>
<details>
<summary><b>2.10 · rule_50 · File Descriptors / Sockets Wrapped in RAII</b> · <code>violation</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_50"
    name: "File Descriptors / Sockets Wrapped in RAII"
    severity: "violation"
    category: "resource_management"
    review_question: "Using semantic reasoning over resource management, are all file descriptors, sockets, and OS handles wrapped in RAII types or explicitly closed in Deinitialize() — never leaked? More broadly, prefer Thunder-provided abstractions (Core::DataElementFile, Core::SocketPort, etc.) over raw system calls (open, socket, fopen) wherever Thunder provides an equivalent."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What it is for**
A file or socket that is opened and never closed is a leak. Over time the process runs out of file descriptors.

**🔀 Why runs differ**
- The first half ("never leaked") is clear and checkable.
- The second half, **"prefer Thunder abstractions wherever Thunder provides an equivalent"**, is open-ended. It turns a leak check into a style opinion, and runs differ on which raw calls "have an equivalent" ("etc.").
- Because the rule is a **violation**, that style opinion becomes a violation on some runs.
- "explicitly closed **in Deinitialize()**" does not cover a file opened and closed inside one function, so runs differ on whether a local `fopen`/`fclose` pair is acceptable.

**🧪 Example**: a plugin uses `fopen` … `fclose` correctly, on every path, inside one function.

| Run | Result |
|:-:|---|
| A | **PASS**: no leak |
| B | **FAIL**: "use Core::File instead" |

**💡 Suggested fix**: separate the leak check from the style advice.

```yaml
VIOLATION: an fd/socket/handle that is not closed on some path (including error paths and Deinitialize()).
SUGGESTION (separate check): raw call that has a Thunder alternative:
  open/fopen → Core::File / Core::DataElementFile · socket → Core::SocketPort · std::thread → WorkerPool (rule_74)
```

**✅ After the fix**: **no violation**. At most a **SUGGESTION** to use `Core::File`.
</details>

<a id="211"></a>
<details>
<summary><b>2.11 · rule_41 · Reverse-Order Cleanup</b> · <code>violation</code> · 🔴</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_41"
    name: "Reverse-Order Cleanup"
    severity: "violation"
    category: "lifecycle_integrity"
    review_question: "Using semantic reasoning over Initialize() and Deinitialize(), does Deinitialize() release resources in reverse order of how they were acquired in Initialize()?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What it is for**
`Deinitialize()` should undo `Initialize()` in reverse order, so nothing is released while something else still uses it.

**🔀 Why runs differ**
- The YAML does not say whether **strict** reverse order is required, or only order where it **matters**. The prompt's completeness sweep (`thunder-plugin-review.prompt.md:135`) says *"verify `Deinitialize()` releases in strict reverse"*. Runs that follow the sweep flag any swap; runs that reason from the rule text accept a harmless swap of independent resources.
- It overlaps rule_53, which requires `service->Unregister()` to be *"the FIRST operation performed in Deinitialize()"*. The prompt's rule_41 line also ends with *"`service->Unregister()` must be FIRST"*, so a late `Unregister` can land under either rule. Details in [4.2](#42).

**🧪 Example**: `Initialize()` creates A, then B (independent of each other). `Deinitialize()` releases A, then B.

| Run | Result |
|:-:|---|
| A | **FAIL**: "not reverse order" |
| B | **PASS**: "independent resources, order does not matter" |

**💡 Suggested fix**: flag only harmful order, and leave `Unregister` to rule_53.

```yaml
FLAG: a resource released earlier in Deinitialize() is still USED by something released later
      (e.g. the implementation released while its notification is still registered on it).
DO NOT FLAG: different order of independent resources.
service->Unregister() being first is rule_53: report it there.
Prompt (line 135): change "strict reverse" to "dependency order" and remove "service->Unregister() must be FIRST" from the rule_41 line.
```

**✅ After the fix**: **PASS** (A and B are independent).
</details>

<a id="212"></a>
<details>
<summary><b>2.12 · rule_66 · Config Completeness and Resource Cleanup</b> · <code>warning</code> · 🟡</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_66"
    name: "Config Completeness and Resource Cleanup"
    severity: "warning"
    category: "code_quality_security"
    review_question: "Using semantic reasoning over the Config class and Initialize(), are all configuration fields registered with Add() in the Config constructor, and are all resources acquired based on configuration values properly released in Deinitialize()?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What it is for**
Two things: every field of the plugin's Config class must be registered with `Add()` (otherwise it is never read from the config file), and anything created from config values must be cleaned up.

**🔀 Why runs differ**
- The first half is clear and checkable.
- The second half, **"properly released"**, does not say what counts as a resource acquired "based on configuration values". It also repeats rule_43 (AddRef/Release Balance), rule_50 (File Descriptors / Sockets), rule_61 (Plugin Threads Joined in Deinitialize) and rule_49 (Worker Jobs Safe After Deinitialize), so findings move between rules.

**🧪 Example**: a thread count is read from config, and that many WorkerPool jobs are started.

| Run | Result |
|:-:|---|
| A | **FAIL** rule_66: "jobs not revoked" |
| B | **FAIL** rule_49 |
| C | **PASS** rule_66: "only config completeness is relevant" |

**💡 Suggested fix**
1. Keep the Config `Add()` check as the main point of this rule:
   ```yaml
   FLAG: a Core::JSON member of the Config class that is not passed to Add() in the Config constructor.
   ```
2. For cleanup, point to the existing rules instead of checking again: files and sockets → rule_50 · threads → rule_61 · WorkerPool jobs → rule_49 · interfaces → rule_43.

**✅ After the fix**: reported once, under **rule_49** (if the jobs are not revoked). rule_66 is **PASS** as long as every Config field is registered.
</details>

---

## ⚖️ 3. Rules that need a correction

These rules are narrower than the ones in section 2, but each still lets runs disagree. They are grouped by priority:

| Priority | Meaning | Rules |
|---|---|---|
| 🔴 **Must change** | The rule contradicts itself, another rule, or how Thunder works, so runs on the same code can give opposite answers | rule_80, rule_53, rule_34, and rule_62 (handled in [4.3](#43)) |
| 🟡 **Should change** | A `violation` rule that still leaves one judgment call and applies often | rule_04, rule_27, rule_30 |

The cards use the same layout as section 2.

<a id="31"></a>
<details open>
<summary><b>3.1 · rule_80 · Use ProxyType for COM Interface Parameters</b> · <code>warning</code> · 🔴 Must change</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_80"
    name: "Use ProxyType for COM Interface Parameters"
    severity: "warning"
    category: "com_safety"
    review_question: "Using semantic reasoning over all COM interface method signatures and implementations, when a method returns or accepts a COM interface pointer as an out-parameter, is Core::ProxyType<T> used to ensure reference-counted lifetime management? Returning a bare COM interface pointer from a method without ProxyType is a memory safety hazard — the caller may not know whether to AddRef or whether the pointer's lifetime is already managed."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**🎯 What it is for**
Clear ownership of interface pointers that a method hands out.

**🔀 Why runs differ**
- ❌ **The rule contradicts Thunder's COM-RPC convention.** Thunder interfaces return interfaces as a raw `IFoo*&` marked `/* @out */`: the callee hands out one reference and the caller `Release()`s it.
- ProxyStubGenerator supports only this form, and `Core::ProxyType` cannot cross COM-RPC.
- ThunderTools' own `thunder-interface-rules.yaml` gives `GetKeys(RPC::IStringIterator*& keys /* @out */)` as the **correct** form.
- Runs that follow rule_80's text flag correct `override`s of published interfaces; runs that know the convention pass them.

**🧪 Example**: a plugin implements a published `Exchange::` interface method that returns `IFoo*& foo /* @out */`.

| Run | Result |
|:-:|---|
| A | **WARNING**: "bare COM interface pointer without ProxyType" |
| B | **PASS**: "this is Thunder's COM-RPC out-parameter convention" |

**💡 Suggested fix**: reword the question.

> *"Interface pointers returned through COM-RPC interfaces use raw `IFoo*&` out-parameters marked `/* @out */`: the callee returns an AddRef'd reference and the caller must `Release()` it. Do **not** report `override`s of `Exchange::` / `RPC::` interface methods. Check instead that callers `Release()` every interface they receive (on every path) and that implementations AddRef what they hand out. `Core::ProxyType<T>` applies to Thunder-internal objects, not to COM-RPC interface parameters."*

rule_43 and rule_56 already cover reference counting, so rule_80 can be limited to plugin-internal helper methods.

**✅ After the fix**: **PASS** (an `override` of a published interface method is not reported).
</details>

<a id="32"></a>
<details>
<summary><b>3.2 · rule_53 · Handler Registration Order in Initialize/Deinitialize</b> · <code>violation</code> · 🔴 Must change</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_53"
    name: "Handler Registration Order in Initialize/Deinitialize"
    severity: "violation"
    category: "jsonrpc_compliance"
    review_question: "Using semantic reasoning over Initialize() and Deinitialize(): (1) Are notification handlers registered AFTER the interfaces they observe are fully acquired and set up? (2) Is service->Unregister() the FIRST operation performed in Deinitialize() — before any resource release, interface release, or state teardown? Calling service->Unregister() at the very start of Deinitialize() is mandatory: the plugin must stop receiving IPlugin::INotification callbacks (Activated, Deactivated, Unavailable) before it begins releasing its own resources. If Unregister() happens late, a notification callback can fire on a partially-deinitialized plugin and access already-released state, causing undefined behavior or crashes."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure. For Deinitialize() ordering violations, cite both the line where service->Unregister() appears AND the line of the first resource release that precedes it."
```

**🎯 What it is for**
Callbacks must not run on a half-built or half-torn-down plugin.

**🔀 Why runs differ**
- It is checked on **every** plugin's `Deinitialize()`.
- "`service->Unregister()` the **FIRST** operation … before any resource release, interface release, or state teardown" is strict. Is a `TRACE` or a lock before `Unregister()` a violation? Runs differ.
- Section [4.2](#42) makes rule_53 the **only** owner of this check, so its wording has to carry all of it.

**🧪 Example**: `Deinitialize()` starts with a `TRACE(...)` line, then calls `service->Unregister(&_notification)`, then releases resources.

| Run | Result |
|:-:|---|
| A | **FAIL**: "Unregister() is not the first operation" |
| B | **PASS**: "nothing is released before Unregister()" |

**💡 Suggested fix**: reword part (2).

> *"`service->Unregister()` must be the first **cleanup** operation in `Deinitialize()`: no resource, interface or state may be released before it. Logging, taking a lock, or reading state before it is fine."*

**✅ After the fix**: **PASS** (only logging comes before `Unregister()`).
</details>

<a id="33"></a>
<details>
<summary><b>3.3 · rule_34 · Startmode Declaration</b> · <code>violation</code> · 🔴 Must change</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_34"
    name: "Startmode Declaration"
    severity: "violation"
    phase: "configuration"

    extraction:
      target: "startmode field in PluginName.conf.in"
      method: "Read PluginName.conf.in and check for the startmode field declaration"
      code_block: "The startmode entry in the .conf.in file"

    bounded_query:
      question: "Does the .conf.in file declare an explicit startmode (e.g. startmode = Activated or startmode = Deactivated)?"
      expected_answer: "Yes"

    verification_logic:
      - "1. If no .conf.in file exists → SKIP"
      - "2. Read the .conf.in file"
      - "3. Check for an explicit startmode declaration"
      - "4. If startmode is absent BUT autostart is present AND the plugin is pre-Thunder 5.0 (namespace WPEFramework) → downgrade to SUGGESTION (autostart is the valid legacy equivalent)"
      - "5. If startmode is absent and no autostart either → VIOLATION"
      - "6. For Thunder 5.0+ plugins (namespace Thunder), startmode is mandatory regardless of autostart"

    conditional: true
    skip_condition: "No .conf.in file present for this plugin"

    violation_pattern: "startmode not declared in .conf.in — explicit startmode is required"

    fix_template: |
      # WRONG: (startmode absent from .conf.in)

      # Correct — add to PluginName.conf.in:
      startmode = Activated

    citation:
      line_format: "[PluginName.conf.in:LINE] startmode field missing"
      rule: "thunder-plugin-rules.yaml / rule_34"
```

**🎯 What it is for**
The `.conf.in` must say how the plugin starts.

**🔀 Why runs differ**
- Step 4 calls `autostart` *"the valid legacy equivalent"* for pre-5.0 plugins (namespace `WPEFramework`), yet says *"downgrade to SUGGESTION"*.
- The prompt's "Downgrade ≠ Discard" rule then forces the suggestion to be reported.
- So the same correct pre-5.0 plugin with `autostart` is reported on one run ("downgrade") and passed on another ("valid legacy equivalent").

**🧪 Example**: a pre-5.0 plugin (namespace `WPEFramework`) whose `.conf.in` has `autostart` and no `startmode`.

| Run | Result |
|:-:|---|
| A | **SUGGESTION**: "downgrade" (step 4) |
| B | **PASS**: "autostart is the valid legacy equivalent" |

**💡 Suggested fix**: change step 4 only.

```yaml
- "4. If startmode is absent BUT autostart is present AND the plugin is pre-Thunder 5.0 (namespace WPEFramework) → PASS
      (optional note: use startmode when moving to Thunder 5)"
```

Keep step 5 (neither present → VIOLATION) and step 6 (Thunder 5.0+ → `startmode` mandatory).

**✅ After the fix**: **PASS**.
</details>

<a id="34"></a>
<details>
<summary><b>3.4 · rule_04 · VARIABLE_IS_NOT_USED Accuracy</b> · <code>violation</code> · 🟡 Should change</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_04"
    name: "VARIABLE_IS_NOT_USED Accuracy"
    severity: "violation"
    phase: "code_style"

    extraction:
      target: "All function signatures and bodies where VARIABLE_IS_NOT_USED annotation appears"
      method: "Read each function in full — signature plus body — and reason about whether annotated parameters are actually used in the body"
      code_block: "The complete function body for each function that uses VARIABLE_IS_NOT_USED"

    bounded_query:
      question: "Are all parameters annotated with VARIABLE_IS_NOT_USED (or suppressed via the macro call in the body) genuinely unused in the function body?"
      expected_answer: "Yes"

    verification_logic:
      - "1. Read each function that uses VARIABLE_IS_NOT_USED — in any form: inline annotation in signature or macro call in body"
      - "2. For each such parameter, read the complete function body and reason semantically about whether that parameter is referenced"
      - "3. Understand Thunder's macro forms: VARIABLE_IS_NOT_USED(param) in the body and /* VARIABLE_IS_NOT_USED */ inline in the parameter list"
      - "4. A parameter is 'used' if it appears in any expression in the function body that affects behavior"
      - "5. If any annotated parameter IS actually used in the body → VIOLATION"

    conditional: false
    skip_condition: null

    violation_pattern: "VARIABLE_IS_NOT_USED applied to a parameter that is actually used in the function body"

    fix_template: |
      // WRONG:
      void Callback(VARIABLE_IS_NOT_USED const string& name, const uint32_t value) {
          ProcessValue(name, value);  // ← 'name' IS used but annotated as unused
      }

      // Correct:
      void Callback(const string& name, const uint32_t value) {
          ProcessValue(name, value);
      }

    citation:
      line_format: "[PluginName.cpp:LINE] VARIABLE_IS_NOT_USED on parameter that is actually used"
      rule: "thunder-plugin-rules.yaml / rule_04"
```

**🎯 What it is for**
A parameter marked "unused" must really be unused.

**🔀 Why runs differ**
- Step 4 says a parameter is used if it appears "in any expression … that **affects behavior**".
- Is use only inside an `ASSERT` (aborts in Debug, only logs in Production, empty in Release) or a `TRACE_L*` (compiled out unless `_TRACE_LEVEL > 0`) a "use"? The rule does not say.
- This is a very common Thunder pattern, so the question comes up often.

**🧪 Example**: a parameter is marked `VARIABLE_IS_NOT_USED` and appears only inside `ASSERT(...)`.

| Run | Result |
|:-:|---|
| A | **FAIL**: "the parameter is used in the ASSERT" |
| B | **PASS**: "the ASSERT is compiled out in Release" |

**💡 Suggested fix**: state it in step 4.

```yaml
- "4. A parameter is 'used' if it appears in any expression in the function body that affects behavior.
      A parameter used ONLY inside ASSERT(...) or TRACE_L*(...) does NOT count as used:
      the VARIABLE_IS_NOT_USED annotation is correct → PASS"
```

**✅ After the fix**: **PASS**.
</details>

<a id="35"></a>
<details>
<summary><b>3.5 · rule_27 · No Manual Deinitialize() in Initialize</b> · <code>violation</code> · 🟡 Should change</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_27"
    name: "No Manual Deinitialize() in Initialize"
    severity: "violation"
    phase: "lifecycle"

    extraction:
      target: "Initialize() body — check for any direct call to Deinitialize() and verify that Deinitialize() properly compensates all resources acquired in Initialize()"
      method: "Read Initialize() and Deinitialize() in full. Initialize() must NOT call Deinitialize() directly — when Initialize() returns a non-empty error string, the Thunder framework itself calls Deinitialize(). Therefore Initialize() should NOT perform its own cleanup on failure paths; it should simply return the error string and let the framework handle teardown via Deinitialize()."
      code_block: "The full Initialize() body (checking for Deinitialize() calls) and the full Deinitialize() body (checking for proper compensation)"

    bounded_query:
      question: "Does Initialize() avoid calling Deinitialize() directly? And does Deinitialize() properly compensate all resources that Initialize() may have partially acquired — i.e., for every AddRef there is a Release, for every Register there is an Unregister, for every Root<T>() result there is a Release, with nullptr guards on each to handle partial initialization gracefully?"
      expected_answer: "Yes"

    verification_logic:
      - "1. Read Initialize() in full and check whether it calls Deinitialize() directly on any code path → VIOLATION if so"
      - "2. Initialize() must NOT perform its own cleanup on failure paths — it should just return the non-empty error string. The Thunder framework will call Deinitialize() automatically when Initialize() returns a non-empty string."
      - "3. If Initialize() contains explicit Release(), Unregister(), or nullptr assignments on failure paths, treat this as redundant (the framework handles it) and only flag it if it causes incorrect behavior (e.g. double-release due to missing guards in Deinitialize())."
      - "4. Read Deinitialize() in full and verify it gracefully handles partial initialization — every resource cleanup must be guarded with a nullptr check (e.g. if (_service != nullptr) { _service->Release(); _service = nullptr; }) so that Deinitialize() works correctly even when Initialize() only partially completed."
      - "5. If Deinitialize() does NOT have nullptr guards and would crash or double-release when called after a partial Initialize() → VIOLATION"

    conditional: false
    skip_condition: null

    violation_pattern: "Initialize() calls Deinitialize() directly; OR Deinitialize() does not gracefully handle partial initialization (missing nullptr guards on resource cleanup)"

    fix_template: |
      // WRONG — Initialize() calls Deinitialize() directly:
      string Initialize(PluginHost::IShell* service) {
          _service = service;
          _service->AddRef();
          if (!Setup()) {
              Deinitialize(service);  // ← WRONG: do not call Deinitialize from Initialize
              return "Setup failed";
          }
          return string();
      }

      // Correct — Initialize() just returns the error; framework calls Deinitialize():
      string Initialize(PluginHost::IShell* service) {
          _service = service;
          _service->AddRef();
          _service->Register(&_notification);
          _impl = service->Root<IImpl>(...);
          if (_impl == nullptr) {
              return "Root failed";  // just return error — framework will call Deinitialize()
          }
          return string();
      }

      // Deinitialize() must handle partial initialization gracefully:
      void Deinitialize(PluginHost::IShell* service) {
          if (_impl != nullptr) {
              _impl->Release();
              _impl = nullptr;
          }
          _service->Unregister(&_notification);
          _service->Release();
          _service = nullptr;
      }

    citation:
      line_format: "[PluginName.cpp:LINE] Initialize() calls Deinitialize() directly — let the framework handle it"
      rule: "thunder-plugin-rules.yaml / rule_27"
```

**🎯 What it is for**
Thunder calls `Deinitialize()` itself after a failed `Initialize()`, so `Initialize()` must not call it.

**🔀 Why runs differ**
- Two checks in one question: no `Deinitialize()` call in `Initialize()`, **and** nullptr guards in `Deinitialize()`.
- Step 3 says to flag cleanup in `Initialize()` "**only if it causes incorrect behavior**", which is a judgment call.
- Many plugins release resources on `Initialize()`'s failure path, so the question comes up often.

**🧪 Example**: `Initialize()` releases `_impl` on its failure path and returns an error; `Deinitialize()` checks `_impl != nullptr` before releasing.

| Run | Result |
|:-:|---|
| A | **FAIL**: "Initialize() performs its own cleanup" |
| B | **PASS**: "redundant, but Deinitialize() is guarded" |

**💡 Suggested fix**: split into two clear checks and drop the judgment call.

```yaml
(a) Initialize() calls Deinitialize() directly → VIOLATION
(b) a resource cleanup in Deinitialize() has no nullptr guard → VIOLATION
Cleanup on Initialize()'s failure path → never flag.
```

**✅ After the fix**: **PASS**.
</details>

<a id="36"></a>
<details>
<summary><b>3.6 · rule_30 · SinkType Pattern for Subscribers</b> · <code>violation</code> · 🟡 Should change</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_30"
    name: "SinkType Pattern for Subscribers"
    severity: "violation"
    phase: "implementation"

    extraction:
      target: "Classes or structs that subscribe to interface notifications"
      method: "Read class declarations and reason about notification subscriber classes — they should follow the SinkType pattern"
      code_block: "Notification subscriber class declarations"

    bounded_query:
      question: "Do notification subscriber classes follow the SinkType pattern (inheriting from the interface and implementing all required callbacks)?"
      expected_answer: "Yes"

    verification_logic:
      - "1. If no notification subscription in the plugin → SKIP"
      - "2. Read all notification handler classes"
      - "3. Verify they properly inherit from the notification interface (e.g. IPlugin::INotification)"
      - "4. Verify all pure virtual methods are implemented"
      - "5. If a subscriber class is missing required methods or inheritance → VIOLATION"

    conditional: true
    skip_condition: "Plugin does not subscribe to any interface notifications"

    violation_pattern: "Notification subscriber class does not properly implement the SinkType pattern"

    fix_template: |
      // WRONG:
      class MyNotification {   // ← not inheriting IPlugin::INotification

      // Correct:
      class Notification : public PluginHost::IPlugin::INotification {
      public:
          BEGIN_INTERFACE_MAP(Notification)
          INTERFACE_ENTRY(PluginHost::IPlugin::INotification)
          END_INTERFACE_MAP
          void Activated(const string& callsign, PluginHost::IShell* service) override;
          void Deactivated(const string& callsign, PluginHost::IShell* service) override;
          void Unavailable(const string& callsign, PluginHost::IShell* service) override;
      };

    citation:
      line_format: "[PluginName.h:LINE] Notification subscriber does not follow SinkType pattern"
      rule: "thunder-plugin-rules.yaml / rule_30"
```

**🎯 What it is for**
Subscriber classes must implement the full notification interface.

**🔀 Why runs differ**
- The name says "SinkType pattern", but the steps only check inheritance and methods.
- Some runs demand `Core::SinkType<>`, others don't.

**🧪 Example**: a nested `Notification` class inherits `PluginHost::IPlugin::INotification`, has `BEGIN_INTERFACE_MAP`, implements all callbacks, and is not wrapped in `Core::SinkType<>`.

| Run | Result |
|:-:|---|
| A | **FAIL**: "does not use the SinkType pattern" |
| B | **PASS**: "inherits the interface and implements every method" |

**💡 Suggested fix**: decide whether `Core::SinkType<>` (or a nested class with `BEGIN_INTERFACE_MAP`) is required, and write that decision into the question and the steps.

**✅ After the fix**: one answer, whichever way the team decides.
</details>

---

## 🔀 4. Overlapping rules

> [!WARNING]
> Overlapping rules come in two kinds:
> - **Double reporting**: both rules agree the code is wrong, but one run cites rule A and the next cites rule B (or both). Per-rule counts get noisy, but the developer still gets the right message.
> - **Conflicting criteria**: one rule passes what the other fails, or following one rule breaks the other. This gives contradictory results.
>
> The three overlaps below all have **conflicting criteria**, so runs on the same code can give opposite answers. Overlaps that only cause double reporting are left out of this review.

| Card | Overlap | Severity | Why it matters | The inconsistency |
|:-:|---|---|---|---|
| [4.1](#41) | `45` ↔ `59` (↔ `47`) | all `violation` | Correct code cannot pass both rule_47 and rule_59 | The rule texts contradict each other |
| [4.2](#42) | `41` ↔ `53` | both `violation` | The prompt runs rule_53's check under rule_41's name | A prompt line contradicts the rule text |
| [4.3](#43) | `08` ↔ `18` ↔ `62` | all `violation` | One missing line is reported up to three times; rule_62's other half misreads Thunder | Same line, up to three rule IDs |

<a id="41"></a>
<details open>
<summary><b>4.1 · rule_45 ↔ rule_59 (↔ rule_47) · Blocking in notification callbacks</b> · 🔴 conflicting criteria</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_45"
    name: "Handlers Must Not Block"
    severity: "violation"
    category: "concurrency"
    review_question: "Using semantic reasoning over all notification handler implementations (IPlugin::INotification callbacks, IRemoteConnection::INotification callbacks), do none of the handlers perform blocking operations (network calls, file I/O, sleep, synchronous waiting) on the framework's callback thread?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."

  - rule_id: "rule_59"
    name: "IPlugin::INotification Callbacks Must Not Block"
    severity: "violation"
    category: "concurrency"
    review_question: "Using semantic reasoning over all IPlugin::INotification callback implementations (Activated, Deactivated, Unavailable), do none of them block the calling thread — no synchronous waits, no mutex acquisitions that could be contended, no I/O?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."

  - rule_id: "rule_47"
    name: "Shared State Protected by CriticalSection"
    severity: "violation"
    category: "concurrency"
    review_question: "Using semantic reasoning over the relevant code paths, is every member variable accessed from both the main thread and notification callbacks protected by a Core::CriticalSection lock?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**How the three rules compare**

| Rule | Callbacks covered | What counts as "blocking" |
|---|---|---|
| rule_45 | `IPlugin::INotification` **and** `IRemoteConnection::INotification` | network calls, file I/O, sleep, synchronous waiting |
| rule_59 | `IPlugin::INotification` only (a **subset** of rule_45) | synchronous waits, **any mutex that could be contended**, I/O |
| rule_83 (for `Initialize()`) | — | a closed list: process spawning, synchronous network, `sleep`/`usleep`/`nanosleep`/`sleep_for`, blocking GDBus/GLib calls, waits with no timeout, reading a large file or scanning a directory tree |

**🔀 Why this is a problem**
1. **Double reporting.** Every `IPlugin::INotification` callback is checked by both rule_45 and rule_59, so one blocking call can be reported under 45, 59, or both.
2. **Three definitions of "blocking".** rule_45, rule_59 and rule_83 each have their own list, so the same call is blocking under one rule and not under another.
3. **Contradiction with rule_47.** rule_47 **requires** a `Core::CriticalSection` around members that callbacks share with other code. rule_59 **forbids** "mutex acquisitions that could be contended" in `IPlugin::INotification` callbacks, and almost every lock *could* be contended. A plugin that locks fails rule_59; a plugin that doesn't fails rule_47.

**🧪 Example**: a plugin tracks whether another plugin is active; JSON-RPC handlers read `_providerActive`.

```cpp
void MyPlugin::Notification::Activated(const string& callsign, PluginHost::IShell*)
{
    _parent._adminLock.Lock();
    _parent._providerActive = true;     // shared with JSON-RPC handlers
    _parent._adminLock.Unlock();
}
```

| Version | rule_47 | rule_59 | rule_45 |
|---|:-:|:-:|:-:|
| With the lock | **PASS** | **FAIL** ("mutex could be contended") | **PASS** (a lock is not on its list) |
| Without the lock | **FAIL** | **PASS** | **PASS** |

No version of this callback passes all three.

**💡 Suggested fix**
1. **One definition of "blocking"**, shared by rule_45, rule_59, rule_48 and rule_60: rule_83's list.
2. **A short lock is not blocking.** Add to rule_45 and rule_59:
   ```yaml
   NOT blocking: acquiring a Core::CriticalSection (or std::mutex) that only protects member reads/writes
   and that no thread ever holds across one of the blocking operations listed above.
   FLAG a lock only when some code path holds that same lock across a blocking operation
   (cite both: the lock in the callback and the blocking call made under it elsewhere).
   ```
3. **One owner.** Merge rule_59 into rule_45 (rule_45 already covers `IPlugin::INotification`), or keep rule_59 only as a pointer:
   ```yaml
   rule_59: IPlugin::INotification callbacks are checked by rule_45. Report blocking there, not here.
   ```

**✅ After the fix**: the example **passes all three rules** (rule_47 requires the short lock, and it is not blocking under rule_45). A callback that calls `sleep()` or a synchronous network call is reported **once, under rule_45**.
</details>

<a id="42"></a>
<details open>
<summary><b>4.2 · rule_41 ↔ rule_53 · Teardown order in Deinitialize()</b> · 🔴 conflicting criteria</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_41"
    name: "Reverse-Order Cleanup"
    severity: "violation"
    category: "lifecycle_integrity"
    review_question: "Using semantic reasoning over Initialize() and Deinitialize(), does Deinitialize() release resources in reverse order of how they were acquired in Initialize()?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."

  - rule_id: "rule_53"
    name: "Handler Registration Order in Initialize/Deinitialize"
    severity: "violation"
    category: "jsonrpc_compliance"
    review_question: "Using semantic reasoning over Initialize() and Deinitialize(): (1) Are notification handlers registered AFTER the interfaces they observe are fully acquired and set up? (2) Is service->Unregister() the FIRST operation performed in Deinitialize() — before any resource release, interface release, or state teardown? Calling service->Unregister() at the very start of Deinitialize() is mandatory: the plugin must stop receiving IPlugin::INotification callbacks (Activated, Deactivated, Unavailable) before it begins releasing its own resources. If Unregister() happens late, a notification callback can fire on a partially-deinitialized plugin and access already-released state, causing undefined behavior or crashes."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure. For Deinitialize() ordering violations, cite both the line where service->Unregister() appears AND the line of the first resource release that precedes it."
```

**The review prompt's completeness sweep for rule_41** (`Prompts/thunder-plugin-review.prompt.md:135`):

```markdown
- **rule_41** (Reverse-order cleanup): list acquisition order in `Initialize()`; verify `Deinitialize()` releases in strict reverse; `service->Unregister()` must be FIRST
```

**How the two rules compare**

| Rule | Purpose | Checks |
|---|---|---|
| rule_41 | Nothing is released while something released later still uses it | The order of releases in `Deinitialize()` |
| rule_53 | No `IPlugin::INotification` callback runs on a half-torn-down plugin | `service->Unregister()` is the first step of `Deinitialize()` |

**🔀 Why this is a problem**
1. **The prompt puts rule_53's check inside rule_41.** The rule_41 sweep line ends with *"`service->Unregister()` must be FIRST"*, which is rule_53's part (2) word for word. A late `Unregister()` is then reported under rule_41, rule_53, or both.
2. **The prompt is stricter than the rule.** The YAML asks for "reverse order"; the prompt says **"strict reverse"**. Runs that follow the prompt flag any swap of two independent releases; runs that reason from the YAML accept it.

**🧪 Example**

```cpp
void MyPlugin::Deinitialize(PluginHost::IShell* service)
{
    _impl->Unregister(&_sink);         // A
    _service->Unregister(&_notification);
    _timer.Revoke();                   // B (independent of A)
    ...
}
```

| Run | Result |
|:-:|---|
| A | **FAIL** rule_41: "Unregister must be FIRST" |
| B | **FAIL** rule_53 |
| C | **FAIL** both |
| D | Also **FAIL** rule_41 because `A` and `B` are not in strict reverse of `Initialize()`, although they are independent |

**💡 Suggested fix**
1. **rule_41: dependency order, not strict reverse.**
   ```yaml
   FLAG: a resource released earlier in Deinitialize() is still USED by something released later
         (e.g. the implementation released while its notification sink is still registered on it).
   DO NOT FLAG: a different order of independent resources.
   service->Unregister() being first is rule_53: report it there, not here.
   ```
2. **Prompt line 135** (one-line change):
   ```text
   - **rule_41** (Dependency-order cleanup): list acquisition order in `Initialize()`; verify nothing is released in
     `Deinitialize()` while something released later still uses it (independent resources may be in any order).
     `service->Unregister()` position is rule_53, not rule_41.
   ```
3. **rule_53** becomes the only owner of "`Unregister()` first", with the wording from [3.2](#32).

**✅ After the fix**: the late `service->Unregister()` is reported **once, under rule_53**. The order of `A` and `B` is **PASS** under rule_41 (independent).
</details>

<a id="43"></a>
<details open>
<summary><b>4.3 · rule_08 ↔ rule_18 ↔ rule_62 · Pointer cleanup in Deinitialize()</b> · 🔴 triple reporting and conflicting criteria</summary>

**📜 Rule text**

```yaml
  - rule_id: "rule_08"
    name: "nullptr After Release"
    severity: "violation"
    phase: "code_style"

    extraction:
      target: "All ->Release() calls on member variables in function bodies"
      method: "Read each function body in full and reason about each Release() call — determine if the pointer is a member variable and whether nullptr is assigned immediately after"
      code_block: "Each Release() call on a member variable and the statement(s) immediately following it"

    bounded_query:
      question: "Is nullptr assigned to the member variable immediately after every ->Release() call on a member?"
      expected_answer: "Yes"

    verification_logic:
      - "1. Read each function body and identify all ->Release() calls"
      - "2. For each Release() call, reason about whether the pointer is a member variable (prefixed with _ or this-> by Thunder convention)"
      - "3. Check that the very next statement assigns nullptr to that pointer"
      - "4. If the member pointer is not set to nullptr immediately after Release() → VIOLATION"

    conditional: false
    skip_condition: null

    violation_pattern: "Member pointer not set to nullptr immediately after ->Release()"

    fix_template: |
      // WRONG:
      _service->Release();
      // ... other code, no nullptr assignment

      // Correct:
      _service->Release();
      _service = nullptr;

    citation:
      line_format: "[PluginName.cpp:LINE] _service->Release() not followed by _service = nullptr"
      rule: "thunder-plugin-rules.yaml / rule_08"

  - rule_id: "rule_18"
    name: "IShell Release in Deinitialize"
    severity: "violation"
    phase: "lifecycle"

    extraction:
      target: "_service->Release() and _service = nullptr in Deinitialize()"
      method: "Read Deinitialize() body and check that the stored IShell* is released and nulled"
      code_block: "The _service Release and nullptr assignment lines in Deinitialize()"

    bounded_query:
      question: "Does Deinitialize() call Release() on the stored IShell* and immediately set it to nullptr?"
      expected_answer: "Yes"

    verification_logic:
      - "1. If the class has no stored IShell* member → SKIP"
      - "2. Read Deinitialize() in full"
      - "3. Check for _service->Release() (or equivalent member->Release())"
      - "4. Check that _service = nullptr follows immediately after Release()"
      - "5. If Release() or the nullptr assignment is missing → VIOLATION"

    conditional: true
    skip_condition: "Class has no stored IShell* member variable"

    violation_pattern: "IShell* member not released or not nulled in Deinitialize()"

    fix_template: |
      // WRONG:
      void Deinitialize(PluginHost::IShell* service) {
          // _service->Release() missing or _service = nullptr missing
      }

      // Correct:
      void Deinitialize(PluginHost::IShell* service) {
          // ... cleanup ...
          _service->Release();
          _service = nullptr;
      }

    citation:
      line_format: "[PluginName.cpp:LINE] IShell* not released or not nulled in Deinitialize()"
      rule: "thunder-plugin-rules.yaml / rule_18"

  - rule_id: "rule_62"
    name: "Deinitialize Pointer Safety"
    severity: "violation"
    category: "lifecycle_integrity"
    review_question: "Using semantic reasoning over Deinitialize() and all background tasks: (1) Is every pointer member explicitly set to nullptr in Deinitialize() after being released, so a double-Deinitialize cannot cause a double-release? (2) Is there a guarantee that no worker thread, background job, or async callback can access framework pointers (IShell*, service pointers, notification interfaces) after Deinitialize() has completed and nulled them?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**How the three rules compare**

| Rule | Scope | Question |
|---|---|---|
| rule_08 | Every function, every member pointer | `= nullptr` right after `->Release()`? |
| rule_18 | `Deinitialize()`, `_service` only | `_service->Release()` **and** `_service = nullptr`? |
| rule_62 (1) | `Deinitialize()`, every pointer member | `= nullptr` after release? |
| rule_62 (2) | Threads, jobs, async callbacks | Can anything use a framework pointer after `Deinitialize()`? |

Two more rules cover parts of rule_62 (2): **rule_49** Worker Jobs Safe After Deinitialize (`warning`) and **rule_61** Plugin Threads Joined in Deinitialize (`violation`).

**🔀 Why this is a problem**
1. **One missing line, three rule IDs.** rule_18 is a special case of rule_08 (only `_service`, only `Deinitialize()`), and rule_62 part (1) repeats rule_08 for `Deinitialize()`. One missing `_service = nullptr;` can be reported under 08, 18, 62, or any mix.
2. **Part (2) needs knowledge that is not in the plugin.** Whether a callback can still run after `Deinitialize()` depends on Thunder: `service->Unregister()` takes the same lock Thunder holds while dispatching the callback (`Source/com/Communicator.h`), so it waits for a running callback, and no new one starts afterwards. A run that knows this passes the code; a run that sees only the plugin's files assumes a race and fails it.
3. **Part (2) also repeats rule_49 (jobs) and rule_61 (threads)**, so a background-task finding can move between three rules.

**🧪 Example**

```cpp
void MyPlugin::Deinitialize(PluginHost::IShell* service)
{
    _service->Unregister(&_notification);   // Thunder waits for a running Activated()/Deactivated()
    ...
    _service->Release();
    // _service = nullptr;   ← missing
}
```

| Run | Result |
|:-:|---|
| A | **FAIL** rule_18 |
| B | **FAIL** rule_08 and rule_18 |
| C | **FAIL** rule_62: "not nulled" and "a callback could still use `_service`" |

**💡 Suggested fix**
1. **Remove part (1) from rule_62.** It adds nothing to rule_08 and rule_18, which already check it with yes/no questions.
2. **Report the missing `nullptr` once:**
   ```yaml
   rule_08: for _service in Deinitialize(), report under rule_18, not here.
   ```
3. **Narrow rule_62 to async callbacks**, leave jobs and threads to their own rules, and write down Thunder's guarantee:
   ```yaml
   rule_62 checks only async callbacks and notification sinks that can use a framework pointer
   (IShell*, implementation or notification interfaces) after Deinitialize() has released it.
   WorkerPool jobs → rule_49. Threads the plugin creates → rule_61. Missing nullptr after Release() → rule_08 / rule_18.
   DO NOT FLAG: callbacks of a sink that is removed with service->Unregister() before the pointer is released —
   Thunder's Unregister() waits for a running callback and no new one starts afterwards.
   For interface->Unregister() on another component, check that component's Unregister() before deciding.
   ```

**✅ After the fix**: the missing `_service = nullptr;` is reported **once, under rule_18**. rule_62 is **PASS** (the sink is unregistered before the release).
</details>

---

## 🗺️ 5. Suggested order of work

| Step | Work | Rules | Card |
|:-:|---|---|:-:|
| 1️⃣ | Correct the rules that contradict themselves or Thunder | rule_80, rule_53, rule_34 | [3.1](#31)–[3.3](#33) |
| 2️⃣ | Add FLAG / DO NOT FLAG indicators | rule_57 | [2.1](#21) |
| 3️⃣ | One shared **"blocking operations"** list (rule_83's), and one owner for blocking in callbacks | rule_45, 59, 48, 60 | [2.3](#23), [2.4](#24), [2.9](#29), [4.1](#41) |
| 4️⃣ | Split into four checks, each with a list | rule_65 | [2.2](#22) |
| 5️⃣ | Closed lists | rule_68 (deprecated APIs), rule_48 (framework calls) | [2.6](#26), [2.9](#29) |
| 6️⃣ | Thread and test definitions | rule_42, 47, 58, 63, 64 | [2.5](#25), [2.7](#27), [2.8](#28) |
| 7️⃣ | Dependency order for cleanup, plus prompt line 135 | rule_41 (with rule_53) | [2.11](#211), [4.2](#42) |
| 8️⃣ | One owner per pointer check | rule_08, 18, 62 | [4.3](#43) |
| 9️⃣ | Separate the main check from the extras | rule_50, rule_66 | [2.10](#210), [2.12](#212) |
| 🔟 | Close the remaining judgment calls | rule_04, rule_27, rule_30 | [3.4](#34)–[3.6](#36) |
| ⏱️ | **Remeasure** the same plugin several times, before and after | — | — |

> [!TIP]
> When remeasuring, compare results **per finding** as well as per rule. If two runs report the same finding under different rule IDs, that is an **overlap** problem, not a **wording** problem.

---

## 📝 6. Change log

### Rewritten for clarity (2026-12-14)
- New layout: 1 Summary · 2 Rules with vague wording · 3 Rules that need a correction · 4 Overlapping rules · 5 Order of work · 6 Change log.
- The summary now lists every rule to change, with a link to its card.
- The former section 2.2 table became section 3, with one card per rule in the same layout as section 2 (full rule text, purpose, why runs differ, example, fix, result).
- Every card now shows the run results as a table.
- The order of work now covers every rule in the review, with links to the cards.
- No finding, rule or suggestion was changed.

### Earlier changes
Section numbers below are the ones used at the time.

| Change | What it did |
|---|---|
| **Limited to consistency** | Removed everything outside consistency: the low-priority and completed rows and the former section 2 "Every rule by type". rule_73 and rule_69 removed (their wording does not make runs vary); rule_34 kept (step 4 contradicts itself). 🔴 now means "contradicts itself, another rule, or how Thunder works". |
| **Medium-risk rules prioritised** | Each row got a priority. rule_80 raised from "may contradict, confirm with the team" to must change, with replacement wording. rule_53 made must change, as the only owner of "Unregister first". rule_04: ASSERT behaviour stated precisely. |
| **Overlaps narrowed** | Only the three overlaps with conflicting criteria kept (45/59/47, 41/53, 08/18/62), each with rule text, example, fix and result. rule_62 aligned with them. |
| **Rule cards rewritten** | Cards became purpose · why runs differ (with a same-code, different-runs example) · suggestion (with YAML wording). Every rule shown as a full YAML block. |

### v3.11.0: rule_93 merged into rule_70
| Item | Before | After |
|---|---|---|
| Rules file | v3.10.0, 93 rules (53 holistic) | **v3.11.0, 92 rules (52 holistic)** |
| rule_70 | "No printf — Use Thunder Tracing": direct `printf`/`fprintf`/`cout`/`cerr` "and similar", no DO NOT FLAG list | "Logging Uses Thunder TRACE Only (No printf)": rule_93's ALLOWED / FLAG / DO NOT FLAG lists, plus direct console output as one closed-list mechanism |
| rule_93 | Every non-TRACE logger except direct calls | Removed. It was the last ID, so nothing was renumbered; retired and not reused (next free ID stays rule_94) |
| Why | Same goal, severity, category and fix, split by call type: a printf-wrapping macro could land in either rule; rule_93's exclusions (tools, tests, vendored code) did not apply to rule_70; the rule_70 sweep searched `sprintf`/`snprintf`, which rule_93 does not flag; only rule_93 grouped findings per mechanism | One rule, one set of exclusions, one grouping |
| Counts | 32 / 24 / 26 / 11 = 93 | **31 / 24 / 26 / 11 = 92** |
| Other files updated | | Review prompt (counts, last-rule gate now rule_91, one merged sweep line), catalog prompt, README, template guide, openspec specs / design / proposal / tasks (7.11), Thunder-plugin-rules.md |

### v3.10.0: rule_93 added
| Item | Before | After |
|---|---|---|
| Rules file | v3.9.0, 92 rules (52 holistic) | **v3.10.0, 93 rules (53 holistic)** |
| rule_93 "Logging Uses Thunder TRACE Only" | — | Added to **Binary / structural** (🟢): closed ALLOWED / FLAG / DO NOT FLAG lists, one finding per logging style |
| rule_70 | Covered all non-TRACE output, including SYSLOG listed as allowed | Direct `printf`/`fprintf`/`cout`/`cerr` only, with a cross-reference to rule_93 |
| Counts | 31 / 24 / 26 / 11 = 92 | **32 / 24 / 26 / 11 = 93** |

### First re-check (v3.9.0)
| Item | Before | After | Reason |
|---|---|---|---|
| rule_36 | 🔴 High, in the top list | 🟡 Moved to threshold / pairing | Its steps already exempt 0/1/-1, array indices, MAC/IP sizes and protocol-defined sizes |
| rule_68 fix | "Take the list from the `DEPRECATED` markers in JSONRPC.h" | The team writes the list | Thunder master marks only `ToCamelCase()` as `DEPRECATED` |
| rule_32 fix | Release, then `RemoteConnection()` → `Terminate()` | `RemoteConnection()` first, then release, then `Terminate()` + `Release()` | Matches ThunderNanoServices AVS.cpp |
| rule_76 | Listed both as binary and as a design smell | Binary only | It was counted twice |
| rule_32 | Not listed by type | Threshold / pairing | It was missing |
| Rules to fix | 16 | **15** | rule_36 removed |
| Counts | 31 / 23 / 27 / 11 | **31 / 24 / 26 / 11 = 92** | Every rule appears in exactly one type |
