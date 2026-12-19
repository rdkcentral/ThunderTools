# Thunder Plugin Rules — v3.11.0

> Human-readable reference for `ThunderTools/PluginQualityAdvisor/rules/thunder-plugin-rules.yaml` (the source of truth).
> 92 rules: 40 phase checkpoints (rule_01–rule_38, rule_85 and rule_92) + 52 holistic rules (rule_39–rule_84 and rule_86–rule_91). rule_93 was merged into rule_70 in v3.11.0.

### Severity Levels

| Level | Meaning |
|---|---|
| `violation` | **Blocking.** PR cannot be merged until fixed. |
| `warning` | **Should fix.** Strong recommendation; reviewer discretion for blocking. |
| `suggestion` | **Nice to have.** Non-blocking improvement. |

---

## Rule Index

| # | Rule Name | Severity | Phase |
|---|---|---|---|
| [rule_01](#rule_01) | MODULE_NAME Plugin_ Prefix | suggestion | Module Structure |
| [rule_02](#rule_02) | MODULE_NAME_DECLARATION | violation | Module Structure |
| [rule_03](#rule_03) | Module.h Uses #pragma once | warning | Module Structure |
| [rule_04](#rule_04) | VARIABLE_IS_NOT_USED Accuracy | violation | Code Style |
| [rule_05](#rule_05) | Error Code Preservation | violation | Code Style |
| [rule_06](#rule_06) | NULL vs nullptr | warning | Code Style |
| [rule_07](#rule_07) | No delete on COM Interface Pointers | violation | Code Style |
| [rule_08](#rule_08) | nullptr After Release | violation | Code Style |
| [rule_09](#rule_09) | No QueryInterfaceByCallsign as Member | violation | Code Style |
| [rule_10](#rule_10) | No Smart Pointers on COM Objects | violation | Code Style |
| [rule_11](#rule_11) | No SmartLinkType for COMRPC Plugins | violation | Code Style |
| [rule_12](#rule_12) | No delete on Plugin Object | violation | Code Style |
| [rule_13](#rule_13) | No throw Keyword in Plugin Code | violation | Code Style |
| [rule_14](#rule_14) | Special Members Deleted (Main Class) | warning | Class Registration |
| [rule_15](#rule_15) | Plugin Metadata Registration | violation | Class Registration |
| [rule_16](#rule_16) | JSONRPC Inheritance When Used | violation | Class Registration |
| [rule_17](#rule_17) | IShell AddRef in Initialize | violation | Lifecycle |
| [rule_18](#rule_18) | IShell Release in Deinitialize | violation | Lifecycle |
| [rule_19](#rule_19) | Information() Method | violation | Lifecycle |
| [rule_20](#rule_20) | Root\<T\>() nullptr Check | violation | Lifecycle |
| [rule_21](#rule_21) | Root\<T\>() Release in Deinitialize | violation | Lifecycle |
| [rule_22](#rule_22) | Observer Cleanup in Deinitialize | violation | Lifecycle |
| [rule_23](#rule_23) | SubSystems() Release in Deinitialize | violation | Lifecycle |
| [rule_24](#rule_24) | Constructor Must Be Empty | violation | Lifecycle |
| [rule_25](#rule_25) | service->Register/Unregister Pairing | violation | Lifecycle |
| [rule_26](#rule_26) | Initialize Returns Error String on Failure | violation | Lifecycle |
| [rule_27](#rule_27) | No Manual Deinitialize() in Initialize | violation | Lifecycle |
| [rule_28](#rule_28) | No Plugin Lifecycle Dependencies in Destructor | violation | Lifecycle |
| [rule_29](#rule_29) | JSON-RPC Register/Unregister Pairing | violation | Implementation |
| [rule_30](#rule_30) | SinkType Pattern for Subscribers | violation | Implementation |
| [rule_31](#rule_31) | No Hardcoded Paths | violation | Implementation |
| [rule_32](#rule_32) | OOP Connection Termination in Deinitialize | violation | Out-of-Process |
| [rule_33](#rule_33) | connectionId Checked in IRemoteConnection Callbacks | violation | Out-of-Process |
| [rule_34](#rule_34) | Startmode Declaration | violation | Configuration |
| [rule_35](#rule_35) | Config Core::JSON::Container | violation | Configuration |
| [rule_36](#rule_36) | No Hardcoded Numeric Tuning Parameters | suggestion | Configuration |
| [rule_37](#rule_37) | CXX_STANDARD Uses Thunder Variable | violation | CMake |
| [rule_85](#rule_85) | JSON-RPC Definitions Library Linked | violation | CMake |
| [rule_92](#rule_92) | Thunder Libraries Linked for Included Headers | violation | CMake |
| [rule_38](#rule_38) | COM Methods Return Core::hresult | violation | COM Interface |
| [rule_39](#rule_39) | #pragma once | suggestion | Conventions |
| [rule_40](#rule_40) | Apache 2.0 Copyright Header | suggestion | Conventions |
| [rule_41](#rule_41) | Reverse-Order Cleanup | violation | Lifecycle Integrity |
| [rule_42](#rule_42) | Observer Locking | violation | Concurrency |
| [rule_43](#rule_43) | AddRef/Release Balance | violation | COM Safety |
| [rule_44](#rule_44) | CMake NAMESPACE Variable | suggestion | Conventions |
| [rule_45](#rule_45) | Handlers Must Not Block | violation | Concurrency |
| [rule_46](#rule_46) | No Activate/Deactivate from Handlers | violation | Concurrency |
| [rule_47](#rule_47) | Shared State Protected by CriticalSection | violation | Concurrency |
| [rule_48](#rule_48) | No Lock Held During Framework Callbacks | suggestion | Concurrency |
| [rule_49](#rule_49) | Worker Jobs Safe After Deinitialize | warning | Concurrency |
| [rule_50](#rule_50) | File Descriptors / Sockets Wrapped in RAII | violation | Resource Management |
| [rule_51](#rule_51) | Config Errors Return Non-Empty from Initialize | violation | Lifecycle Integrity |
| [rule_52](#rule_52) | interface->Register/Unregister Pairing | violation | JSON-RPC Compliance |
| [rule_53](#rule_53) | Handler Registration Order in Initialize/Deinitialize | violation | JSON-RPC Compliance |
| [rule_54](#rule_54) | Use Core::ERROR_* for Handler Failure Codes | violation | JSON-RPC Compliance |
| [rule_55](#rule_55) | Event Constants and Typed JSON Payloads | warning | JSON-RPC Compliance |
| [rule_56](#rule_56) | COM Reference Counting Correctness | violation | COM Safety |
| [rule_57](#rule_57) | No Hard Inter-Plugin Dependencies | warning | Inter-Plugin Design |
| [rule_58](#rule_58) | JSON-RPC Handlers Are Re-entrant Safe | violation | Concurrency |
| [rule_59](#rule_59) | IPlugin::INotification Callbacks Must Not Block | violation | Concurrency |
| [rule_60](#rule_60) | Lock Scope Minimized | suggestion | Concurrency |
| [rule_61](#rule_61) | Plugin Threads Joined in Deinitialize | violation | Concurrency |
| [rule_62](#rule_62) | Deinitialize Pointer Safety | violation | Lifecycle Integrity |
| [rule_63](#rule_63) | hresult Return Values Checked | violation | COM Safety |
| [rule_64](#rule_64) | ASSERT Only for Programmer Invariants | warning | Code Quality |
| [rule_65](#rule_65) | Security: Logging, Shell, Path, and Error Exposure | violation | Code Quality |
| [rule_66](#rule_66) | Config Completeness and Resource Cleanup | warning | Code Quality |
| [rule_67](#rule_67) | Observer Classes Private and Nested | suggestion | Conventions |
| [rule_68](#rule_68) | No Deprecated JSON-RPC APIs | violation | JSON-RPC Compliance |
| [rule_69](#rule_69) | INTERFACE_MAP Mandatory | violation | Conventions |
| [rule_70](#rule_70) | Logging Uses Thunder TRACE Only (No printf) | warning | Code Quality |
| [rule_71](#rule_71) | No ILocalDispatcher Usage | violation | Inter-Plugin Design |
| [rule_72](#rule_72) | No AddRef/Release/QueryInterface Override | violation | COM Safety |
| [rule_73](#rule_73) | Use PluginSmartInterfaceType for Persistent COMRPC Proxies | warning | Inter-Plugin Design |
| [rule_74](#rule_74) | Prefer WorkerPool for Background Tasks | warning | Concurrency |
| [rule_75](#rule_75) | No COMRPC Call Inside COMRPC Notification | warning | Concurrency |
| [rule_76](#rule_76) | No IController::Persist Calls | warning | Inter-Plugin Design |
| [rule_77](#rule_77) | No Direct curl / libcurl Usage | warning | Code Quality |
| [rule_78](#rule_78) | No Process Spawning from Plugins | violation | Code Quality |
| [rule_79](#rule_79) | No Hardcoded Plugin Callsigns | warning | Inter-Plugin Design |
| [rule_80](#rule_80) | Use ProxyType for COM Interface Parameters | warning | COM Safety |
| [rule_81](#rule_81) | Use Core::GetEnvironment / SetEnvironment | violation | Code Quality |
| [rule_82](#rule_82) | No sleep() in Plugin Code | warning | Concurrency |
| [rule_83](#rule_83) | No Heavy Work in Initialize() | violation | Lifecycle Integrity |
| [rule_84](#rule_84) | No Override of JSONRPC Dispatch Methods | warning | JSON-RPC Compliance |
| [rule_86](#rule_86) | No RPC Client Loopback to Thunder for Inter-Plugin Access | violation | Inter-Plugin Design |
| [rule_87](#rule_87) | Use Subsystems Instead of a Provider Plugin for Availability | suggestion | Inter-Plugin Design |
| [rule_88](#rule_88) | No Acquired-but-Unused COM Interfaces | warning | COM Safety |
| [rule_89](#rule_89) | Mutex Unlocked Only by the Locking Thread | violation | Concurrency |
| [rule_90](#rule_90) | Single Root() Per Plugin With Complete OOP Handling | warning | Inter-Plugin Design |
| [rule_91](#rule_91) | No Activating Other Plugins From Plugin Code | violation | Inter-Plugin Design |

---

## Phase 1 — Module Structure

---

### rule_01

**MODULE_NAME Plugin_ Prefix** | `suggestion`

**What to check:** The `#define MODULE_NAME` value in `Module.h` must start with the `Plugin_` prefix.

**Where to look:** `Module.h` — the `#define MODULE_NAME ...` line.

**Violation pattern:** `MODULE_NAME` value does not start with `Plugin_`.

```cpp
// WRONG:
#define MODULE_NAME Dictionary

// Correct:
#define MODULE_NAME Plugin_Dictionary
```

**Citation format:** `[Module.h:LINE] MODULE_NAME value does not use Plugin_ prefix`

---

### rule_02

**MODULE_NAME_DECLARATION** | `violation`

**What to check:** `Module.cpp` must contain `MODULE_NAME_DECLARATION(BUILD_REFERENCE)`.

**Where to look:** `Module.cpp` — look for the macro invocation. Argument must be `BUILD_REFERENCE`, not empty or a hardcoded string.

**Violation pattern:** `MODULE_NAME_DECLARATION(BUILD_REFERENCE)` absent from `Module.cpp`.

```cpp
// WRONG: (macro missing)

// Correct:
MODULE_NAME_DECLARATION(BUILD_REFERENCE)
```

**Citation format:** `[Module.cpp:LINE] MODULE_NAME_DECLARATION(BUILD_REFERENCE) not found`

---

### rule_03

**Module.h Uses #pragma once** | `warning`

**What to check:** `Module.h` must use `#pragma once` — not a legacy `#ifndef`/`#define`/`#endif` guard.

**Where to look:** First 10 lines of `Module.h`.

**Violation pattern:** Legacy `#ifndef` guard used instead of `#pragma once`.

```cpp
// WRONG:
#ifndef __MODULE_H
#define __MODULE_H
// ...
#endif

// Correct:
#pragma once
// ...
```

**Citation format:** `[Module.h:LINE] Legacy #ifndef guard — use #pragma once`

---

## Phase 2 — Code Style

---

### rule_04

**VARIABLE_IS_NOT_USED Accuracy** | `violation`

**What to check:** Every parameter annotated with `VARIABLE_IS_NOT_USED` must genuinely be unused in the function body. Read the complete function body — not just the signature.

**Where to look:** All functions using `VARIABLE_IS_NOT_USED` in any form (inline annotation in signature or macro call in body).

**Violation pattern:** `VARIABLE_IS_NOT_USED` applied to a parameter that is actually referenced in the function body.

```cpp
// WRONG:
void Callback(VARIABLE_IS_NOT_USED const string& name, const uint32_t value) {
    ProcessValue(name, value);  // 'name' IS used
}

// Correct:
void Callback(const string& name, const uint32_t value) {
    ProcessValue(name, value);
}
```

**Citation format:** `[PluginName.cpp:LINE] VARIABLE_IS_NOT_USED on parameter that is actually used`

---

### rule_05

**Error Code Preservation** | `violation`

**What to check:** An error code variable that is conditionally set to a failure value must never be unconditionally overwritten with `ERROR_NONE` / `SUCCESS` afterward.

**Where to look:** All function bodies that contain error code variables (`result`, `errorCode`, `ret`, etc.).

**Violation pattern:** Conditional error assignment followed by an unconditional `ERROR_NONE` assignment.

```cpp
// WRONG:
uint32_t result = Core::ERROR_NONE;
if (condition) {
    result = Core::ERROR_GENERAL;
}
result = Core::ERROR_NONE;  // overwrites the conditional failure

// Correct:
uint32_t result = Core::ERROR_NONE;
if (condition) {
    result = Core::ERROR_GENERAL;
}
return result;
```

**Citation format:** `[PluginName.cpp:LINE] Error code unconditionally overwritten after conditional failure assignment`

---

### rule_06

**NULL vs nullptr** | `warning`

**What to check:** `nullptr` must be used exclusively as the null pointer literal. `NULL` must not appear as a pointer value in code (assignments, comparisons, function arguments). Exclude `NULL` inside string literals and comments.

**Where to look:** All function bodies and variable declarations.

**Violation pattern:** `NULL` used as a null pointer value in code.

```cpp
// WRONG:
IPlugin* plugin = NULL;
if (service == NULL) { ... }

// Correct:
IPlugin* plugin = nullptr;
if (service == nullptr) { ... }
```

**Citation format:** `[PluginName.cpp:LINE] NULL used as null pointer — NULL vs nullptr`

---

### rule_07

**No delete on COM Interface Pointers** | `violation`

**What to check:** `delete` or `delete[]` must never be used on a COM interface pointer (`I*` types). COM interfaces must use `Release()` for cleanup.

**Where to look:** All `delete` expressions in function bodies. Reason about the type of the deleted pointer from its declaration, name (`I` prefix convention), and usage context.

**Violation pattern:** `delete` used on a COM interface pointer.

```cpp
// WRONG:
delete _service;      // COM interfaces must NOT be deleted

// Correct:
_service->Release();
_service = nullptr;
```

**Citation format:** `[PluginName.cpp:LINE] delete used on COM interface pointer — use Release()`

---

### rule_08

**nullptr After Release** | `violation`

**What to check:** Every `->Release()` call on a member variable must be immediately followed by assigning `nullptr` to that member.

**Where to look:** All `->Release()` calls on member variables (prefixed with `_` or `this->` per Thunder convention).

**Violation pattern:** Member pointer not set to `nullptr` immediately after `->Release()`.

```cpp
// WRONG:
_service->Release();
// other code, no nullptr assignment

// Correct:
_service->Release();
_service = nullptr;
```

**Citation format:** `[PluginName.cpp:LINE] _service->Release() not followed by _service = nullptr`

---

### rule_09

**No QueryInterfaceByCallsign as Member** | `violation` | *Conditional: skip if no `QueryInterfaceByCallsign()` calls exist*

**What to check:** The result of `QueryInterfaceByCallsign()` must be used transiently — acquired, checked for `nullptr`, used, and released within the same scope. It must never be stored as a raw class member variable (storing it via `PluginSmartInterfaceType` is acceptable), and never used without a `nullptr` check — a null result means the target plugin is unavailable. Each offending call site is reported as its own rule_09 finding.

**Where to look:** All `QueryInterfaceByCallsign()` call sites and the storage of their return values.

**Violation pattern:** `QueryInterfaceByCallsign()` result stored as a raw member variable or used without a `nullptr` check.

```cpp
// WRONG:
_remotePlugin = _service->QueryInterfaceByCallsign<IPlugin>("RemotePlugin");
// _remotePlugin stored as member, not released until Deinitialize

// Correct:
IPlugin* plugin = _service->QueryInterfaceByCallsign<IPlugin>("RemotePlugin");
if (plugin != nullptr) {
    plugin->SomeOperation();
    plugin->Release();
    plugin = nullptr;
}
```

**Citation format:** `[PluginName.cpp:LINE] QueryInterfaceByCallsign() result stored as raw member variable or used without nullptr check`

---

### rule_10

**No Smart Pointers on COM Objects** | `violation`

**What to check:** COM interface pointers (`I*` types) must never be wrapped in `shared_ptr` or `unique_ptr`. COM interfaces manage their own lifetime via `AddRef`/`Release` — smart pointers cause double-delete.

**Where to look:** All class member declarations and local variable declarations.

**Violation pattern:** COM interface pointer wrapped in a smart pointer.

```cpp
// WRONG:
std::shared_ptr<IPlugin> _plugin;
std::unique_ptr<IDictionary> _dict;

// Correct:
IPlugin* _plugin = nullptr;
IDictionary* _dict = nullptr;
// Release manually in Deinitialize()
```

**Citation format:** `[PluginName.h:LINE] COM interface wrapped in smart pointer`

---

### rule_11

**No SmartLinkType for COMRPC Plugins** | `violation`

**What to check:** `SmartLinkType` is deprecated. COMRPC plugins must use direct interface pointers, not `SmartLinkType`.

**Where to look:** All class declarations, member variable definitions, and `typedef`/`using` statements.

**Violation pattern:** `SmartLinkType` found anywhere in the plugin.

```cpp
// WRONG:
SmartLinkType<IPlugin, RPC::ID_PLUGIN, &RPC::metadata<IPlugin>> _link;

// Correct:
IPlugin* _plugin = nullptr;
// Acquire via QueryInterface, release in Deinitialize
```

**Citation format:** `[PluginName.h:LINE] SmartLinkType used — deprecated, use direct interface pointer`

---

### rule_12

**No delete on Plugin Object** | `violation`

**What to check:** `delete this` must never appear in plugin code. The Thunder framework owns the plugin object's lifetime.

**Where to look:** All function bodies in the plugin.

**Violation pattern:** `delete this` used in plugin code.

```cpp
// WRONG:
void SomeMethod() {
    if (done) {
        delete this;   // Thunder framework owns this object
    }
}

// Correct: signal to the framework instead
void SomeMethod() {
    if (done) {
        _service->Submit(PluginHost::IShell::DEACTIVATED, this);
    }
}
```

**Citation format:** `[PluginName.cpp:LINE] delete this used — plugin lifetime is framework-managed`

---

### rule_13

**No throw Keyword in Plugin Code** | `violation`

**What to check:** The `throw` keyword must not appear in any executable plugin code. Exceptions cannot cross COM boundaries. Exclude `throw` inside string literals and comments.

**Where to look:** All function bodies, read as a human reviewer.

**Violation pattern:** `throw` used in executable plugin code.

```cpp
// WRONG:
string Initialize(PluginHost::IShell* service) {
    if (!Init()) throw std::runtime_error("Init failed");
    return {};
}

// Correct:
string Initialize(PluginHost::IShell* service) {
    if (!Init()) return "Initialization failed";
    return {};
}
```

**Citation format:** `[PluginName.cpp:LINE] throw keyword used — use return error string instead`

---

## Phase 3 — Class Registration

---

### rule_14

**Special Members Deleted (Main Class)** | `warning`

**What to check:** The main plugin class (the one implementing `PluginHost::IPlugin`) must explicitly delete all 4 special members: copy constructor, copy assignment, move constructor, move assignment. Internal helper classes (`Notification`, `Sink`, `Config`, `JobWorker`, etc.) are explicitly excluded from this rule.

**Where to look:** The main plugin class declaration in the plugin header file.

**Violation pattern:** One or more of the 4 special members are not explicitly deleted.

```cpp
// WRONG: (one or more missing)
class Dictionary : public PluginHost::IPlugin {
public:
    Dictionary() = default;
    Dictionary(const Dictionary&) = delete;
    // Missing: move ctor, copy assign, move assign
};

// Correct:
class Dictionary : public PluginHost::IPlugin {
public:
    Dictionary() = default;
    Dictionary(const Dictionary&) = delete;
    Dictionary& operator=(const Dictionary&) = delete;
    Dictionary(Dictionary&&) = delete;
    Dictionary& operator=(Dictionary&&) = delete;
};
```

**Citation format:** `[PluginName.h:LINE] Not all 4 special members deleted in main plugin class`

---

### rule_15

**Plugin Metadata Registration** | `violation`

**What to check:** The plugin `.cpp` file must contain exactly ONE `static Plugin::Metadata<PluginName>` registration, and that same file must NOT also contain `SERVICE_REGISTRATION` for the same plugin class — the two mechanisms are mutually exclusive per file. OOP implementation files use `SERVICE_REGISTRATION` exclusively. Additionally, scan all subdirectories (e.g. `legacy/`, `adapters/`) for `.cpp` files that register separate Thunder plugins — each must be checked independently, and any file containing both `Plugin::Metadata` AND `SERVICE_REGISTRATION` for the same class is a violation.

**Where to look:** `PluginName.cpp` and all subdirectory `.cpp` files that contain `Plugin::Metadata` or `SERVICE_REGISTRATION`.

**Violation pattern:** `Plugin::Metadata<PluginName>` missing, duplicated, co-located with `SERVICE_REGISTRATION` in the same file, or OOP part missing `SERVICE_REGISTRATION`.

```cpp
// Correct — add to PluginName.cpp:
static Plugin::Metadata<Dictionary> metadata(
    Plugin::Information<Dictionary>::Versions,
    Plugin::Information<Dictionary>::Instances,
    Plugin::Information<Dictionary>::Prefix,
    Plugin::Information<Dictionary>::Interfaces,
    Plugin::Information<Dictionary>::Configuration,
    Plugin::Information<Dictionary>::Extends
);
```

**Citation format:** `[PluginName.cpp:LINE] Plugin::Metadata<PluginName> registration absent`

---

### rule_16

**JSONRPC Inheritance When Used** | `violation` | *Conditional: skip if plugin registers no JSON-RPC handlers*

**What to check:** If the plugin registers JSON-RPC handlers (`Register()` calls in `Initialize()`), the plugin class must inherit `PluginHost::JSONRPC` or a class derived from it.

**Where to look:** `Initialize()` for `Register()` calls; the class declaration for JSONRPC inheritance.

**Violation pattern:** `Register()` calls present in `Initialize()` but class does not inherit `PluginHost::JSONRPC` or a derived class (e.g. `PluginHost::JSONRPCSupportsStatusListener`).

```cpp
// WRONG:
class Dictionary : public PluginHost::IPlugin {
    // Missing PluginHost::JSONRPC inheritance
};

// Correct:
class Dictionary : public PluginHost::IPlugin,
                   public PluginHost::JSONRPC {
};
```

**Citation format:** `[PluginName.h:LINE] JSON-RPC used but JSONRPC inheritance missing`

---

## Phase 4 — Lifecycle

---

### rule_17

**IShell AddRef in Initialize** | `violation` | *Conditional: skip if class has no stored `IShell*` member*

**What to check:** If the plugin stores the `IShell*` pointer as a member, `AddRef()` must be called on it immediately after assignment in `Initialize()`.

**Where to look:** Assignment of the `IShell*` member in `Initialize()`.

**Violation pattern:** `IShell*` stored as member but `AddRef()` not called after assignment.

```cpp
// WRONG:
string Initialize(PluginHost::IShell* service) {
    _service = service;   // AddRef() missing
}

// Correct:
string Initialize(PluginHost::IShell* service) {
    ASSERT(service != nullptr);
    _service = service;
    _service->AddRef();
}
```

**Citation format:** `[PluginName.cpp:LINE] IShell* stored but AddRef() not called after assignment`

---

### rule_18

**IShell Release in Deinitialize** | `violation` | *Conditional: skip if class has no stored `IShell*` member*

**What to check:** `Deinitialize()` must call `Release()` on the stored `IShell*` and immediately set it to `nullptr`.

**Where to look:** `Deinitialize()` body.

**Violation pattern:** `IShell*` member not released or not nulled in `Deinitialize()`.

```cpp
// WRONG:
void Deinitialize(PluginHost::IShell* service) {
    // _service->Release() or _service = nullptr missing
}

// Correct:
void Deinitialize(PluginHost::IShell* service) {
    _service->Release();
    _service = nullptr;
}
```

**Citation format:** `[PluginName.cpp:LINE] IShell* not released or not nulled in Deinitialize()`

---

### rule_19

**Information() Method** | `violation`

**What to check:** The plugin must implement `string Information() const`. This method is part of `PluginHost::IPlugin` and is mandatory.

**Where to look:** Plugin `.cpp` and `.h` files.

**Violation pattern:** `string Information() const` not implemented.

```cpp
// Correct:
string PluginName::Information() const {
    return string();
}
```

**Citation format:** `[PluginName.cpp:LINE] Information() const method not implemented`

---

### rule_20

**Root\<T\>() nullptr Check** | `violation` | *Conditional: skip if `Initialize()` does not call `Root<T>()`*

**What to check:** The return value of `service->Root<T>()` must be checked for `nullptr` before use.

**Where to look:** `Root<T>()` call sites in `Initialize()`.

**Violation pattern:** `Root<T>()` return value used without `nullptr` check.

```cpp
// WRONG:
_implementation = service->Root<IPlugin>();
_implementation->DoSomething();  // may crash if Root returns nullptr

// Correct:
_implementation = service->Root<IPlugin>();
if (_implementation != nullptr) {
    _implementation->DoSomething();
} else {
    return "Failed to acquire implementation";
}
```

**Citation format:** `[PluginName.cpp:LINE] Root<T>() return value not checked for nullptr`

---

### rule_21

**Root\<T\>() Release in Deinitialize** | `violation` | *Conditional: skip if plugin does not call `Root<T>()`*

**What to check:** The pointer acquired via `Root<T>()` must be released and set to `nullptr` in `Deinitialize()`.

**Where to look:** `Deinitialize()` body — find the member that stores the `Root<T>()` result.

**Violation pattern:** `Root<T>()` pointer not released or not nulled in `Deinitialize()`.

```cpp
// WRONG:
void Deinitialize(PluginHost::IShell* service) {
    // _implementation->Release() missing
}

// Correct:
void Deinitialize(PluginHost::IShell* service) {
    if (_implementation != nullptr) {
        _implementation->Release();
        _implementation = nullptr;
    }
}
```

**Citation format:** `[PluginName.cpp:LINE] Root<T>() pointer not released in Deinitialize()`

---

### rule_22

**Observer Cleanup in Deinitialize** | `violation` | *Conditional: skip if plugin registers no observers*

**What to check:** Every observer or notification registered in `Initialize()` must be unregistered in `Deinitialize()`. Every `Register`/`Subscribe` call must have a matching `Unregister`/`Unsubscribe`.

**Where to look:** `Initialize()` for all `Register`/`Subscribe` calls; `Deinitialize()` for matching cleanup.

**Violation pattern:** Observer registered in `Initialize()` but not unregistered in `Deinitialize()`.

```cpp
// WRONG:
string Initialize(PluginHost::IShell* service) {
    service->Register(_notification);
}
void Deinitialize(PluginHost::IShell* service) {
    // service->Unregister(_notification) missing
}

// Correct:
void Deinitialize(PluginHost::IShell* service) {
    service->Unregister(_notification);
}
```

**Citation format:** `[PluginName.cpp:LINE] Observer registered in Initialize() but not cleaned up in Deinitialize()`

---

### rule_23

**SubSystems() Release in Deinitialize** | `violation` | *Conditional: skip if plugin does not use `SubSystems()`*

**What to check:** If `service->SubSystems()` is acquired in `Initialize()`, it must be released in `Deinitialize()`.

**Where to look:** `Initialize()` for `SubSystems()` acquisition; `Deinitialize()` for the matching `Release()`.

**Violation pattern:** `SubSystems()` acquired in `Initialize()` but not released in `Deinitialize()`.

```cpp
// WRONG:
string Initialize(PluginHost::IShell* service) {
    _subSystems = service->SubSystems();
}
void Deinitialize(PluginHost::IShell* service) {
    // _subSystems->Release() missing
}

// Correct:
void Deinitialize(PluginHost::IShell* service) {
    _subSystems->Release();
    _subSystems = nullptr;
}
```

**Citation format:** `[PluginName.cpp:LINE] SubSystems() not released in Deinitialize()`

---

### rule_24

**Constructor Must Be Empty** | `violation`

**What to check:** The plugin class constructor body must be empty — no initialization logic, no resource acquisition, no system calls. All initialization belongs in `Initialize()`. Member initializer lists with null/default values are acceptable. Exception: `SYSLOG`/`TRACE` lifecycle tracing calls are harmless and are not flagged.

JSON-RPC method registration in the constructor (`Register<>()`, `Property<>()`, `Exchange::JXxx::Register(*this, ...)`, `RegisterAll()`, or the rdkservices `registerMethod()` helper) is non-trivial logic: the methods become callable as soon as the object exists, before `Initialize()` has run, so a call can reach a plugin with no `IShell`, no configuration and null members. This also applies to a helper base class constructor (e.g. `AbstractPlugin`) when its source is part of the reviewed code. This case is also reported by rule_29.

**Where to look:** Plugin class constructor definition.

**Violation pattern:** Constructor body contains non-trivial initialization logic (beyond lifecycle logging).

```cpp
// WRONG:
Dictionary::Dictionary() {
    _config.FromString("...");
    _service = GetService();
}

// Correct:
Dictionary::Dictionary()
    : _service(nullptr)
    , _config()
{
    // empty
}

// WRONG: JSON-RPC methods callable before Initialize()
DisplayInfo::DisplayInfo() : PluginHost::JSONRPC() {
    Register<void, JsonData::DisplayInfo::DisplayinfoData>(_T("displayinfo"), &DisplayInfo::get_displayinfo, this);
}

// Correct: register in Initialize() once the handlers' dependencies are ready
// (reference: ThunderNanoServices Cobalt/Cobalt.cpp)
```

**Citation format:** `[PluginName.cpp:LINE] Constructor contains initialization logic`

---

### rule_25

**service->Register/Unregister Pairing** | `violation` | *Conditional: skip if plugin does not call `service->Register()`*

**What to check:** Every `service->Register()` call in `Initialize()` must be matched by a `service->Unregister()` call in `Deinitialize()`.

**Where to look:** `Initialize()` for `service->Register()` calls; `Deinitialize()` for matching `service->Unregister()` calls.

**Violation pattern:** `service->Register()` in `Initialize()` not matched by `service->Unregister()` in `Deinitialize()`.

```cpp
// WRONG:
string Initialize(PluginHost::IShell* service) {
    service->Register(_notification);
}
void Deinitialize(PluginHost::IShell* service) {
    // service->Unregister(_notification) missing
}

// Correct:
void Deinitialize(PluginHost::IShell* service) {
    service->Unregister(_notification);
}
```

**Citation format:** `[PluginName.cpp:LINE] service->Register() without matching Unregister() in Deinitialize()`

---

### rule_26

**Initialize Returns Error String on Failure** | `violation`

**What to check:** `Initialize()` must return a non-empty error string on every failure path. Returning an empty string on failure prevents Thunder from knowing initialization failed.

**Where to look:** All return statements in `Initialize()`.

**Violation pattern:** `Initialize()` returns empty string on a failure condition.

```cpp
// WRONG:
string Initialize(PluginHost::IShell* service) {
    if (service == nullptr) {
        return string();  // empty string does not signal failure
    }
    return string();
}

// Correct:
string Initialize(PluginHost::IShell* service) {
    if (service == nullptr) {
        return "Service pointer is null";
    }
    return string();  // success
}
```

**Citation format:** `[PluginName.cpp:LINE] Initialize() returns empty string on failure condition`

---

### rule_27

**No Manual Deinitialize() in Initialize** | `violation`

**What to check:** `Initialize()` must never call `Deinitialize()` directly. On failure paths, cleanup must be done explicitly and only for resources acquired on that path. Critically: framework member pointers (e.g. `_service`) that were assigned **before** the failing step must NOT be set to `nullptr` on the failure path — Thunder does not call `Deinitialize()` after a failed `Initialize()`, so the nullptr assignment is redundant and breaks `Deinitialize()`'s `ASSERT(_service == service)` if it is ever reached. Exception: it is correct to `Release()` and null pointers that were acquired **at** the failing step (e.g. undo a `Root()` or `QueryInterface()` result that returned non-null).

**Where to look:** The full `Initialize()` body — all failure return paths.

**Violation pattern:** `Initialize()` calls `Deinitialize()` directly; OR nulls a framework pointer (`_service = nullptr`) on a failure path when that pointer was assigned before the failure point.

```cpp
// WRONG:
string Initialize(PluginHost::IShell* service) {
    _service = service;
    _service->AddRef();
    if (!Setup()) {
        Deinitialize(service);  // do not call Deinitialize from Initialize
        return "Setup failed";
    }
    return string();
}

// Correct:
string Initialize(PluginHost::IShell* service) {
    _service = service;
    _service->AddRef();
    if (!Setup()) {
        _service->Release();
        _service = nullptr;
        return "Setup failed";
    }
    return string();
}
```

**Citation format:** `[PluginName.cpp:LINE] Initialize() calls Deinitialize() — handle failures explicitly`

---

### rule_28

**No Plugin Lifecycle Dependencies in Destructor** | `violation`

**What to check:** The plugin destructor must not contain logic that depends on the plugin lifecycle (`Initialize()`/`Deinitialize()`) — no `Release()` on COM interfaces acquired in `Initialize()`, no `Unregister()` calls, no `service->*` interactions. That cleanup belongs in `Deinitialize()`. General C++ cleanup that does not depend on framework or lifecycle state (e.g. deleting plain C++ objects, closing handles not managed by the framework) is acceptable. `SYSLOG`/`TRACE` lifecycle tracing calls are harmless and are not flagged.

**Where to look:** Plugin class destructor definition.

**Violation pattern:** Destructor contains logic that depends on the plugin lifecycle (framework pointers, COM interfaces, service registrations).

```cpp
// WRONG:
Dictionary::~Dictionary() {
    if (_service != nullptr) {
        _service->Release();   // depends on plugin lifecycle — belongs in Deinitialize()
    }
}

// Correct:
Dictionary::~Dictionary() {
    // No plugin lifecycle dependencies here — cleanup is in Deinitialize()
}
```

**Citation format:** `[PluginName.cpp:LINE] Destructor contains plugin lifecycle-dependent logic — move to Deinitialize()`

---

## Phase 5 — Implementation

---

### rule_29

**JSON-RPC Register/Unregister Pairing** | `violation` | *Conditional: skip if plugin registers no JSON-RPC handlers anywhere*

**What to check:** Every JSON-RPC handler must be registered in `Initialize()` — not in the constructor — and unregistered in `Deinitialize()`.
- A handler registered in the constructor (`Register<>()`, `Property<>()`, `Exchange::JXxx::Register(*this, ...)`, `registerMethod()`) is callable before `Initialize()` has set up `IShell`, configuration and members. A plugin's lifecycle is guaranteed only between `Initialize()` and `Deinitialize()`. Register in `Initialize()` after the objects the handlers use are ready (reference: ThunderNanoServices `Cobalt/Cobalt.cpp` calls `RegisterAll()` and `Exchange::JApplication::Register(*this, _application)` only after `_application` is obtained). This case is also reported by rule_24.
- Every handler registered in `Initialize()` needs a matching `Unregister()` (or `JXxx::Unregister(*this)` / `UnregisterAll()`) in `Deinitialize()`. Unregistering only in the destructor does not count. Missing unregistration causes stale handler references after plugin deactivation.

**Where to look:** The constructor, `Initialize()` and any helper they call for registrations; `Deinitialize()` for matching unregistrations.

**Violation pattern:** JSON-RPC handler registered in the constructor, or registered in `Initialize()` but not unregistered in `Deinitialize()`.

```cpp
// WRONG:
string Initialize(PluginHost::IShell* service) {
    Register<Params, Result>(_T("method"), &PluginName::Method, this);
}
void Deinitialize(PluginHost::IShell* service) {
    // Unregister(_T("method")) missing
}

// Correct:
void Deinitialize(PluginHost::IShell* service) {
    Unregister(_T("method"));
}

// WRONG: registered in the constructor — callable before Initialize()
PluginName::PluginName() : PluginHost::JSONRPC() {
    Register<Params, Result>(_T("method"), &PluginName::Method, this);
}

// Correct: constructor stays empty; register in Initialize(), unregister in Deinitialize()
PluginName::PluginName() : PluginHost::JSONRPC() { }
string PluginName::Initialize(PluginHost::IShell* service) {
    // ... set up everything the handlers use ...
    Register<Params, Result>(_T("method"), &PluginName::Method, this);
    return string();
}
```

**Citation format:** `[PluginName.cpp:LINE] JSON-RPC handler registered in constructor / not unregistered in Deinitialize()`

---

### rule_30

**SinkType Pattern for Subscribers** | `violation` | *Conditional: skip if plugin has no notification subscriptions*

**What to check:** Notification subscriber classes must follow the SinkType pattern — properly inheriting from the notification interface and implementing all required callbacks.

**Where to look:** All notification handler class declarations.

**Violation pattern:** Notification subscriber class does not properly implement the SinkType pattern.

```cpp
// WRONG:
class MyNotification {   // not inheriting IPlugin::INotification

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
```

**Citation format:** `[PluginName.h:LINE] Notification subscriber does not follow SinkType pattern`

---

### rule_31

**No Hardcoded Paths** | `violation`

**What to check:** No hardcoded filesystem paths in plugin code. Paths must come from configuration or be constructed from Thunder's data path API.

**Where to look:** All function bodies and member initializers — look for string literals that resemble filesystem paths (`/usr/`, `/etc/`, `/tmp/`, `C:\`, etc.).

**Violation pattern:** Hardcoded filesystem path found in plugin code.

```cpp
// WRONG:
string configFile = "/etc/myapp/config.json";
string dataDir = "/var/lib/thunder/data/";

// Correct:
string configFile = service->DataPath() + "config.json";
// Or: _config.DataPath.Value()
```

**Citation format:** `[PluginName.cpp:LINE] Hardcoded filesystem path`

---

## Phase 5C — Out-of-Process (OOP)

---

### rule_32

**OOP Connection Termination in Deinitialize** | `violation` | *Conditional: skip if plugin is not out-of-process*

**What to check:** `Deinitialize()` must properly terminate the OOP connection — release the remote implementation interface and terminate/release the connection channel.

**Where to look:** `Deinitialize()` body in OOP plugins using `IRemoteConnection`.

**Violation pattern:** OOP connection not properly terminated in `Deinitialize()`.

```cpp
// WRONG:
void Deinitialize(PluginHost::IShell* service) {
    // OOP connection not cleaned up
}

// Correct:
void Deinitialize(PluginHost::IShell* service) {
    if (_implementation != nullptr) {
        _implementation->Release();
        _implementation = nullptr;
    }
    if (_connection != nullptr) {
        _connection->Terminate();
        _connection->Release();
        _connection = nullptr;
    }
}
```

**Citation format:** `[PluginName.cpp:LINE] OOP connection not terminated in Deinitialize()`

---

### rule_33

**connectionId Checked in IRemoteConnection Callbacks** | `violation` | *Conditional: skip if plugin does not implement `IRemoteConnection::INotification`*

**What to check:** In every `IRemoteConnection` callback (`Activated`, `Deactivated`, `Terminated`), the `connectionId` parameter must be checked against the plugin's stored connection ID before taking any action.

**Where to look:** All `IRemoteConnection::INotification` callback implementations.

**Violation pattern:** `IRemoteConnection` callback does not check `connectionId` before acting.

```cpp
// WRONG:
void Terminated(const uint32_t id) override {
    // acts without checking if id matches
    _parent.ConnectionTerminated();
}

// Correct:
void Terminated(const uint32_t id) override {
    if (id == _parent._connectionId) {
        _parent.ConnectionTerminated();
    }
}
```

**Citation format:** `[PluginName.cpp:LINE] connectionId not checked in IRemoteConnection callback`

---

## Phase 6 — Configuration

---

### rule_34

**Startmode Declaration** | `violation` | *Conditional: skip if no `.conf.in` file exists*

**What to check:** The `.conf.in` file must declare an explicit `startmode`. Exception for pre-Thunder 5.0 plugins (`namespace WPEFramework`): if `autostart` is present and `startmode` is absent, downgrade to `suggestion` (autostart is the valid legacy equivalent). For Thunder 5.0+ plugins (`namespace Thunder`), `startmode` is mandatory regardless of `autostart`.

**Where to look:** `PluginName.conf.in`; also check the plugin namespace to determine Thunder version.

**Violation pattern:** `startmode` field absent from `.conf.in` (and no `autostart` fallback for pre-5.0 plugins).

```ini
# Correct — add to PluginName.conf.in:
startmode = Activated
```

**Citation format:** `[PluginName.conf.in:LINE] startmode field missing`

---

### rule_35

**Config Core::JSON::Container** | `violation` | *Conditional: skip if plugin has no configuration class*

**What to check:** The plugin configuration class must inherit `Core::JSON::Container`. Config classes that don't inherit `Core::JSON::Container` won't parse configuration correctly.

**Where to look:** The `Config` class declaration.

**Violation pattern:** `Config` class does not inherit `Core::JSON::Container`.

```cpp
// WRONG:
class Config {
public:
    string Root;
};

// Correct:
class Config : public Core::JSON::Container {
public:
    Config() : Core::JSON::Container() {
        Add(_T("root"), &Root);
    }
    Core::JSON::String Root;
};
```

**Citation format:** `[PluginName.h:LINE] Config class missing Core::JSON::Container inheritance`

---

### rule_36

**No Hardcoded Numeric Tuning Parameters** | `suggestion`

**What to check:** Numeric tuning parameters (timeouts, buffer sizes, retry counts, thresholds) must come from the `Config` class, not be hardcoded inline. Structural constants (`0`, `1`, `-1`, array indices) are acceptable inline.

**Where to look:** All function bodies and class member initializations.

**Violation pattern:** Hardcoded numeric tuning parameter.

```cpp
// WRONG:
Core::Thread::Run(5000);    // hardcoded 5-second timeout
if (retries > 3) { ... }    // hardcoded retry count

// Correct:
Core::Thread::Run(_config.Timeout.Value());
if (retries > _config.MaxRetries.Value()) { ... }
```

**Citation format:** `[PluginName.cpp:LINE] Hardcoded numeric tuning parameter — move to Config`

---

## Phase 7 — CMake

---

### rule_37

**CXX_STANDARD Uses Thunder Variable** | `violation` | *Conditional: skip if `CMakeLists.txt` does not set `CXX_STANDARD`*

**What to check:** If `CXX_STANDARD` is set in `CMakeLists.txt`, it must use `${CXX_STD}` (the Thunder build system variable) rather than a hardcoded value.

**Where to look:** `CMakeLists.txt`.

**Violation pattern:** `CXX_STANDARD` set to a hardcoded value.

```cmake
# WRONG:
set_target_properties(${MODULE_NAME} PROPERTIES CXX_STANDARD 14)

# Correct:
set_target_properties(${MODULE_NAME} PROPERTIES CXX_STANDARD ${CXX_STD})
```

**Citation format:** `[CMakeLists.txt:LINE] CXX_STANDARD hardcoded — use ${CXX_STD}`

---

### rule_85

**JSON-RPC Definitions Library Linked** | `violation` | *Conditional: skip if the plugin includes no generated JSON-RPC header*

**What to check:** If any plugin source file includes a generated JSON-RPC header (`interfaces/json/J*.h`, `interfaces/json/JsonData_*.h`, `qa_interfaces/json/*`, or `example_interfaces/json/*`), `CMakeLists.txt` must call `find_package(${NAMESPACE}Definitions REQUIRED)` and link `${NAMESPACE}Definitions::${NAMESPACE}Definitions` to the plugin target. An equivalent compatibility shim is also accepted: a `find_package(WPEFrameworkDefinitions)` fallback paired with an `ALIAS` target providing the same `${NAMESPACE}Definitions::${NAMESPACE}Definitions` interface.

**Where to look:** `#include` lines in every plugin source file, then the `find_package` and `target_link_libraries` calls in `CMakeLists.txt`.

**Violation pattern:** Plugin includes generated JSON-RPC headers but `CMakeLists.txt` never finds or links the Definitions library.

```cmake
# WRONG: JSON-RPC headers included, but Definitions library never linked
find_package(${NAMESPACE}Plugins REQUIRED)
target_link_libraries(${MODULE_NAME} PRIVATE ${NAMESPACE}Plugins::${NAMESPACE}Plugins)

# Correct: also find_package and link the Definitions library
find_package(${NAMESPACE}Plugins REQUIRED)
find_package(${NAMESPACE}Definitions REQUIRED)
target_link_libraries(${MODULE_NAME}
    PRIVATE
        ${NAMESPACE}Plugins::${NAMESPACE}Plugins
        ${NAMESPACE}Definitions::${NAMESPACE}Definitions)
```

**Citation format:** `[CMakeLists.txt:LINE] Generated JSON-RPC headers used but ${NAMESPACE}Definitions not linked`

---

### rule_92

**Thunder Libraries Linked for Included Headers** | `violation` | *Conditional: skip if the plugin only includes headers that `${NAMESPACE}Plugins` already provides*

**What to check:** For every Thunder header the plugin includes (all sources and headers, including `Module.h` and includes under `#if`), the library that provides it must be linked to the target that compiles that file. rule_85 keeps the generated JSON-RPC (`interfaces/json/...`) case.

| Include folder | Library | Linked how |
|---|---|---|
| `core/`, `com/`, `messaging/`, `plugins/`, `warningreporting/`, legacy `tracing/tracing.h` | Core, COM, Messaging, Plugins, WarningReporting | Already provided: `${NAMESPACE}Plugins` links them PUBLIC |
| `interfaces/I*.h` | — | Header-only, nothing to link |
| `websocket/` | `${NAMESPACE}WebSocket` | Link explicitly (Plugins links it PRIVATE) |
| `cryptalgo/` | `${NAMESPACE}Cryptalgo` | Link explicitly (Plugins links it PRIVATE) |
| `localtracer/`, `privilegedrequest/`, `processcontainers/`, `hibernate/` | `${NAMESPACE}LocalTracer`, `PrivilegedRequest`, `ProcessContainers`, `Hibernate` | Link explicitly |
| `bluetooth/` (`bluetooth/audio/`) | `${NAMESPACE}Bluetooth` (`BluetoothAudio`) | Link explicitly |
| `definitions/definitions.h` | `${NAMESPACE}Definitions` | Link explicitly (see also rule_85) |
| ThunderClientLibraries: `cryptography/`, `securityagent/`, `compositor/`, `ocdm/`, ... | the matching client library | Link explicitly |

Also a violation: a package that is `find_package`d but never passed to `target_link_libraries`, a link that is only in another `if()` branch than the include, or an include guarded by a macro CMake sets when the package is found while the library is not linked in that case. A header that is included but unused is reported too — the fix is to remove the include.

**Why:** a plugin is a shared library built with undefined symbols allowed, so a missing link still compiles and links. The symbol resolves only at load time because the Thunder process happens to have the library loaded. It breaks with `-Wl,--no-undefined`, in unit-test binaries that link the plugin code, and whenever Thunder stops pulling that library in. Without `find_package` the library's include directories and compile definitions are missing too.

**Real examples:** rdkservices Messenger calls `Crypto::SHA1` (`cryptalgo/Hash.h`) without Cryptalgo; ThunderNanoServices NetworkControl calls `Crypto::Random` without Cryptalgo; rdkservices XCast includes `securityagent/SecurityTokenUtil.h` and calls `find_package(WPEFrameworkSecurityUtil)` but never links it; rdkservices HdmiCecSink / HdmiCec_2 include `websocket/URL.h` and use nothing from it.

**Where to look:** `#include` lines in every plugin source and header, then the `find_package` and `target_link_libraries` calls (with their `if()` branches) in `CMakeLists.txt`.

**Violation pattern:** Plugin includes a Thunder header but `CMakeLists.txt` never links the library that provides it.

```cmake
# WRONG: Messenger.cpp includes cryptalgo/Hash.h and uses Crypto::SHA1, Cryptalgo never linked
find_package(${NAMESPACE}Plugins REQUIRED)
target_link_libraries(${MODULE_NAME} PRIVATE ${NAMESPACE}Plugins::${NAMESPACE}Plugins)

# Correct: find and link every library whose headers are used
find_package(${NAMESPACE}Plugins REQUIRED)
find_package(${NAMESPACE}Cryptalgo REQUIRED)
target_link_libraries(${MODULE_NAME} PRIVATE
    ${NAMESPACE}Plugins::${NAMESPACE}Plugins
    ${NAMESPACE}Cryptalgo::${NAMESPACE}Cryptalgo)

# WRONG: package found but never linked (XCast)
find_package(WPEFrameworkSecurityUtil)
# Correct:
if(WPEFRAMEWORK_SECURITYUTIL_FOUND)
    target_link_libraries(${MODULE_NAME} PRIVATE ${WPEFRAMEWORK_SECURITYUTIL_LIBRARIES})
endif()
```

**Citation format:** `[CMakeLists.txt:LINE] <header> included at [File:LINE] but ${NAMESPACE}<Lib> not linked`

---

## Phase 8 — COM Interface

---

### rule_38

**COM Methods Return Core::hresult** | `violation`

**What to check:** For JSON-RPC interfaces (@json tagged): all methods MUST return `Core::hresult` (violation). For COM-RPC only interfaces (no @json): `Core::hresult` is recommended but not mandatory (suggestion). Exception: notification/event methods (@event) should return void.

**Where to look:** All interface method declarations in plugin header files — focus on pure virtual methods in COM interfaces.

**Violation pattern:** COM interface method does not return `Core::hresult`.

```cpp
// WRONG:
virtual void GetValue(const string& key, string& value) = 0;
virtual bool SetValue(const string& key, const string& value) = 0;

// Correct:
virtual Core::hresult GetValue(const string& key, string& value /* @out */) = 0;
virtual Core::hresult SetValue(const string& key, const string& value) = 0;
```

**Citation format:** `[PluginName.h:LINE] COM interface method does not return Core::hresult`

---

## Holistic Rules

The following rules require reading the full plugin context before evaluating. They span multiple files and patterns.

> **YAML source:** `ThunderTools/PluginQualityAdvisor/rules/thunder-plugin-rules.yaml` → `general_rules` section

---

### rule_39

**#pragma once** | `suggestion` | Category: Conventions

**What to check:** Every header file (`.h`) in the plugin uses `#pragma once` as its include guard — not legacy `#ifndef`/`#define`/`#endif`.

**Where to look:** All `.h` files in the plugin folder.

**Violation pattern:** A header file uses legacy `#ifndef` include guard instead of `#pragma once`.

```cpp
// WRONG:
#ifndef DICTIONARY_H
#define DICTIONARY_H
// ...
#endif

// Correct:
#pragma once
// ...
```

**Citation format:** `[FileName.h:1] Missing #pragma once — uses legacy include guard`

---

### rule_40

**Apache 2.0 Copyright Header** | `suggestion` | Category: Conventions

**What to check:** Every source file (`.cpp`, `.h`) starts with the standard Apache 2.0 copyright header block.

**Where to look:** First 20 lines of every source file.

**Violation pattern:** Source file is missing the Apache 2.0 copyright header.

```cpp
// Correct — top of every file:
/*
 * If not stated otherwise in this file or this component's LICENSE file the
 * following copyright and licenses apply:
 *
 * Copyright 2024 Metrological
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * ...
 */
```

**Citation format:** `[FileName.cpp:1] Missing Apache 2.0 copyright header`

---

### rule_41

**Reverse-Order Cleanup** | `violation` | Category: Lifecycle Integrity

**What to check:** `Deinitialize()` must release resources in the reverse order of how they were acquired in `Initialize()`. This prevents use-after-free when later resources depend on earlier ones.

**Where to look:** Compare acquisition order in `Initialize()` with release order in `Deinitialize()`.

**Violation pattern:** Resources released in the same order as acquired (not reversed).

```cpp
// Initialize acquires: _service -> _impl -> _notification
// Deinitialize should release: _notification -> _impl -> _service

// WRONG:
void Deinitialize(PluginHost::IShell* service) {
    _service->Release(); _service = nullptr;      // first acquired, first released
    _impl->Release(); _impl = nullptr;
}

// Correct:
void Deinitialize(PluginHost::IShell* service) {
    service->Unregister(_notification);           // last acquired, first released
    _impl->Release(); _impl = nullptr;
    _service->Release(); _service = nullptr;      // first acquired, last released
}
```

**Citation format:** `[PluginName.cpp:LINE] Cleanup order does not reverse acquisition order`

---

### rule_42

**Observer Locking** | `violation` | Category: Concurrency

**What to check:** Observer/notification lists must be protected by a lock (`Core::CriticalSection`) when iterated and when observers are added or removed — to prevent data races from concurrent callback dispatch vs. registration changes.

**Where to look:** Observer container access (iteration in notification dispatch, `push_back`/`erase` in Register/Unregister).

**Violation pattern:** Observer list accessed without lock held.

```cpp
// WRONG:
void NotifyObservers() {
    for (auto& obs : _observers) {  // no lock — race with Register/Unregister
        obs->StateChanged();
    }
}

// Correct:
void NotifyObservers() {
    _adminLock.Lock();
    auto copy = _observers;  // copy under lock
    _adminLock.Unlock();
    for (auto& obs : copy) {
        obs->StateChanged();
    }
}
```

**Citation format:** `[PluginName.cpp:LINE] Observer list iterated without lock`

---

### rule_43

**AddRef/Release Balance** | `violation` | Category: COM Safety

**What to check:** Every `AddRef()` call on a COM interface is balanced by exactly one `Release()` call across all code paths — including error/early-return paths. No leaks, no double-releases.

**Where to look:** All COM interface pointer acquisitions and their corresponding release paths.

**Violation pattern:** `AddRef()` without matching `Release()` on an error path, or `Release()` called twice.

```cpp
// WRONG — leak on error path:
_impl = service->Root<IPlugin>();
if (_impl != nullptr) {
    if (!Setup()) {
        return "Setup failed";  // _impl leaked — never released
    }
}

// Correct:
_impl = service->Root<IPlugin>();
if (_impl != nullptr) {
    if (!Setup()) {
        _impl->Release();
        _impl = nullptr;
        return "Setup failed";
    }
}
```

**Citation format:** `[PluginName.cpp:LINE] COM interface leaked on error path — missing Release()`

---

### rule_44

**CMake NAMESPACE Variable** | `suggestion` | Category: Conventions

**What to check:** `CMakeLists.txt` uses `${NAMESPACE}` for target naming and installation paths as per Thunder build conventions.

**Where to look:** `CMakeLists.txt` — target names, install paths, and project declarations.

**Violation pattern:** Hardcoded namespace string used instead of `${NAMESPACE}`.

```cmake
# WRONG:
install(TARGETS ${MODULE_NAME} DESTINATION lib/thunder/plugins)

# Correct:
install(TARGETS ${MODULE_NAME} DESTINATION ${CMAKE_INSTALL_PREFIX}/lib/${NAMESPACE}/plugins)
```

**Citation format:** `[CMakeLists.txt:LINE] Hardcoded namespace — use ${NAMESPACE}`

---

### rule_45

**Handlers Must Not Block** | `violation` | Category: Concurrency

**What to check:** No notification handler (`IPlugin::INotification`, `IRemoteConnection::INotification` callbacks) performs blocking operations — no network calls, file I/O, sleep, or synchronous waiting on the framework's callback thread.

**Where to look:** All `Activated()`, `Deactivated()`, `Unavailable()`, and `Terminated()` callback bodies.

**Violation pattern:** Blocking call inside a notification handler.

```cpp
// WRONG:
void Activated(const string& callsign, PluginHost::IShell* shell) override {
    std::this_thread::sleep_for(std::chrono::seconds(5));  // blocks framework thread
    auto data = HttpGet("http://...");                      // blocks on network
}

// Correct:
void Activated(const string& callsign, PluginHost::IShell* shell) override {
    _parent.ScheduleWork(callsign);  // dispatch to WorkerPool
}
```

**Citation format:** `[PluginName.cpp:LINE] Blocking operation in notification callback`

---

### rule_46

**No Activate/Deactivate from Handlers** | `violation` | Category: Concurrency

**What to check:** No notification callback directly calls `service->Activate()` or `service->Deactivate()` — this causes deadlock because those methods acquire the same framework lock that dispatches callbacks.

**Where to look:** All notification callback bodies.

**Violation pattern:** `Activate()` or `Deactivate()` called from inside a notification handler.

```cpp
// WRONG:
void Deactivated(const string& callsign, PluginHost::IShell* shell) override {
    _service->Activate(PluginHost::IShell::REQUESTED);  // DEADLOCK
}

// Correct:
void Deactivated(const string& callsign, PluginHost::IShell* shell) override {
    // Schedule activation on WorkerPool instead
    Core::IWorkerPool::Instance().Submit(Core::ProxyType<ActivateJob>(*this));
}
```

**Citation format:** `[PluginName.cpp:LINE] Activate/Deactivate called from notification handler — causes deadlock`

---

### rule_47

**Shared State Protected by CriticalSection** | `violation` | Category: Concurrency

**What to check:** Every member variable accessed from both the main thread (Initialize/Deinitialize, JSON-RPC handlers) and notification callbacks must be protected by a `Core::CriticalSection` lock.

**Where to look:** Member variables modified in handlers AND accessed in other methods without locking.

**Violation pattern:** Shared member accessed from multiple threads without lock.

```cpp
// WRONG:
void Activated(...) override { _isReady = true; }    // callback thread
uint32_t GetStatus(...) { return _isReady ? 1 : 0; } // JSON-RPC thread — no lock

// Correct:
void Activated(...) override {
    _adminLock.Lock();
    _isReady = true;
    _adminLock.Unlock();
}
uint32_t GetStatus(...) {
    _adminLock.Lock();
    bool ready = _isReady;
    _adminLock.Unlock();
    return ready ? 1 : 0;
}
```

**Citation format:** `[PluginName.cpp:LINE] Shared member '_isReady' accessed without lock`

---

### rule_48

**No Lock Held During Framework Callbacks** | `suggestion` | Category: Concurrency

**What to check:** Flag any pattern where a lock (`_adminLock`) is held at the point where the plugin calls back into the Thunder framework (`service->Submit()`, `Notify()`, `Activate()`, `Deactivate()`, or notification dispatch). Holding a lock across such a call risks deadlock if the framework re-enters the plugin on the same thread. Advise the developer to reconsider: either release the lock before the framework call, or confirm through careful analysis that re-entrancy on that code path is impossible.

**Where to look:** Code paths that hold `_adminLock` and then call framework methods.

**Violation pattern:** Lock held at the point of a framework callback — flag as advisory and request the developer to verify re-entrancy safety.

```cpp
// WRONG:
_adminLock.Lock();
_state = newState;
_service->Submit(PluginHost::IShell::ACTIVATED, this);  // framework call while locked
_adminLock.Unlock();

// Correct:
_adminLock.Lock();
_state = newState;
_adminLock.Unlock();
_service->Submit(PluginHost::IShell::ACTIVATED, this);  // lock released first
```

**Citation format:** `[PluginName.cpp:LINE] Framework callback called while holding _adminLock`

---

### rule_49

**Worker Jobs Safe After Deinitialize** | `warning` | Category: Concurrency

**What to check:** Worker job `Dispatch()` methods must not access stale/null framework pointers after `Deinitialize()` has run. The specific mechanism is implementation-dependent (flag check, job cancellation, thread join, atomic state, etc.) — what matters is the outcome is guaranteed.

**Where to look:** All `IJob::Dispatch()` or WorkerPool job implementations.

**Violation pattern:** Job dispatches without checking whether plugin has been deinitialized.

```cpp
// WRONG:
void Dispatch() override {
    _parent._service->DoSomething();  // _service may be nullptr after Deinitialize
}

// Correct:
void Dispatch() override {
    _parent._adminLock.Lock();
    if (_parent._service == nullptr) {
        _parent._adminLock.Unlock();
        return;  // plugin already deinitialized
    }
    auto* svc = _parent._service;
    _parent._adminLock.Unlock();
    svc->DoSomething();
}
```

**Citation format:** `[PluginName.cpp:LINE] Worker job does not check deinitialize guard before using framework pointers`

---

### rule_50

**File Descriptors / Sockets Wrapped in RAII** | `violation` | Category: Resource Management

**What to check:** All file descriptors, sockets, and OS handles are wrapped in RAII types or explicitly closed in `Deinitialize()`. They must never be leaked on any code path. More broadly, prefer Thunder-provided abstractions (`Core::DataElementFile`, `Core::SocketPort`, etc.) over raw system calls (`open`, `socket`, `fopen`) wherever Thunder provides an equivalent.

**Where to look:** All `open()`, `socket()`, `fopen()` calls and their corresponding close paths.

**Violation pattern:** File descriptor or socket opened but not closed on all paths (including error paths).

```cpp
// WRONG:
int fd = open("/dev/input0", O_RDONLY);
if (error) return "Failed";  // fd leaked

// Correct:
Core::DataElementFile _file;  // RAII — auto-closes on destruction
// Or explicit:
void Deinitialize(...) {
    if (_fd >= 0) { close(_fd); _fd = -1; }
}
```

**Citation format:** `[PluginName.cpp:LINE] File descriptor not closed on error path`

---

```cpp

```

---

### rule_51

**Config Errors Return Non-Empty from Initialize** | `violation` | Category: Lifecycle Integrity

**What to check:** All configuration errors (missing required fields, invalid values, out-of-range values) must cause `Initialize()` to return a non-empty error string. Silently accepting bad config leads to undefined runtime behavior.

**Where to look:** Configuration parsing in `Initialize()` — all branches after `FromString()` or `Config` field access.

**Violation pattern:** Configuration error detected but `Initialize()` still returns empty string (success).

```cpp
// WRONG:
_config.FromString(service->ConfigLine());
if (_config.Port.Value() == 0) {
    SYSLOG(Logging::Error, "Invalid port");
    // falls through to return string() — Thunder thinks init succeeded
}
return string();

// Correct:
_config.FromString(service->ConfigLine());
if (_config.Port.Value() == 0) {
    return "Configuration error: port must be non-zero";
}
return string();
```

**Citation format:** `[PluginName.cpp:LINE] Config error not reported — Initialize() returns empty string`

---

### rule_52

**interface->Register/Unregister Pairing** | `violation` | Category: JSON-RPC Compliance

**What to check:** Every `interface->Register()` call (registering a notification/callback on a non-service COM interface) must be matched by `interface->Unregister()` in `Deinitialize()`.

**Where to look:** `Initialize()` for `_impl->Register(...)` calls; `Deinitialize()` for matching `_impl->Unregister(...)`.

**Violation pattern:** Interface notification registered but not unregistered in `Deinitialize()`.

```cpp
// WRONG:
string Initialize(...) {
    _impl->Register(_sink);
}
void Deinitialize(...) {
    _impl->Release(); _impl = nullptr;
    // _impl->Unregister(_sink) missing — dangling callback
}

// Correct:
void Deinitialize(...) {
    _impl->Unregister(_sink);   // unregister BEFORE release
    _impl->Release(); _impl = nullptr;
}
```

**Citation format:** `[PluginName.cpp:LINE] interface->Register() without matching Unregister() in Deinitialize()`

---

### rule_53

**Handler Registration Order in Initialize/Deinitialize** | `violation` | Category: JSON-RPC Compliance

**What to check:** (1) Notification handlers must be registered **after** the interfaces they observe are fully acquired. (2) `service->Unregister()` must be the **FIRST** operation in `Deinitialize()` — before any resource release, interface release, or state teardown. The plugin must stop receiving `IPlugin::INotification` callbacks before it begins releasing its own resources. If `Unregister()` happens late, a notification callback can fire on a partially-deinitialized plugin and access already-released state.

**Where to look:** Ordering of `Register()`/`Unregister()` calls in `Initialize()`/`Deinitialize()`; specifically confirm `service->Unregister()` is the first statement in `Deinitialize()`.

**Violation pattern:** Handler registered before interface is ready; OR `service->Unregister()` is not the first operation in `Deinitialize()`.

```cpp
// WRONG:
void Deinitialize(...) {
    _impl->Release(); _impl = nullptr;  // release first
    service->Unregister(_notification); // unregister after — callback may fire on null _impl
}

// Correct:
void Deinitialize(...) {
    service->Unregister(_notification); // unregister first
    _impl->Release(); _impl = nullptr;  // then release
}
```

**Citation format:** `[PluginName.cpp:LINE] Handler unregistered after interface release — wrong order`

---

### rule_54

**Use Core::ERROR_\* for Handler Failure Codes** | `violation` | Category: JSON-RPC Compliance

**What to check:** All failure returns in JSON-RPC handlers and COM interface method implementations must use `Core::ERROR_*` named constants — not raw numeric literals.

**Where to look:** Return statements in handler methods.

**Violation pattern:** Raw integer returned instead of `Core::ERROR_*` constant.

```cpp
// WRONG:
uint32_t SetValue(...) {
    if (!valid) return 1;      // raw integer
    if (!found) return 0x80004005;  // Windows HRESULT
}

// Correct:
uint32_t SetValue(...) {
    if (!valid) return Core::ERROR_GENERAL;
    if (!found) return Core::ERROR_UNKNOWN_KEY;
}
```

**Citation format:** `[PluginName.cpp:LINE] Raw integer error code — use Core::ERROR_* constant`

---

```cpp

```

---

### rule_55

**Event Constants and Typed JSON Payloads** | `warning` | Category: JSON-RPC Compliance

**What to check:** Event names are defined as named constants (not inline string literals). Do NOT use `JsonData::*` classes directly - these are internal generated glue code that can change. Use the generated event/notify methods instead of raw `Notify()` with manually constructed JSON.

**Where to look:** All `Notify()` or event dispatch calls.

**Violation pattern:** Inline string literal for event name, or untyped payload.

```cpp
// WRONG:
Notify("stateChanged", "{\"state\":\"active\"}");  // inline string, untyped

// Correct:
static constexpr auto EVT_STATE_CHANGED = _T("stateChanged");
// Use the generated event method instead:
// The generated J<Interface>.h provides type-safe event dispatch
// e.g. Event_StateChanged(state); // auto-generated, type-safe
```

**Citation format:** `[PluginName.cpp:LINE] Event name is inline string — define as named constant`

---

### rule_56

**COM Reference Counting Correctness** | `violation` | Category: COM Safety

**What to check:** COM reference counting is correctly maintained across all code paths — `AddRef` when storing a new copy, `Release` when done, no double-release or leak on any path including error paths.

**Where to look:** All COM interface pointer assignments, returns, and storage patterns.

**Violation pattern:** Interface pointer stored without `AddRef`, or released twice, or not released on error path.

```cpp
// WRONG — double release:
_impl->Release();
// ... later in same function ...
_impl->Release();  // double release — undefined behavior

// WRONG — missing AddRef when copying:
IPlugin* copy = _impl;  // no AddRef — two owners, one ref count

// Correct:
IPlugin* copy = _impl;
copy->AddRef();  // now balanced
// ... use copy ...
copy->Release();
```

**Citation format:** `[PluginName.cpp:LINE] COM reference counting incorrect — double release / missing AddRef`

---

### rule_57

**No Hard Inter-Plugin Dependencies** | `warning` | Category: Inter-Plugin Design

**What to check:** The plugin uses the observer pattern and dynamic interface acquisition (`QueryInterfaceByCallsign`, `IPlugin::INotification`) for inter-plugin communication — no hard compile-time or startup-time dependencies.

**Where to look:** `#include` directives, `Initialize()` for hardcoded callsign requirements.

**Violation pattern:** Plugin fails to start if another specific plugin is not present.

```cpp
// WRONG:
#include "../OtherPlugin/OtherPlugin.h"  // compile-time dependency
auto* other = static_cast<OtherPlugin*>(GetPlugin("OtherPlugin"));

// Correct:
auto* other = _service->QueryInterfaceByCallsign<IOtherInterface>("OtherPlugin");
if (other != nullptr) {
    other->DoWork();
    other->Release();
}
```

**Citation format:** `[PluginName.cpp:LINE] Hard dependency on another plugin — use dynamic acquisition`

---

### rule_58

**JSON-RPC Handlers Are Re-entrant Safe** | `violation` | Category: Concurrency

**What to check:** All JSON-RPC handlers are safe for concurrent invocation — they either access only local state or properly lock shared state before access.

**Where to look:** All JSON-RPC handler bodies that access class member variables.

**Violation pattern:** Handler reads/writes shared state without lock.

```cpp
// WRONG:
uint32_t GetCount(...) {
    return _count;  // no lock — may race with notification thread modifying _count
}

// Correct:
uint32_t GetCount(...) {
    _adminLock.Lock();
    uint32_t count = _count;
    _adminLock.Unlock();
    return count;
}
```

**Citation format:** `[PluginName.cpp:LINE] JSON-RPC handler accesses shared state without lock`

---

### rule_59

**IPlugin::INotification Callbacks Must Not Block** | `violation` | Category: Concurrency

**What to check:** No `IPlugin::INotification` callback (`Activated`, `Deactivated`, `Unavailable`) blocks the calling thread — no synchronous waits, no contended mutex acquisitions, no I/O operations.

**Where to look:** All `IPlugin::INotification` callback implementations.

**Violation pattern:** Blocking operation inside a plugin notification callback.

```cpp
// WRONG:
void Deactivated(const string& callsign, PluginHost::IShell*) override {
    _adminLock.Lock();  // may block if held by long operation
    WriteLogToFile(callsign);  // I/O blocks
    _adminLock.Unlock();
}

// Correct:
void Deactivated(const string& callsign, PluginHost::IShell*) override {
    // schedule work, don't block
    _parent.ScheduleCleanup(callsign);
}
```

**Citation format:** `[PluginName.cpp:LINE] INotification callback performs blocking operation`

---

### rule_60

**Lock Scope Minimized** | `suggestion` | Category: Concurrency

**What to check:** Critical sections are held for the minimum time necessary — only the actual shared state access. No I/O, no blocking operations, no framework callbacks while holding a lock.

**Where to look:** All `_adminLock.Lock()` ... `_adminLock.Unlock()` spans.

**Violation pattern:** Lock held during I/O, sleep, or framework call.

```cpp
// WRONG:
_adminLock.Lock();
_data = FetchFromNetwork();    // blocks while locked
ProcessData(_data);
_adminLock.Unlock();

// Correct:
auto data = FetchFromNetwork();  // do I/O outside lock
_adminLock.Lock();
_data = data;                    // only protect the assignment
_adminLock.Unlock();
```

**Citation format:** `[PluginName.cpp:LINE] Lock held during blocking operation — minimize lock scope`

---

### rule_61

**Plugin Threads Joined in Deinitialize** | `violation` | Category: Concurrency

**What to check:** All threads started by the plugin are explicitly stopped and joined in `Deinitialize()` before it returns. Threads left running after `Deinitialize()` access null pointers.

**Where to look:** Thread creation (in `Initialize()` or during operation) and `Deinitialize()` for join/stop.

**Violation pattern:** Thread started but not joined/stopped in `Deinitialize()`.

```cpp
// WRONG:
void Deinitialize(...) {
    _service->Release(); _service = nullptr;
    // _workerThread still running — will access _service
}

// Correct:
void Deinitialize(...) {
    _workerThread.Stop();   // signal stop
    _workerThread.Wait();   // join — wait for exit
    _service->Release(); _service = nullptr;
}
```

**Citation format:** `[PluginName.cpp:LINE] Thread not joined in Deinitialize() — may access stale pointers`

---

### rule_62

**Deinitialize Pointer Safety** | `violation` | Category: Lifecycle & State Integrity

**What to check:** (1) Every pointer member is explicitly set to nullptr in Deinitialize() after being released, so a double-Deinitialize cannot cause a double-release. (2) No worker thread, background job, or async callback can access framework pointers (IShell*, service pointers, notification interfaces) after Deinitialize() has completed and nulled them.

**Where to look:** Deinitialize() for pointer clearing, and all background tasks/timers/callbacks that use framework pointers.

**Violation pattern:** Pointer released but not set to nullptr, or background task accesses framework pointer without null check.

```cpp
// WRONG — pointer not cleared:
void Deinitialize(PluginHost::IShell* service) override {
    _service->Release();  // released but not nulled — double-Deinitialize = double-release
}

// Correct — pointer cleared after release:
void Deinitialize(PluginHost::IShell* service) override {
    _service->Release();
    _service = nullptr;   // safe against double-Deinitialize
}
```

**Citation format:** `[PluginName.cpp:LINE] Pointer released but not set to nullptr in Deinitialize()`

---

```cpp
// WRONG:
void TimerExpired() {
    _service->Submit(...);  // _service may be nullptr after Deinitialize
}

// Correct:
void TimerExpired() {
    _adminLock.Lock();
    if (_service == nullptr) { _adminLock.Unlock(); return; }
    PluginHost::IShell* svc = _service;
    svc->AddRef();
    _adminLock.Unlock();
    svc->Submit(...);
    svc->Release();
}
```

**Citation format:** `[PluginName.cpp:LINE] Framework pointer accessed without null check after potential Deinitialize()`

---

### rule_63

**hresult Return Values Checked** | `violation` | Category: COM Safety

**What to check:** The return value of every `Core::hresult`-returning COM interface method call is checked and errors handled — never silently discarded.

**Where to look:** All calls to COM interface methods that return `Core::hresult`.

**Violation pattern:** `hresult` return value ignored.

```cpp
// WRONG:
_impl->SetConfiguration(config);  // return value ignored

// Correct:
Core::hresult result = _impl->SetConfiguration(config);
if (result != Core::ERROR_NONE) {
    SYSLOG(Logging::Error, "SetConfiguration failed: %d", result);
    return result;
}
```

**Citation format:** `[PluginName.cpp:LINE] hresult return value from COM call ignored`

---

### rule_64

**ASSERT Only for Programmer Invariants** | `warning` | Category: Code Quality

**What to check:** `ASSERT` is used only for conditions that represent programmer errors (invariants that should never be false in correct code). Never for runtime conditions that can legitimately fail.

**Where to look:** All `ASSERT(...)` calls — evaluate whether the condition can ever be false at runtime.

**Violation pattern:** `ASSERT` on a condition that can fail at runtime (network result, user input, config value).

*(Same principle as rule_42 — this rule targets holistic patterns across the full plugin.)*

**Citation format:** `[PluginName.cpp:LINE] ASSERT on runtime condition`

---

### rule_65

**Security: Logging, Shell, Path, and Error Exposure** | `violation` | Category: Code Quality

**What to check:** The plugin avoids: (1) logging sensitive data (passwords, tokens, PII), (2) executing shell commands with unsanitized external input, (3) exposing internal error details through JSON-RPC responses, (4) path traversal via external inputs.

**Where to look:** All `SYSLOG`/`TRACE` calls, any `system()`/`popen()` calls, JSON-RPC error responses, and path construction from external input.

**Violation pattern:** Sensitive data logged, or shell command built from unvalidated input.

```cpp
// WRONG:
SYSLOG(Logging::Info, "Auth token: %s", token.c_str());  // leaks secret
system(("rm " + userInput).c_str());                      // command injection

// Correct:
SYSLOG(Logging::Info, "Auth token received (length=%d)", token.length());
// Never use system() with external input
```

**Citation format:** `[PluginName.cpp:LINE] Sensitive data logged / unsanitized shell command`

---

```cpp

```

---

### rule_66

**Config Completeness and Resource Cleanup** | `warning` | Category: Code Quality

**What to check:** All configuration fields are registered with `Add()` in the `Config` constructor. All resources acquired based on configuration values are properly released in `Deinitialize()`.

**Where to look:** `Config` class constructor (for `Add()` completeness) and `Deinitialize()` (for config-based resource cleanup).

**Violation pattern:** Config field used but not registered with `Add()`, or config-acquired resource not released.

```cpp
// WRONG:
class Config : public Core::JSON::Container {
    Config() : Core::JSON::Container() {
        Add(_T("port"), &Port);
        // Timeout field used in code but not Add()'d — won't parse
    }
    Core::JSON::DecUInt16 Port;
    Core::JSON::DecUInt32 Timeout;  // missing Add()
};

// Correct:
Config() : Core::JSON::Container() {
    Add(_T("port"), &Port);
    Add(_T("timeout"), &Timeout);
}
```

**Citation format:** `[PluginName.h:LINE] Config field 'Timeout' not registered with Add()`

---

```cpp

```

---

### rule_67

**Observer Classes Private and Nested** | `suggestion` | Category: Conventions

**What to check:** Observer/notification inner classes are declared as `private` nested classes within the plugin class — not exposed as separate public classes in the header.

**Where to look:** Plugin header file — notification class declarations.

**Violation pattern:** Notification class declared outside the plugin class or as public.

```cpp
// WRONG:
class DictionaryNotification : public PluginHost::IPlugin::INotification { ... };
class Dictionary : public PluginHost::IPlugin { ... };

// Correct:
class Dictionary : public PluginHost::IPlugin {
private:
    class Notification : public PluginHost::IPlugin::INotification { ... };
};
```

**Citation format:** `[PluginName.h:LINE] Observer class not nested as private inside plugin class`

---

### rule_68

**No Deprecated JSON-RPC APIs** | `violation` | Category: JSON-RPC Compliance

**What to check:** No deprecated JSON-RPC APIs are used — no legacy `Register` overloads replaced by typed versions, no `IDispatcher`, no `Announce`-style event patterns.

**Where to look:** All JSON-RPC registration and event dispatch code.

**Violation pattern:** Use of deprecated API (e.g. untyped `Register`, legacy event dispatch).

```cpp
// WRONG:
Register("method", [this](const string& params) -> string { ... });  // legacy untyped

// Correct:
Register<JsonData::SetParams, JsonData::SetResult>(_T("method"), &Plugin::Method, this);
```

**Citation format:** `[PluginName.cpp:LINE] Deprecated JSON-RPC API used`

---

```cpp

```

---

### rule_69

**INTERFACE_MAP Mandatory** | `violation` | Category: Conventions

**What to check:** Every class that implements COM interfaces must have a proper INTERFACE_MAP (`BEGIN_INTERFACE_MAP` / `END_INTERFACE_MAP`). If the class implements a JSON-RPC interface, `IDispatch` must be listed in the interface map.

**Where to look:** Plugin class declaration and any COM-implementing classes.

**Violation pattern:** Class implements COM interfaces but lacks `BEGIN_INTERFACE_MAP` / `END_INTERFACE_MAP`, or JSON-RPC class missing `IDispatch` in map.

**Citation format:** `[PluginName.h:LINE] Class missing INTERFACE_MAP`

---

### rule_70

**Logging Uses Thunder TRACE Only (No printf)** | `warning` | Category: Code Quality

**What to check:** The plugin logs **only** through Thunder's TRACE macros — nothing else.

> v3.11.0: rule_93 ("Logging Uses Thunder TRACE Only") was merged into this rule, which previously covered only direct `printf` / `cout` calls. rule_93 is retired and not reused.

| | Logging |
|---|---|
| ✅ Allowed | `TRACE(Trace::Information / Warning / Error / Fatal / Initialisation / Text, (...))`, or a plugin-defined TRACING category · `TRACE_GLOBAL` · `TRACE_DURATION` / `TRACE_DURATION_GLOBAL` · `TRACE_L1`–`TRACE_L5` (debug-only, compiled out unless `_TRACE_LEVEL > 0`) · a helper macro whose definition expands **only** to these |
| ❌ Flagged | Direct console output: `printf` / `vprintf` / `fprintf(stdout\|stderr)` / `vfprintf` / `fputs`/`putchar` to stdout/stderr / `write()` to fd 1 or 2 / `std::cout` / `std::cerr` (one mechanism) · Thunder `SYSLOG` / `SYSLOG_GLOBAL` / `SYSLOG_ANNOUNCE` · RDK `LOGINFO` / `LOGERR` / `LOGWARN` / `LOGDBG` / `LOGTRACE` (`helpers/UtilsLogging.h`, `fprintf(stderr)` in a macro) · plugin logger families (`NMLOG_*`, `DSLOG_*`, `MIRACASTLOG_*`, `TTSLOG_*`, `SAPLOG_*`, `MM_LOG*`) unless they expand only to TRACE · `syslog()` · `RDK_LOG` · GLib `g_message` / `g_print` / `g_warning` / `g_debug` · `std::clog` · `puts` / `perror` · third-party or custom file loggers |

Report **one finding per mechanism** (macro family or API), with its definition, up to 5 call sites and the total count — not one finding per line. In the rdkcentral repositories `LOGINFO`/`LOGERR` alone appear in more than 1,000 files.

**Why:** TRACE goes through Thunder's messaging framework. Every message is tagged with module and category, categories can be switched on and off per plugin at runtime, disabled messages are not even formatted, and output goes wherever the platform routes Thunder messages. Other loggers always format and write, cannot be filtered per plugin, interleave on stdout/stderr, and bypass Thunder's routing.

**Not flagged:** standalone programs with their own `main()`, test and mock code, vendored third-party sources, formatting into a buffer (`sprintf`, `snprintf`, `std::ostringstream`, `Core::Format`) — it prints nothing — `fprintf` to a data file, `ASSERT`, JSON-RPC responses and event payloads, and data files that are not logs.

```cpp
// WRONG
printf("volume=%d\n", volume);                                // direct console output
LOGINFO("volume=%d", volume);                                  // RDK helper: fprintf(stderr) in a macro
SYSLOG(Logging::Startup, (_T("Plugin started")));             // project rule: TRACE only
syslog(LOG_ERR, "open failed: %s", path.c_str());

// Correct
TRACE(Trace::Information, (_T("volume=%d"), volume));
TRACE(Trace::Initialisation, (_T("Plugin started")));
TRACE(Trace::Error, (_T("open failed: %s"), path.c_str()));

// Smallest fix when a shared helper is used everywhere: make the helper expand to TRACE
// #define LOGINFO(fmt, ...) TRACE(Trace::Information, (_T(fmt), ##__VA_ARGS__))
```

**Citation format:** `[PluginName.cpp:LINE] <mechanism> used for logging (<N> calls) — use Thunder TRACE`

---


---

## Extended Rules (rule_71 – rule_84, rule_86 – rule_91)

These rules were added from field review and cover advanced patterns: ILocalDispatcher misuse, AddRef/Release override, COMRPC proxy safety, WorkerPool preference, COMRPC re-entrancy, IController misuse, no curl, no process spawning, no hardcoded callsigns, ProxyType, Core env APIs, no sleep, heavy Initialize, JSONRPC dispatch override, and (rule_86–rule_89, from the RDKV Thunder usage review) RPC client loopback to Thunder, subsystems instead of a provider plugin for availability, acquired-but-unused COM interfaces, mutexes unlocked only by the locking thread, a single Root() per plugin with complete OOP handling, and no activating other plugins from plugin code. (Logging only through Thunder TRACE is rule_70.)

---

### rule_71

**No ILocalDispatcher Usage** | `violation` | Category: Inter-Plugin Design

**What to check:** The plugin must not use ILocalDispatcher for any communication. ILocalDispatcher bypasses Thunder's security token validation, removes per-plugin permission enforcement, and adds unnecessary JSON serialise/deserialise overhead.

**Where to look:** All COMRPC and JSON-RPC call paths.

**Violation pattern:** ILocalDispatcher used for plugin communication.

**Citation format:** `[PluginName.cpp:LINE] ILocalDispatcher used — use direct COMRPC interface`

---

### rule_72

**No AddRef/Release/QueryInterface Override** | `violation` | Category: COM Safety

**What to check:** The plugin must not provide its own implementations of AddRef(), Release(), or QueryInterface(). These are provided by Thunder's reference counting base classes and overriding them breaks COM lifetime correctness.

**Where to look:** All class declarations in the plugin.

**Violation pattern:** Custom AddRef(), Release(), or QueryInterface() implementation found.

**Citation format:** `[PluginName.h:LINE] Custom AddRef/Release/QueryInterface override — use framework base class`

---

### rule_73

**Use PluginSmartInterfaceType for Persistent COMRPC Proxies** | `warning` | Category: Inter-Plugin Design

**What to check:** Persistent COMRPC proxy storage (member variables holding a COMRPC interface to another plugin) must use `PluginSmartInterfaceType` — not a raw pointer and not `RPC::SmartInterfaceType` directly. `PluginSmartInterfaceType` registers for `IPlugin::INotification` and automatically invalidates the reference when the remote plugin deactivates. `RPC::SmartInterfaceType` only fires `Operational()` on COMRPC channel events and does NOT protect against dangling references when a plugin is deactivated while the channel remains up. Exception: proxies to `IController` interfaces do not require this. Exception: a class that inherits `RPC::SmartInterfaceType` as a base class AND manually implements full plugin lifecycle handling via `Operational()` + event registration/unregistration may be acceptable if verified.

**Where to look:** All member variables storing COMRPC interfaces to other plugins; also check for `RPC::SmartInterfaceType` direct usage.

**Violation pattern:** Raw pointer or `RPC::SmartInterfaceType` used for persistent COMRPC proxy storage instead of `PluginSmartInterfaceType`.

**Citation format:** `[PluginName.h:LINE] Raw COMRPC proxy / RPC::SmartInterfaceType — use PluginSmartInterfaceType`

---

### rule_74

**Prefer WorkerPool for Background Tasks** | `warning` | Category: Concurrency

**What to check:** The plugin should use Core::WorkerPool jobs instead of raw thread spawning (std::thread, pthread_create) for one-shot or periodic background tasks. WorkerPool jobs are managed, thread-pooled, and integrate with Thunder's shutdown.

**Detached threads — strict, no exceptions:** every `std::thread` (or pthread) that is detached — `.detach()`, `pthread_detach()`, or a thread object that nothing ever joins — is flagged, one finding per detach site. This includes the "one-shot" pattern: a thread created for a single job (in a notification callback, a JSON-RPC handler, or a per-request helper) and immediately detached. No justification is accepted (short task, "safe" comment, "runs only once"), and the finding is never skipped because the thread body looks harmless.

Why: a new OS thread is created for every job instead of reusing a WorkerPool thread; a burst of events creates a burst of threads; a detached thread cannot be waited for or cancelled, so it can run after `Deinitialize()` and touch destroyed members (rule_61 also reports it when nothing guarantees the thread ends before `Deinitialize()` returns); it does not take part in Thunder's shutdown.

**Correct alternatives:**
- Repeating or re-triggered job: a member `Core::WorkerPool::JobType<T&>` created in the constructor with `*this`, started with `Submit()` / `Reschedule(time)`, work in `T::Dispatch()`, `Revoke()`d in `Deinitialize()`. Reference: ThunderNanoServicesRDK `WebBridge/WebBridge.h:175` (`_cleaner`) — add the `Revoke()` that the reference omits (rule_49).
- Single fire-and-forget job: `Core::IWorkerPool::Instance().Submit(Core::ProxyType<Core::IDispatch>(...))`, guarded so it cannot use the plugin after `Deinitialize()` (rule_49).

A joined, long-lived worker thread (started in `Initialize()`, joined in `Deinitialize()`) is still reported as a warning to prefer WorkerPool, but only detached threads are strict.

**Where to look:** Every thread creation in every file (including lambdas passed to `std::thread` and helper functions); follow each thread object to its `join()` or `detach()`.

**Violation pattern:** Detached one-shot thread, or raw thread used where a WorkerPool job fits.

```cpp
// WRONG: new thread per event, detached — cannot be waited for or cancelled
void StateChange(const PluginHost::IStateControl::state state) override {
    std::thread worker([=]() { DoHibernate(callsign); });
    worker.detach();
}

// Correct: one job object owned by the plugin, run on the WorkerPool
Core::WorkerPool::JobType<Plugin&> _job;          // member, constructed with _job(*this)
void StateChange(...) override { _job.Submit(); } // work happens in Plugin::Dispatch()
void Deinitialize(PluginHost::IShell*) override { _job.Revoke(); /* ... */ }
```

**Citation format:** `[PluginName.cpp:LINE] Detached thread — use Core::WorkerPool job` / `[PluginName.cpp:LINE] Raw thread — prefer Core::WorkerPool job`

---

### rule_75

**No COMRPC Call Inside COMRPC Notification** | `warning` | Category: Concurrency

**What to check:** The plugin must avoid making outbound COMRPC calls from within a COMRPC notification callback. This causes re-entrancy on the same channel, leading to deadlock. Dispatch asynchronously via WorkerPool if needed.

**Where to look:** All COMRPC notification/callback implementations.

**Violation pattern:** Outbound COMRPC call made from within inbound COMRPC callback.

**Citation format:** `[PluginName.cpp:LINE] COMRPC call inside COMRPC notification — dispatch async`

---

### rule_76

**No IController::Persist Calls** | `warning` | Category: Inter-Plugin Design

**What to check:** The plugin must avoid calling IController::Persist(). The Persist/Override feature is disabled on non-debug builds — calling it silently does nothing in production.

**Where to look:** All IController method calls.

**Violation pattern:** IController::Persist() called.

**Citation format:** `[PluginName.cpp:LINE] IController::Persist() — disabled in production builds`

---

### rule_77

**No Direct curl / libcurl Usage** | `warning` | Category: Code Quality

**What to check:** The plugin must not use curl/libcurl directly. Use Thunder's HTTP utilities (Web::Request, Web::Response, Web::WebClient) which provide consistent TLS configuration, proxy handling, and error reporting.

**Where to look:** All HTTP and network calls.

**Violation pattern:** Direct curl/libcurl usage found.

**Citation format:** `[PluginName.cpp:LINE] Direct curl usage — use Thunder Web:: utilities`

---

### rule_78

**No Process Spawning from Plugins** | `violation` | Category: Code Quality

**What to check:** The plugin must not spawn child processes via popen(), system(), fork(), exec() or equivalent. Process spawning blocks the Thunder main thread, leaks file descriptors across OOP boundaries, and is a security risk with unsanitized input.

**Where to look:** All system interaction code.

**Violation pattern:** popen(), system(), fork(), or exec() called from plugin code.

**Citation format:** `[PluginName.cpp:LINE] Process spawning (popen/system/fork) — not allowed in plugins`

---

### rule_79

**No Hardcoded Plugin Callsigns** | `warning` | Category: Inter-Plugin Design

**What to check:** The plugin must not hardcode callsign strings (e.g. "org.rdk.DeviceInfo", "LocationSync"). Hardcoded callsigns create brittle dependencies. Callsigns should come from configuration.

**Where to look:** All inter-plugin communication code.

**Violation pattern:** Hardcoded callsign string literal found.

**Citation format:** `[PluginName.cpp:LINE] Hardcoded callsign — use configuration`

---

### rule_80

**Use ProxyType for COM Interface Parameters** | `warning` | Category: COM Safety

**What to check:** When a method returns or accepts a COM interface pointer as an out-parameter, Core::ProxyType<T> should be used to ensure reference-counted lifetime management.

**Where to look:** All COM interface method signatures and implementations.

**Violation pattern:** Bare COM interface pointer returned without ProxyType.

**Citation format:** `[PluginName.cpp:LINE] Bare COM pointer returned — use Core::ProxyType`

---

### rule_81

**Use Core::GetEnvironment / SetEnvironment** | `violation` | Category: Code Quality

**What to check:** The plugin must use Core::GetEnvironment() and Core::SetEnvironment() instead of POSIX getenv()/setenv(). The POSIX versions are not thread-safe; Thunder's Core wrappers are thread-safe and are now mandated by the framework.

**Where to look:** All environment variable access.

**Violation pattern:** getenv() or setenv() used instead of Core::GetEnvironment/SetEnvironment.

**Citation format:** `[PluginName.cpp:LINE] getenv/setenv — use Core::GetEnvironment/SetEnvironment`

---

### rule_82

**No sleep() in Plugin Code** | `warning` | Category: Concurrency

**What to check:** The plugin must not use sleep(), usleep(), std::this_thread::sleep_for(), or equivalent busy-wait delays. Use Core::WorkerPool timers, condition variables, or framework event notifications instead.

**Where to look:** All time-delay or polling patterns.

**Violation pattern:** sleep/usleep/sleep_for found in plugin code.

**Citation format:** `[PluginName.cpp:LINE] sleep() used — use WorkerPool timer or event`

---

### rule_83

**No Heavy Work in Initialize()** | `violation` | Category: Lifecycle Integrity

**What to check:** `Initialize()` and `Configure()` must not perform heavy blocking operations (synchronous network calls, `popen`, long filesystem scans, D-Bus/IPC calls). `Initialize()` runs on the Thunder main thread and blocks all other plugin activation. **Critical for OOP plugins:** a synchronous COMRPC call from `Initialize()` to the OOP implementation (e.g. `_impl->Configure(configLine)`) blocks the Thunder main thread for the ENTIRE duration of the OOP `Configure()` execution. If the OOP `Configure()` calls `platform_init()`, creates GLib/D-Bus proxies, reads device property files, or starts monitoring loops, ALL of that blocking time is paid on the Thunder main thread. For OOP plugins, read the OOP implementation's `Configure()` and `platform_init()` bodies and apply the same heavy-work check to them.

**Where to look:** `Initialize()` and `Configure()` bodies; for OOP plugins also read the OOP implementation's `Configure()` and any platform init function it calls.

**Violation pattern:** Blocking operation in `Initialize()`/`Configure()` that could take more than a few milliseconds — including indirectly via a synchronous COMRPC call to an OOP implementation.

**Citation format:** `[PluginName.cpp:LINE] Heavy blocking work in Initialize() — defer to WorkerPool` (for OOP: also cite the blocking operation inside the OOP implementation)

---

### rule_84

**No Override of JSONRPC Dispatch Methods** | `warning` | Category: JSON-RPC Compliance

**What to check:** The plugin must not override internal JSONRPC dispatch or callback methods (Dispatch(), Callback(), or internal handler hooks) from the JSONRPC base class. The correct approach is to register handlers via Register() in Initialize().

**Where to look:** Plugin class hierarchy and method overrides.

**Violation pattern:** Override of internal JSONRPC dispatch method found.

**Citation format:** `[PluginName.cpp:LINE] JSONRPC Dispatch override — use Register() pattern`

---

### rule_86

**No RPC Client Loopback to Thunder for Inter-Plugin Access** | `violation` | Category: Inter-Plugin Design

**What to check:** Plugin code (it runs inside Thunder or already holds the plugin's `IShell*`) must not open a client link back to its own Thunder instance to reach another plugin's interface — no `RPC::CommunicatorClient`, `JSONRPC::LinkType`, or `JSONRPC::SmartLinkType` pointed at Thunder's own COM-RPC or JSON-RPC endpoint. Such a call leaves the process through a socket and comes straight back in, is serialised for no reason, and takes a Thunder WorkerPool thread for every call — which slows startup, when the pool is already constrained, and can cause timeouts or deadlocks.

**Use instead:**
- Transient access: `service->QueryInterfaceByCallsign<T>(callsign)` → `nullptr` check → use → `Release()`. Thunder sets up the proxy automatically if the target plugin runs out-of-process. Reference: `ThunderNanoServices/Svalbard/CryptographyRPC.cpp`.
- Persistent dependency: `RPC::PluginSmartInterfaceType<T>` with `Open(service, callsign)` and `Interface()` per use. Reference: `ThunderNanoServices/examples/PluginSmartInterfaceType` (Castor → Pollux).
- Take the callsign from configuration (see rule_79).

**Not flagged:** standalone programs with their own `main()` (test clients, tools); links to a different server that is not Thunder (e.g. a compositor server); server-side `RPC::Communicator` listeners; `QueryInterfaceByCallsign` and `PluginSmartInterfaceType` themselves. If the code does not show whether the link's address resolves to Thunder, report the finding downgraded to `warning` rather than dropping it. A `SmartLinkType` loopback is reported under both rule_11 and rule_86.

**Where to look:** Every `CommunicatorClient`, `JSONRPC::LinkType`, and `JSONRPC::SmartLinkType` in the plugin, the address each one connects to, and what is acquired or called through it.

**Violation pattern:** Plugin opens an RPC client link back to its own Thunder instance to call another plugin.

```cpp
// WRONG: in-process plugin connects to Thunder's own socket to reach SystemMode
Core::ProxyType<RPC::CommunicatorClient> client =
    Core::ProxyType<RPC::CommunicatorClient>::Create(
        Core::NodeId(_T("/tmp/communicator")), Core::ProxyType<Core::IIPCServer>(engine));
client->Open(RPC::CommunicationTimeOut);
Exchange::ISystemMode* systemMode = client->Acquire<Exchange::ISystemMode>(3000, _T("SystemMode"), ~0);

// Correct (transient use): ask Thunder directly through the plugin's IShell*
Exchange::ISystemMode* systemMode = _service->QueryInterfaceByCallsign<Exchange::ISystemMode>(_systemModeCallsign);
if (systemMode != nullptr) {
    systemMode->ClientActivated(/* ... */);
    systemMode->Release();
}
```

**Citation format:** `[PluginName.cpp:LINE] RPC client link back to Thunder to reach <Callsign> — use QueryInterfaceByCallsign or PluginSmartInterfaceType`

---

### rule_87

**Use Subsystems Instead of a Provider Plugin for Availability** | `suggestion` | Category: Inter-Plugin Design

**What to check:** When a plugin only needs to know that a platform milestone is available — internet up, time synced, graphics or platform ready, Bluetooth up, device identifier or public IP known — it should use Thunder **subsystems** (`PluginHost::ISubSystem`), not a specific provider plugin's interface, callsign or events. Flag a plugin that reaches a provider (`QueryInterfaceByCallsign`, `PluginSmartInterfaceType`, a `JSONRPC::LinkType`, a `Register()`/`Subscribe()` on its events, or a check that the provider is `ACTIVATED`) and uses nothing from it except availability — e.g. `isConnectedToInternet` + `onInternetStatusChange` on `org.rdk.Network` (RDK MaintenanceManager `checkNetwork()`, TextToSpeech `NetworkStatusObserver`).

Why: the plugin is tied to one provider's callsign, interface and event names (the move from `org.rdk.Network` to `org.rdk.NetworkManager` breaks it); it needs retry loops or activation checks if it starts first; it must cope with the provider being deactivated; and each dependent plugin adds subscription traffic.

**Use instead:**
- Wait before activation: a precondition in `Metadata<>` (`{ subsystem::INTERNET }`) or in the config (`precondition = ["Internet"]`). Thunder holds the plugin in the Precondition state and activates it once the subsystem is active. References: ThunderNanoServices `BackOffice/BackOffice.cpp`, `Cobalt/Cobalt.cpp`, `DIALServer/DIALServer.cpp`, `TimeSync/TimeSync.conf.in`.
- Stop when it goes away: `subsystem::NOT_<X>` under Terminations (ThunderNanoServices `BluetoothAudio`).
- Check at runtime: `service->SubSystems()` → `IsActive(ISubSystem::INTERNET)` / `Get<ISubSystem::IInternet>()` (public IP) / `Get<ISubSystem::IIdentifier>()` → `Release()`.
- React to changes: `ISubSystem::INotification::Updated()`, only when really needed.

**Provider caveat:** on RDK, NetworkManager controls `INTERNET` and sets it once, when the internet first becomes fully connected; it never sets `NOT_INTERNET`, and nothing sets `NETWORK`. Recommend `INTERNET`, not `NETWORK`; if the plugin must also detect internet loss, the subsystem covers only the initial wait and the loss still needs the provider's event.

**Provider side:** a plugin that calls `ISubSystem::Set(X)` must list X under Controls in its own `Metadata<>` — also reported as a suggestion.

**Not flagged:** plugins that use the provider's real features (interface details, IP settings, primary interface, Wi-Fi control — e.g. XCast, AppGatewayCommon / FbSettings `NetworkDelegate`, Miracast); the provider plugin itself; standalone programs; plugins already using preconditions or `IsActive()`. Overlaps: a `LinkType` back to Thunder is also rule_86, a hardcoded callsign rule_79, a sleep-based wait rule_82.

```cpp
// WRONG: JSON-RPC link to the network plugin only to learn "is the internet up?"
auto link = make_shared<JSONRPC::LinkType<Core::JSON::IElement>>("org.rdk.Network.1", "", false, query);
link->Invoke<JsonObject, JsonObject>(5000, "isConnectedToInternet", params, result);
link->Subscribe<JsonObject>(3000, "onInternetStatusChange", &Plugin::OnInternet, this);

// Correct (wait before activation): Metadata<> precondition — no code needed
static Metadata<Plugin> metadata(1, 0, 0,
    { subsystem::INTERNET },   // Preconditions
    {},                        // Terminations
    {});                       // Controls

// Correct (check at runtime):
PluginHost::ISubSystem* subSystems = _service->SubSystems();
if (subSystems != nullptr) {
    bool online = subSystems->IsActive(PluginHost::ISubSystem::INTERNET);
    subSystems->Release();
}
```

**Citation format:** `[PluginName.cpp:LINE] Provider plugin used only for availability — use the <X> subsystem (precondition / IsActive)`

---

### rule_88

**No Acquired-but-Unused COM Interfaces** | `warning` | Category: COM Safety

**What to check:** Every COM interface the plugin acquires and keeps must actually be used. Flag:
- **Acquired but never used:** obtained with `QueryInterface<T>()`, `QueryInterfaceByCallsign<T>()`, `service->Root<T>()` or `Acquire<T>()`, stored, and then never used — no call, no `Register()`, never passed on or returned — before its `Release()` (usually in `Deinitialize()`).
- **Query for an interface the target cannot provide:** `QueryInterface<T>()` on an object whose class is in the reviewed code (e.g. the `Root<>()` implementation) when its interface map has no entry for T. It always returns nullptr, so the member and its `Release()` are dead code — and out-of-process it is a wasted COM-RPC round trip.

Why: it is either dead code (with misleading comments and logs) or a hidden keep-alive — an extra reference that holds an object alive as a workaround for it being "unexpectedly destroyed", which hides a real AddRef/Release imbalance elsewhere.

**Fix:** remove the acquisition, the member and its `Release()`. If it was a keep-alive, find and fix the reference-count imbalance (an extra `Release()` or a missing `AddRef()` — see rule_09 / rule_10). Out-of-process crashes are already handled through `RPC::IRemoteConnection::INotification::Deactivated()`.

**Not flagged:** interfaces that are used (calls, `Register()`/`Unregister()`, passed on, aggregated, returned); a deliberate lifetime holder with a comment explaining what it keeps alive and why; `PluginSmartInterfaceType` members; the plugin's own `IShell*`; `QueryInterface<T>()` on objects whose source is not in the reviewed code, unless the result is still never used. A missing `Release()` belongs to rule_09 / rule_10, not here.

```cpp
// WRONG: RDK networkmanager plugin/NetworkManager.cpp
// Initialize():
_networkManagerImpl = _networkManager->QueryInterface<PluginHost::IPlugin>();  // implementation has no IPlugin → nullptr
// Deinitialize():
if (_networkManagerImpl) { _networkManagerImpl->Release(); _networkManagerImpl = nullptr; }
// ... and _networkManagerImpl is used nowhere else
// NetworkManagerImplementation.h:  BEGIN_INTERFACE_MAP(...) INTERFACE_ENTRY(Exchange::INetworkManager) END_INTERFACE_MAP

// Correct: remove the member, the QueryInterface and the Release().
// If the implementation was being destroyed too early, fix the AddRef/Release imbalance that causes it.
```

**Citation format:** `[PluginName.cpp:LINE] COM interface acquired and released but never used — remove it (or fix the refcount imbalance it hides)`

---

### rule_89

**Mutex Unlocked Only by the Locking Thread** | `violation` | Category: Concurrency

**What to check:** Every mutex — `std::mutex`, `std::recursive_mutex`, `std::timed_mutex`, `std::shared_mutex`, `pthread_mutex_t`, `Core::CriticalSection`, and wrappers such as `std::unique_lock` — must be unlocked by the same thread that locked it. Flag:
- an unlock placed in code that can run on another thread: a lambda or completion handler handed to another component, a timer, a WorkerPool job, a notification handler, a detached thread, or a `unique_lock` moved to another thread;
- a lock kept after the locking function returns, for someone else to release later;
- an unlock that runs on the locking thread only under the current parameters (e.g. timeout 0), while the same handler is written or documented to also run on a timer or another client's thread — correctness by luck.

Also call out comments such as *"CriticalSection does not allow unlock from a different thread, so use std::mutex"*: both forbid it. A non-owner unlocking a `std::mutex` is undefined behaviour; `Core::CriticalSection` (a recursive pthread mutex) tracks its owner and refuses. Switching to `std::mutex` only silences the error. ThreadSanitizer reports it as *"unlock of an unlocked mutex (or by a wrong thread)"*.

**Use instead:**
- An ownerless primitive when "take here, release there" is really needed: `Core::BinairySemaphore` (Thunder `core/Sync.h`; `Core::BinarySemaphore` in newer Thunder, the old name kept as an alias) — reference: ThunderNanoServices `Snapshot/Snapshot.cpp` (`semLock.Lock(0)` in `FileBodyExtended::Instance()`, `_semLock.Unlock()` in `~FileBodyExtended()`); or `std::binary_semaphore` (C++20).
- A "change in progress" flag guarded by a mutex that each thread locks and unlocks itself, plus a condition variable or `Core::Event`.
- Restructuring so the work finishes before the locking function returns, with scoped locking (`std::lock_guard`, `Core::SafeSyncType`).
- A class member rather than a function-local `static` mutex.

**Not flagged:** scoped locking on one thread; semaphores, events and condition variables (designed to be signalled from another thread); a lock taken and released inside the same callback. Overlaps: a lock held during framework callbacks is rule_48, an over-long lock scope rule_60.

```cpp
// WRONG: RDK PowerManager SetPowerState() — std::mutex released by the completion handler
// "Thunder CriticalSection lock does not allow unlock operation from a thread different than locking thread,
//  so for now use `std::mutex`"   ← incorrect: std::mutex does not allow it either
static std::mutex selfLock {};
selfLock.lock();                                         // caller thread
_modeChangeController->Schedule(timeOut * 1000, [=](bool) {
    ...
    if (isSync) { selfLock.unlock(); }                   // caller, ACK TIMER, or last-acking client thread
});

// Correct: an ownerless semaphore may be released from any thread
Core::BinairySemaphore _stateChangeLock { false };       // member, starts unlocked
_stateChangeLock.Lock();
_modeChangeController->Schedule(timeOut * 1000, [=](bool) {
    ...
    if (isSync) { _stateChangeLock.Unlock(); }           // legal on any thread
});
```

**Citation format:** `[PluginName.cpp:LINE] Mutex locked at LINE is unlocked on another thread — use Core::BinairySemaphore or restructure`

---

### rule_90

**Single Root() Per Plugin With Complete OOP Handling** | `warning` | Category: Inter-Plugin Design

**What to check:** A plugin that creates its implementation with `service->Root<T>()` claims it can run in-process or out-of-process just by changing the config's `root` section. `Root()` creates the object in Thunder's process when there is no `root` section or `mode` is `Off` (connection id 0), and starts a **separate host process per call** when `mode` is `Local`, `Container` or `Distributed` (Thunder `Source/common/Shell.cpp`). The code must be correct for both modes — so this rule is evaluated **even when the plugin is in-process today**. Flag:
- more than one `Root<>()` call that can run in the same activation;
- several `Root<>()` calls writing into the same connection-id variable (the later one overwrites the id: the first process is never terminated and its crash is not recognised);
- `Root<>()` used without real remote-connection handling — a `Deactivated(RPC::IRemoteConnection*)` method that is never called because the class does not implement `RPC::IRemoteConnection::INotification` or never `service->Register()`s it;
- a `Deinitialize()` that terminates only one of several connections.

Typical RDK cases: `entservices-appgateway` AppGateway (`Root<IAppGatewayResolver>` and `Root<IAppGatewayResponder>` sharing `mConnectionId`, `Deactivated()` never registered, `root` section only for L2 tests); `entservices-deviceinfo` DeviceInfo (three `Root<>()` calls sharing `_connectionId`).

**Use instead:**
- **One** `Root<>()` for **one** implementation that implements all needed interfaces, then `QueryInterface<>()` for the rest. Reference: ThunderNanoServices `Cobalt/Cobalt.cpp` (`Root<Exchange::IBrowser>`, then `QueryInterface<PluginHost::IStateControl>()` and `QueryInterface<Exchange::IApplication>()`).
- Implement `RPC::IRemoteConnection::INotification`, `Register()` it in `Initialize()` and `Unregister()` it in `Deinitialize()`, check `connection->Id()` against the one stored id (rule_33), and deactivate the plugin on a match.
- In `Deinitialize()`: release the implementation, then `RemoteConnection(id)->Terminate()` and `Release()` (rule_32).
- If parts really must run in separate processes, make them separate plugins.

**Not flagged:** a single `Root<>()` with complete handling; plugins without `Root<>()`; `Root<>()` calls on mutually exclusive code paths (verify from the control flow). Overlaps: rule_20 (nullptr check), rule_21 (Release), rule_32 (Terminate) and rule_33 (connection id check) — those skip in-process plugins, this rule does not.

```cpp
// WRONG: RDK AppGateway Initialize() — two Root() calls into one connection id
mAppGateway = service->Root<Exchange::IAppGatewayResolver>(mConnectionId, 2000, _T("AppGatewayImplementation"));
mResponder  = service->Root<Exchange::IAppGatewayResponder>(mConnectionId, 2000, _T("AppGatewayResponderImplementation"));
// out-of-process: two host processes, mConnectionId now only knows the second one;
// Deactivated() is declared but the plugin never registers an IRemoteConnection::INotification

// Correct: one Root(), the other interface from the same object, real connection handling
mAppGateway = service->Root<Exchange::IAppGatewayResolver>(mConnectionId, 2000, _T("AppGatewayImplementation"));
if (mAppGateway != nullptr) {
    mResponder = mAppGateway->QueryInterface<Exchange::IAppGatewayResponder>();  // implementation lists both interfaces
}
service->Register(&_connectionNotification);   // class implements RPC::IRemoteConnection::INotification
```

**Citation format:** `[PluginName.cpp:LINE] Multiple Root() calls / incomplete OOP handling — use one Root() + QueryInterface and register IRemoteConnection::INotification`

---

### rule_91

**No Activating Other Plugins From Plugin Code** | `violation` | Category: Inter-Plugin Design

**What to check:** A plugin must not start (activate) other plugins itself. Flag every path that does, in any form:
- COM-RPC: `service->QueryInterfaceByCallsign<PluginHost::IShell>(callsign)` then `->Activate(...)`, or `Activate()` on any other plugin's `IShell*`;
- COM-RPC through the Controller: `Exchange::IController::ILifeTime` `Activate(callsign)`;
- JSON-RPC: the Controller's `activate` method (a `JSONRPC::LinkType` on `Controller.1` with `Invoke(..., "activate", ...)`, a `"Controller.1.activate"` string, an HTTP/WebSocket call to the Controller);
- helpers that wrap these, followed into their definition — e.g. RDK `Utils::activatePlugin(shell, callsign)` (`helpers/UtilsController.h`), a plugin-local `activate()`, retry loops.

Typical RDK cases: rdkservices DisplaySettings `onTimer()` → `activate(m_service, HDMICECSINK_CALLSIGN)`; XCast, Telemetry, DeviceIdentification, FirmwareUpdate and Packager → `Utils::activatePlugin()` (which waits on a `Core::Event` with no timeout); RDKShell `restoreWrapper()` → Controller JSON-RPC `activate`.

Why: which plugins run, and in what order, belongs to Thunder and the platform configuration (autostart, startuporder, preconditions, the app/resident manager). Starting plugins from code hides dependencies, bypasses that configuration (it can start a plugin the platform left off on purpose), races with Thunder's own activation, can create activation chains or cycles, and — since `Activate()` is synchronous — can block the caller or the whole startup, especially from `Initialize()`. Also mention when it applies: activation from `Initialize()`, waiting without a timeout, a JSON-RPC loopback (rule_86), a hardcoded callsign (rule_79), a `sleep()` wait (rule_82).

**Use instead:**
- Declare the dependency in configuration (autostart / startuporder of the dependency) and make the dependent plugin wait for it.
- Wait, don't start: a subsystem precondition (rule_87); `PluginHost::IPlugin::INotification` registered with `service->Register()` and handled in `Activated()` / `Deactivated()`; or `RPC::PluginSmartInterfaceType<T>`, which tracks the target becoming available without activating it (rule_73).
- If the dependency must run only on demand, let the lifecycle owner (app/resident manager or a lifecycle-manager plugin) start it.

**Lifecycle-manager plugins:** a plugin whose primary purpose is starting/stopping other plugins on an explicit request — ThunderNanoServices SwitchBoard, Commander, DIALServer (app start on a DIAL request), an RDK app launcher — is still reported, downgraded to `warning`; it stays a `violation` if it activates from `Initialize()` or waits without a timeout.

**Not flagged:** reading another plugin's state or properties (e.g. Svalbard reading VaultProvisioning's `PersistentPath()`); the plugin (de)activating itself; the Controller itself; standalone programs; a JSON-RPC method the plugin registers under the name `activate` (e.g. DHCPServer).

```cpp
// WRONG: feature plugin starts its dependency itself (rdkservices DisplaySettings / Utils::activatePlugin style)
PluginHost::IShell* other = _service->QueryInterfaceByCallsign<PluginHost::IShell>(_T("org.rdk.HdmiCecSink"));
if (other != nullptr) {
    other->Activate(PluginHost::IShell::reason::REQUESTED);   // synchronous; bypasses autostart/startuporder
    other->Release();
}
// WRONG (JSON-RPC form): controller->Invoke<JsonObject, JsonObject>(timeout, "activate", {"callsign": ...}, result);

// Correct: the dependency is started by configuration (autostart / startuporder);
// this plugin only waits for it — e.g. IPlugin::INotification:
void Activated(const string& callsign, PluginHost::IShell* plugin) override {
    if (callsign == _cecSinkCallsign) { /* dependency is up: connect to it now */ }
}
// Initialize(): _service->Register(&_pluginNotification);   Deinitialize(): _service->Unregister(&_pluginNotification);
```

**Citation format:** `[PluginName.cpp:LINE] Plugin activates <Callsign> via <IShell::Activate | Controller activate> — use configuration + wait for activation`

---
