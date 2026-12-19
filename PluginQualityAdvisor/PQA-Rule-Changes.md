# 📋 PQA Rule Changes

> **What changed in the PQA rules on branch `development/pqa-rules-addition`**, compared with ThunderTools `master` @ `05a5699`. Every rule below is copied as-is from the two versions of the rules files.

| | Before (`05a5699`) | After (this branch) |
|---|:-:|:-:|
| **Plugin rules** (`thunder-plugin-rules.yaml`) | 85 | **92** (version 3.11.0) |
| Phase checkpoints | 39 | **40** |
| Holistic rules | 46 | **52** |
| **Interface rules** (`thunder-interface-rules.yaml`) | 19 | 19 |

The plugin rules' `metadata` block was also updated to match (version `3.11.0`, rule totals, description, organization and validation approach). No rule was removed, and no rule moved to a different section.

## 📑 Contents

1. [New plugin rules (7)](#-1-new-plugin-rules)
2. [Changed plugin rules (5)](#-2-changed-plugin-rules)
3. [Changed interface rules (5)](#-3-changed-interface-rules)

---

## 🆕 1. New plugin rules

| Rule | Name | Severity | Type |
|---|---|---|---|
| [rule_86](#rule86) | No RPC Client Loopback to Thunder for Inter-Plugin Access | `violation` | Holistic · inter_plugin_design |
| [rule_87](#rule87) | Use Subsystems Instead of a Provider Plugin for Availability | `suggestion` | Holistic · inter_plugin_design |
| [rule_88](#rule88) | No Acquired-but-Unused COM Interfaces | `warning` | Holistic · com_safety |
| [rule_89](#rule89) | Mutex Unlocked Only by the Locking Thread | `violation` | Holistic · concurrency |
| [rule_90](#rule90) | Single Root() Per Plugin With Complete OOP Handling | `warning` | Holistic · inter_plugin_design |
| [rule_91](#rule91) | No Activating Other Plugins From Plugin Code | `violation` | Holistic · inter_plugin_design |
| [rule_92](#rule92) | Thunder Libraries Linked for Included Headers | `violation` | Phase 7 checkpoint · cmake |

rule_86 – rule_91 are added at the end of `general_rules`; rule_92 is added to `phase_7_checkpoints`, after rule_85.

<a id="rule86"></a>
<details>
<summary><b>rule_86 · No RPC Client Loopback to Thunder for Inter-Plugin Access</b> · <code>violation</code> · Holistic · inter_plugin_design</summary>

```yaml
  - rule_id: "rule_86"
    name: "No RPC Client Loopback to Thunder for Inter-Plugin Access"
    severity: "violation"
    category: "inter_plugin_design"
    review_question: |
      Using semantic reasoning over all plugin code that runs inside Thunder or already holds the plugin's PluginHost::IShell* (the main plugin class, its helpers, and any implementation that received the IShell* via Initialize()/Configure()), does the plugin avoid opening a client connection back to its OWN Thunder instance in order to reach another plugin's interface?

      A VIOLATION requires ALL of the following:
        - The code is plugin code loaded by Thunder (it has no main() of its own)
        - It creates an RPC client link: an RPC::CommunicatorClient (e.g. Core::ProxyType<RPC::CommunicatorClient>::Create(...), a CommunicatorClient member, or Acquire<T>() over such a client), or a JSON-RPC client link (JSONRPC::LinkType / JSONRPC::SmartLinkType)
        - The link targets Thunder's own COM-RPC or JSON-RPC endpoint (e.g. the Thunder communicator socket such as /tmp/communicator, the THUNDER_ACCESS environment value, 127.0.0.1:<Thunder port>, or a configured address that resolves to Thunder)
        - The purpose is to call another plugin's interface or methods (e.g. Acquire<ISomething>(..., _T("Callsign"), ...) or invoking "Callsign.1.method")

      WHY IT IS WRONG: the call leaves the process through a socket and comes straight back into the same Thunder process. It is serialised and deserialised for no reason, and every call takes a thread from Thunder's WorkerPool (ThreadPool). During startup, when many plugins activate at once and the pool is already constrained, this slows activation and can cause timeouts or deadlocks.

      CORRECT ALTERNATIVES (put these in the fix):
        - Transient access (call a method, then let go): service->QueryInterfaceByCallsign<T>(callsign) → nullptr check → use → Release(). Thunder sets up the COM-RPC proxy automatically if the target plugin runs out-of-process. Reference: ThunderNanoServices Svalbard/CryptographyRPC.cpp (VaultProvisioning lookup).
        - Persistent dependency: inherit RPC::PluginSmartInterfaceType<T>, call Open(service, callsign) once, and fetch the interface with Interface() for each use (nullptr check, use, Release()). It handles the target plugin being deactivated and reactivated. Reference: ThunderNanoServices examples/PluginSmartInterfaceType (Castor → Pollux).
        - Take the target callsign from configuration, not a hardcoded string (see rule_79).

      DO NOT FLAG:
        - Standalone programs with their own main() (test clients, tools), e.g. ThunderNanoServices examples/COMRPCClient, examples/IOConnectorTest, examples/JSONRPC/Client, examples/SimpleCOMRPC/Client
        - Client links to a different server that is not Thunder (a compositor server, a vendor daemon, a remote host), e.g. examples/OutOfProcessPlugin connecting to the Compositor server
        - Server-side RPC::Communicator objects that listen for external clients (e.g. Svalbard's ExternalAccess) — these are not client links
        - QueryInterfaceByCallsign() and PluginSmartInterfaceType themselves

      UNCERTAIN TARGET: if the connection address comes from configuration or the environment and the code does not show whether it resolves to Thunder or to another server, report the finding downgraded to WARNING, citing the line that creates the link and stating that the target could not be confirmed. Never drop it silently.

      OVERLAP: a JSONRPC::SmartLinkType is also flagged by rule_11 (deprecated mechanism). When a SmartLinkType link loops back to Thunder to reach another plugin, report it under both rules.
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure: cite the line that creates the client link and the line that acquires or calls the other plugin's interface through it, name the target callsign, and state which alternative applies (QueryInterfaceByCallsign for transient use, PluginSmartInterfaceType for a persistent dependency)."
```
</details>

<a id="rule87"></a>
<details>
<summary><b>rule_87 · Use Subsystems Instead of a Provider Plugin for Availability</b> · <code>suggestion</code> · Holistic · inter_plugin_design</summary>

```yaml
  - rule_id: "rule_87"
    name: "Use Subsystems Instead of a Provider Plugin for Availability"
    severity: "suggestion"
    category: "inter_plugin_design"
    review_question: |
      Using semantic reasoning over every place the plugin talks to another plugin, does the plugin rely on Thunder SUBSYSTEMS (PluginHost::ISubSystem) — not on a specific provider plugin's interface, callsign, or events — when all it needs is to know that a platform milestone is available (internet up, time synced, graphics ready, platform ready, Bluetooth up, device identifier known, public IP known)?

      FLAG (as SUGGESTION) when ALL of the following hold:
        - The plugin reaches a specific provider plugin: QueryInterfaceByCallsign / PluginSmartInterfaceType on its interface, a JSONRPC::LinkType / SmartLinkType or CommunicatorClient to its callsign, a Register()/Subscribe() on its notifications, or a check of whether that provider plugin is ACTIVATED (e.g. getServiceState("org.rdk.Network")).
        - Everything the plugin uses from that provider is availability of a milestone that Thunder already models as a subsystem, for example: isConnectedToInternet / IsConnectedToInternet / getInternetConnectionState, onInternetStatusChange or onConnectionStatusChanged used only as up/down, "is the network plugin activated", a retry/sleep loop waiting for connectivity, the public IP address (ISubSystem::IInternet::PublicIPAddress()), or the device identifier (ISubSystem::IIdentifier).
        - Typical RDK cases: MaintenanceManager (checkNetwork(): "org.rdk.Network" activation check + LinkType isConnectedToInternet + onInternetStatusChange) and TextToSpeech (NetworkStatusObserver: LinkType to "org.rdk.Network", isConnectedToInternet + onInternetStatusChange).

      WHY: the plugin is tied to one provider's callsign, interface and event names (e.g. the move from org.rdk.Network to org.rdk.NetworkManager breaks every such plugin); it needs retry loops or activation checks when it starts before the provider; it must handle the provider being deactivated; and every dependent plugin adds its own subscription traffic. Subsystems are provider-neutral: one provider sets the flag, every consumer only reads it.

      CORRECT ALTERNATIVES (name the one that fits in the finding):
        - Wait before activation: list the subsystem as a precondition — in the plugin's Metadata<> (Preconditions: { subsystem::INTERNET }) or in its config (precondition = ["Internet"]). Thunder keeps the plugin in the Precondition state and activates it automatically once the subsystem is active. References: ThunderNanoServices BackOffice/BackOffice.cpp (PLATFORM, INTERNET), Cobalt/Cobalt.cpp, DIALServer/DIALServer.cpp, TimeSync/TimeSync.conf.in.
        - Stop when it goes away: list subsystem::NOT_<X> under Terminations (e.g. ThunderNanoServices BluetoothAudio: precondition BLUETOOTH, termination NOT_BLUETOOTH).
        - Check at runtime: PluginHost::ISubSystem* subSystems = service->SubSystems(); subSystems->IsActive(PluginHost::ISubSystem::INTERNET); read metadata with subSystems->Get<PluginHost::ISubSystem::IInternet>() (PublicIPAddress()) or Get<PluginHost::ISubSystem::IIdentifier>(); then subSystems->Release() (references: ThunderNanoServices BackOffice/BackOffice.cpp, DIALServer/DIALServer.h DeviceId()).
        - React to changes: implement PluginHost::ISubSystem::INotification::Updated() and Register()/Unregister() it on the ISubSystem — only when the plugin really must react while running.

      PROVIDER CAVEAT (state it in the finding when relevant): a subsystem is only meaningful if a provider plugin controls it. On RDK, NetworkManager lists INTERNET under Controls and sets it once, when the internet first becomes FULLY_CONNECTED (or a public IP is obtained); it never sets NOT_INTERNET, and no RDK plugin sets NETWORK. Therefore recommend INTERNET, not NETWORK, for RDK connectivity; and if the plugin must also react to the internet being LOST (e.g. TextToSpeech toggling m_isConnected), say that the subsystem covers only the initial wait (precondition / IsActive) and that loss detection still needs the provider's event until the provider also sets NOT_INTERNET.

      PROVIDER SIDE: a plugin that calls ISubSystem::Set(X) or Set(NOT_X) must list X under Controls in its own Metadata<> (as ThunderNanoServices NetworkControl, TimeSync, BluetoothControl, Compositor, Svalbard, VaultProvisioning, WebServer and RDK NetworkManager do). Report a missing Controls entry as a SUGGESTION too, citing the Set() line and the Metadata<> block.

      DO NOT FLAG:
        - Plugins that use the provider's real functionality, not just availability: interface details or type (ethernet/wifi), IP settings of a specific interface, primary interface, Wi-Fi connect/scan, routes, etc. (e.g. XCast GetPrimaryInterface()/GetIPSettings(), AppGatewayCommon and FbSettings NetworkDelegate interface details, Miracast use of org.rdk.Wifi).
        - The provider plugin itself (e.g. NetworkManager, NetworkControl, TimeSync), and standalone programs with their own main().
        - Plugins that already use preconditions, IsActive() or Get<I...>() for the milestone.

      OVERLAP: a JSONRPC::LinkType / SmartLinkType / CommunicatorClient back to Thunder used for this is also reported by rule_86, a hardcoded provider callsign by rule_79, and a sleep-based wait by rule_82 — report each under its own rule.
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks. For each provider plugin the code reaches, list every method, property and event it actually uses, and decide whether all of them only answer an availability question that a subsystem answers."
    evidence_requirement: "Provide exact [File:line] citation for any failure: the line that reaches the provider plugin (interface, link, subscription or activation check), the lines that use it, the milestone involved, and the replacement (precondition in Metadata<> or config, Termination, IsActive()/Get<I...>(), or ISubSystem::INotification), including the provider caveat when the plugin also needs to detect loss. For the provider side, cite the Set() line and the Metadata<> Controls block."
```
</details>

<a id="rule88"></a>
<details>
<summary><b>rule_88 · No Acquired-but-Unused COM Interfaces</b> · <code>warning</code> · Holistic · com_safety</summary>

```yaml
  - rule_id: "rule_88"
    name: "No Acquired-but-Unused COM Interfaces"
    severity: "warning"
    category: "com_safety"
    review_question: |
      Using semantic reasoning over every COM interface the plugin acquires and keeps, is each one actually USED for something — not merely acquired, stored, and later released?

      FLAG (as WARNING) each of the following:
        - ACQUIRED BUT NEVER USED: an interface pointer obtained with QueryInterface<T>(), QueryInterfaceByCallsign<T>(), service->Root<T>(), Acquire<T>(), or similar, stored in a member (or kept in a local for the whole function), and then never used — no method called on it, never Register()ed with, never passed to another function or object, never returned — before its only other appearance, the Release() (typically in Deinitialize()).
        - QUERY FOR AN INTERFACE THE TARGET CANNOT PROVIDE: QueryInterface<T>() on an object whose source is part of the reviewed code (e.g. the implementation started with service->Root<>()) when that object's BEGIN_INTERFACE_MAP has no INTERFACE_ENTRY(T) / INTERFACE_AGGREGATE for T. The call always returns nullptr, so the stored member and its Release() are dead code; out-of-process it is also a wasted COM-RPC round trip. Classic case: QueryInterface<PluginHost::IPlugin>() on an implementation object that is not a plugin.
        - Typical RDK case: networkmanager plugin/NetworkManager.cpp — `_networkManagerImpl = _networkManager->QueryInterface<PluginHost::IPlugin>();` in Initialize(), only released in Deinitialize(); NetworkManagerImplementation's interface map has only INTERFACE_ENTRY(Exchange::INetworkManager).

      WHY: an unused interface is either dead code (wasted call, misleading comments and logs that make the next reader afraid to remove it) or a hidden keep-alive: an extra reference that holds the target object alive. A keep-alive used as a workaround for an object being "unexpectedly destroyed" hides a real AddRef/Release imbalance elsewhere instead of fixing it, and the bug resurfaces in another form.

      CORRECT ALTERNATIVES (put in the fix):
        - Remove the acquisition, the member, and its Release().
        - If it was added because the object was destroyed too early: find and fix the reference-count imbalance (an extra Release(), a missing AddRef() on a stored pointer — see rule_09 / rule_10) instead of holding a spare reference.
        - Out-of-process implementation crashes are already handled through RPC::IRemoteConnection::INotification::Deactivated() → deactivate the plugin; no held interface is needed for that.

      DO NOT FLAG:
        - Interfaces that are used: methods called, Register()/Unregister() with a notification, passed to another object or function, aggregated (INTERFACE_AGGREGATE), or returned.
        - A deliberate lifetime holder whose purpose is stated in a nearby comment that explains WHAT it keeps alive and WHY (e.g. keeping a remote connection or shared object alive for the plugin's lifetime). Mention it only if the stated reason is clearly a workaround for an unexplained destruction.
        - RPC::PluginSmartInterfaceType / SmartInterfaceType members (they manage lifetime themselves) and the plugin's own _service (IShell*), which is used by definition.
        - QueryInterface<T>() on an object whose source is NOT part of the reviewed code (cannot be verified) — unless the result is still never used, which is flagged as "acquired but never used".

      OVERLAP: a missing Release() of an acquired interface is rule_09/rule_10 territory, not this rule; this rule is about interfaces that ARE released but never used.
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks. For every stored COM interface member, list every place it is read; if the only reads are the nullptr check and Release(), it is unused. For QueryInterface<T>() on an object defined in the reviewed code, read that class's interface map."
    evidence_requirement: "Provide exact [File:line] citation for any failure: the acquisition line, the Release() line, and a statement that no other use exists; for an impossible QueryInterface, also cite the target class's BEGIN_INTERFACE_MAP showing T is absent. State the fix (remove it, or root-cause the reference-count imbalance if it is a keep-alive)."
```
</details>

<a id="rule89"></a>
<details>
<summary><b>rule_89 · Mutex Unlocked Only by the Locking Thread</b> · <code>violation</code> · Holistic · concurrency</summary>

```yaml
  - rule_id: "rule_89"
    name: "Mutex Unlocked Only by the Locking Thread"
    severity: "violation"
    category: "concurrency"
    review_question: |
      Using semantic reasoning over every lock the plugin takes, and over the thread on which each matching unlock can run, is every mutex released by the SAME thread that acquired it?

      Mutex types covered (they all have an owning thread): std::mutex, std::recursive_mutex, std::timed_mutex, std::shared_mutex, pthread_mutex_t, Core::CriticalSection (Thunder; a recursive pthread mutex), and wrappers around them (std::unique_lock, Core::SafeSyncType, ...).

      FLAG (as VIOLATION) when:
        - A mutex is locked in one function or thread and its unlock() / Unlock() is placed in code that can run on a DIFFERENT thread: a lambda or callback passed to another component (completion handler, timer, AckController/Schedule-style API), a WorkerPool job / IDispatch::Dispatch(), a notification or event handler, a detached thread, or a std::unique_lock moved to another thread.
        - A lock is deliberately kept after the locking function returns, so that someone else releases it later (e.g. "selfLock is held until the state change is complete" and released in a completion handler).
        - The unlock site runs on the locking thread only under the CURRENT parameters (e.g. a timeout of 0 makes the handler run synchronously), while the same handler is documented or written to also run on a timer or another client's thread. Report it as a VIOLATION: correctness depends on luck, and one parameter change makes it undefined behaviour.

      Typical RDK case: entservices-deviceanddisplay PowerManager/PowerManagerImplementation.cpp SetPowerState() — `static std::mutex selfLock` locked in SetPowerState(), and for sync state changes unlocked inside the completion handler passed to _modeChangeController->Schedule(), which can run on the caller thread, the ACK TIMER thread, or the last acknowledging client's thread.

      ALSO FLAG (as part of the finding) comments or reasoning that justify the pattern incorrectly, e.g. "CriticalSection does not allow unlock from a different thread, so use std::mutex": both forbid it. std::mutex unlocked by a non-owner is undefined behaviour (C++ standard: the calling thread must own the mutex); Core::CriticalSection is a recursive pthread mutex that tracks its owner and refuses. Switching to std::mutex only silences the error. ThreadSanitizer reports it as "unlock of an unlocked mutex (or by a wrong thread)".

      WHY: undefined behaviour — it may seem to work, silently corrupt the lock state, deadlock later, or crash on another platform, libc, or compiler; nothing warns when a future change triggers it.

      CORRECT ALTERNATIVES (name the one that fits in the finding):
        - An ownerless primitive when "acquire here, release over there" is really needed: Core::BinairySemaphore (Thunder core/Sync.h; named Core::BinarySemaphore in newer Thunder, with BinairySemaphore kept as an alias) — Lock()/Lock(0) to take, Unlock() from any thread. Reference: ThunderNanoServices Snapshot/Snapshot.cpp — semLock.Lock(0) in FileBodyExtended::Instance(), _semLock.Unlock() in ~FileBodyExtended(), which can run on another thread. Or std::binary_semaphore / std::counting_semaphore (C++20).
        - A state flag ("change in progress") guarded by a mutex that each thread locks and unlocks itself, plus a std::condition_variable or Core::Event to wait for and signal completion.
        - Restructure so that the work completes before the function that took the lock returns, and use scoped locking (std::lock_guard, Core::SafeSyncType).
        - Prefer a class member over a function-local `static` mutex (a static is shared by every instance of the class).

      DO NOT FLAG:
        - Normal scoped locking: lock and unlock in the same function on the same thread, std::lock_guard / std::scoped_lock / Core::SafeSyncType, or a unique_lock that never leaves its thread.
        - Semaphores and events (Core::BinairySemaphore, Core::CountingSemaphore, Core::Event, std::*_semaphore, condition variables), which are designed to be signalled from another thread.
        - A lock taken and released inside the same callback, job, or handler.

      OVERLAP: holding a lock while invoking framework callbacks is rule_48, and an over-long lock scope is rule_60; report each under its own rule.
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks. For every lock()/Lock() call, find every matching unlock()/Unlock() and decide on which thread(s) each unlock can run; follow lambdas and callbacks into the component that invokes them and read its documentation and code for the thread it uses."
    evidence_requirement: "Provide exact [File:line] citation for any failure: the mutex declaration, the lock line, the unlock line, and the code or documentation showing which other thread can run the unlock (e.g. the Schedule()/timer/job that invokes the handler). Name the replacement (Core::BinairySemaphore or std::binary_semaphore, flag + condition variable, or restructuring to scoped locking) and quote any incorrect justifying comment."
```
</details>

<a id="rule90"></a>
<details>
<summary><b>rule_90 · Single Root() Per Plugin With Complete OOP Handling</b> · <code>warning</code> · Holistic · inter_plugin_design</summary>

```yaml
  - rule_id: "rule_90"
    name: "Single Root() Per Plugin With Complete OOP Handling"
    severity: "warning"
    category: "inter_plugin_design"
    review_question: |
      Using semantic reasoning over Initialize(), Deinitialize(), the plugin's remote-connection handling, and its config, if the plugin creates its implementation with service->Root<T>() — and so claims it can run in-process OR out-of-process just by changing the config's "root" section — is the code actually correct for BOTH modes?

      Background: IShell::Root() reads the plugin's root config (Thunder Source/common/Shell.cpp). With no root section, or mode "Off", it creates the object inside Thunder's process and sets the connection id to 0. With mode "Local", "Container" or "Distributed", EACH Root() call starts a separate host process (or container) and returns that connection's id. Code that is only ever run in-process hides out-of-process bugs.

      Evaluate this rule EVEN IF the plugin is configured in-process today (no root section / mode Off) — do NOT skip it for that reason; that is exactly the case where the problems stay hidden.

      FLAG (as WARNING) each of the following:
        - MORE THAN ONE Root<>() call in the plugin that can run in the same activation (e.g. Root<IA>(..., "AImplementation") and Root<IB>(..., "BImplementation") in Initialize()). Out-of-process this starts several host processes, all governed by the single root config section.
        - Several Root<>() calls writing into the SAME connection-id variable: the later call overwrites the id, so the earlier process is forgotten — Deinitialize() terminates only the last connection, and Deactivated() compares against the wrong id.
        - Root<>() used, but remote-connection loss is not really handled: the plugin declares a Deactivated(RPC::IRemoteConnection*) method yet does not implement RPC::IRemoteConnection::INotification and/or never calls service->Register() with it (so Thunder never calls it), or does not deactivate itself when the connection is lost.
        - Deinitialize() that fetches and terminates only one RemoteConnection although several Root<>() connections were made.

      Typical RDK cases: entservices-appgateway AppGateway/AppGateway.cpp — Root<IAppGatewayResolver>("AppGatewayImplementation") and Root<IAppGatewayResponder>("AppGatewayResponderImplementation") sharing mConnectionId, Deactivated() declared but never registered, root section only present for L2 tests; entservices-deviceinfo plugin/DeviceInfo.cpp — three Root<>() calls sharing _connectionId.

      WHY: the plugin works in-process by accident. Switched to out-of-process by config alone, it gets extra processes that share no state, a lost connection id, a process that is never terminated, crashes that go unnoticed, and one root config that cannot fit several objects.

      CORRECT ALTERNATIVES (put in the fix):
        - ONE Root<>() for ONE implementation object that implements all the needed interfaces (list them all in its BEGIN_INTERFACE_MAP), then QueryInterface<>() the other interfaces from it — one process, one connection id, one cleanup. Reference: ThunderNanoServices Cobalt/Cobalt.cpp — _service->Root<Exchange::IBrowser>(_connectionId, ...), then _cobalt->QueryInterface<PluginHost::IStateControl>() and QueryInterface<Exchange::IApplication>().
        - Implement RPC::IRemoteConnection::INotification, service->Register() it in Initialize() and Unregister() it in Deinitialize(), check connection->Id() against the one stored id (rule_33), and submit a PluginHost::IShell::Job DEACTIVATED/FAILURE when it matches (as Cobalt and NetworkManager do).
        - In Deinitialize(): release the implementation, then RemoteConnection(id)->Terminate() and Release() (rule_32).
        - If parts genuinely must run in separate processes, split them into separate plugins, each with its own root config, connection id and cleanup.

      DO NOT FLAG:
        - A single Root<>() with complete remote-connection handling.
        - Plugins that do not use Root<>().
        - Several Root<>() calls in alternative code paths that can never both run in one activation (e.g. a retry or fallback branch that replaces the first result after releasing it) — verify from the control flow before flagging.

      OVERLAP: missing nullptr check of a Root<>() result is rule_20, missing Release() rule_21, missing Terminate() rule_32, and an unchecked connection id in an IRemoteConnection callback rule_33 — report each under its own rule. rule_32 and rule_33 skip in-process plugins; this rule does not.
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks. List every Root<>() call with its connection-id variable and the code path it is on; read the class declaration for RPC::IRemoteConnection::INotification and Initialize() for service->Register(); read Deinitialize() for RemoteConnection()/Terminate(); read the plugin config (.config / .conf.in / CMakeLists.txt) for the root section and mode."
    evidence_requirement: "Provide exact [File:line] citation for any failure: every Root<>() call and the connection-id variable it writes, the Deactivated()/notification declaration and the missing or present service->Register(), the Deinitialize() RemoteConnection()/Terminate() lines, and the config showing the current root mode. State the fix (single Root() + QueryInterface, complete IRemoteConnection handling, or separate plugins)."
```
</details>

<a id="rule91"></a>
<details>
<summary><b>rule_91 · No Activating Other Plugins From Plugin Code</b> · <code>violation</code> · Holistic · inter_plugin_design</summary>

```yaml
  - rule_id: "rule_91"
    name: "No Activating Other Plugins From Plugin Code"
    severity: "violation"
    category: "inter_plugin_design"
    review_question: |
      Using semantic reasoning over every place the plugin interacts with another plugin's lifecycle, does the plugin avoid STARTING (activating) other plugins itself — over COM-RPC or JSON-RPC — and instead leave plugin activation to Thunder and the platform configuration?

      FLAG (as VIOLATION) every code path that activates another plugin, in any of these forms:
        - COM-RPC through IShell: service->QueryInterfaceByCallsign<PluginHost::IShell>(callsign) followed by ->Activate(...) (any reason, e.g. PluginHost::IShell::REQUESTED), or Activate() on any other stored IShell* that is not the plugin's own.
        - COM-RPC through the Controller: Exchange::IController::ILifeTime (or similar Controller interfaces) Activate(callsign) / Clone-and-activate.
        - JSON-RPC: invoking the Controller's "activate" method — e.g. a JSONRPC::LinkType / SmartLinkType on "Controller.1" or "" with Invoke(..., "activate", {"callsign": ...}), a "Controller.1.activate" string, or an HTTP/WebSocket request to Thunder's Controller.
        - Helpers that wrap any of the above, followed into their definition: e.g. the RDK Utils::activatePlugin(shell, callsign) helper (helpers/UtilsController.h), a plugin-local activate(shell, callsign), startPlugin(), ensurePluginActive(), retry loops that call activate.
        - Typical RDK cases: rdkservices DisplaySettings onTimer() → activate(m_service, HDMICECSINK_CALLSIGN) (IShell::Activate); XCast, Telemetry, DeviceIdentification, FirmwareUpdate and Packager → Utils::activatePlugin(); RDKShell restoreWrapper() → Controller JSON-RPC "activate" over a LinkType.

      Also state in the finding, when it applies, the aggravating factors:
        - Activation is triggered from Initialize() (or anything Initialize() waits for): Initialize() runs during Thunder's plugin activation and Activate() is synchronous, so startup can stall or deadlock.
        - The caller waits for the activation without a timeout (e.g. Utils::activatePlugin's Core::Event::Lock() with no timeout).
        - The JSON-RPC form loops back into Thunder (also rule_86); the callsign is hardcoded (also rule_79); the wait uses sleep() (also rule_82).

      WHY: which plugins run, and in what order, is owned by Thunder and the platform configuration (autostart, startuporder, preconditions, the resident/app manager). A plugin that starts others hides its dependencies in code, bypasses that configuration (it can start a plugin the platform deliberately left off to save memory or CPU), races with Thunder's own activation, can create activation chains or cycles, and — because Activate() is synchronous — can block the calling thread or the whole startup sequence.

      CORRECT ALTERNATIVES (name the one that fits in the finding):
        - Declare the dependency in configuration instead of code: give the dependency autostart / a suitable startuporder in its config, and make the dependent plugin wait for it.
        - Wait instead of start: a subsystem precondition when the dependency provides one (rule_87); PluginHost::IPlugin::INotification registered with service->Register() and reacting in Activated(callsign, ...) / Deactivated(...); or RPC::PluginSmartInterfaceType<T>, which tracks the target becoming available (Operational()) without activating it (rule_73).
        - If the dependency must only run on demand, let the component that owns lifecycle decisions (the platform's app/resident manager or a dedicated lifecycle-manager plugin) start it — not a feature plugin.

      LIFECYCLE-MANAGER PLUGINS: a plugin whose documented, primary purpose is to start and stop other plugins on an explicit external request — e.g. ThunderNanoServices SwitchBoard (switching between plugins), Commander (scripted plugin control), DIALServer starting an app plugin on a DIAL start request, an RDK app launcher/window manager launching apps — is still REPORTED, downgraded to WARNING, stating that it is a lifecycle manager. Even then, report as VIOLATION if it activates from Initialize() or waits for the activation without a timeout. Never drop the finding silently.

      DO NOT FLAG:
        - Reading another plugin's state or properties without activating it (QueryInterfaceByCallsign<PluginHost::IShell>(...)->State(), ->PersistentPath(), etc. — e.g. ThunderNanoServices Svalbard reading VaultProvisioning's PersistentPath()).
        - The plugin activating or deactivating ITSELF through its own IShell (e.g. submitting PluginHost::IShell::Job DEACTIVATED/FAILURE for itself on a remote-connection loss).
        - The Controller plugin itself, and standalone programs with their own main() (test tools, activators run outside Thunder).
        - Registering a JSON-RPC method that happens to be named "activate" (e.g. ThunderNanoServices DHCPServer) — that is the plugin's own API, not an activation of another plugin.
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks. Follow every helper and wrapper into its definition to see whether it calls Activate() or the Controller's activate; determine from which function (Initialize(), a JSON-RPC handler, a timer, a notification) each activation path is reached and whether the caller waits for it; decide from the plugin's purpose whether it is a lifecycle-manager plugin."
    evidence_requirement: "Provide exact [File:line] citation for any failure: the activation call (Activate(), ILifeTime::Activate, or the Controller 'activate' invocation) and, for helpers, both the helper call site and the helper's Activate line; the target callsign; the function the path starts from (and whether it is Initialize()); whether the caller waits and with what timeout; and the replacement (configuration autostart/startuporder + precondition, IPlugin::INotification, PluginSmartInterfaceType, or the lifecycle owner). For a lifecycle-manager plugin, state why it qualifies."
```
</details>

<a id="rule92"></a>
<details>
<summary><b>rule_92 · Thunder Libraries Linked for Included Headers</b> · <code>violation</code> · Phase 7 checkpoint · cmake</summary>

```yaml
  - rule_id: "rule_92"
    name: "Thunder Libraries Linked for Included Headers"
    severity: "violation"
    phase: "cmake"

    extraction:
      target: "Every #include of a Thunder or ThunderClientLibraries header in the plugin sources (including Module.h and headers included under #if/#ifdef), and every find_package / target_link_libraries call in CMakeLists.txt"
      method: "Read every plugin source and header file for #include lines of Thunder headers, note the #if condition around each, then read CMakeLists.txt in full and reason about which libraries reach each target that compiles those files"
      code_block: "The Thunder #include lines in plugin sources, and the find_package / target_link_libraries lines (with their surrounding if()/else() branches) in CMakeLists.txt"

    bounded_query:
      question: "For every Thunder header the plugin includes, is the library that provides it linked to the plugin target in CMakeLists.txt — either directly or through a library that re-exports it publicly (as ${NAMESPACE}Plugins does for Core, COM and Messaging)?"
      expected_answer: "Yes"

    verification_logic:
      - "1. Read all plugin source and header files (including Module.h) and list every #include of a Thunder or ThunderClientLibraries header with its file:line and any #if/#ifdef condition around it. Local plugin headers, system headers and third-party headers are out of scope"
      - "2. Map each include folder to the library that provides it. ALREADY PROVIDED by ${NAMESPACE}Plugins::${NAMESPACE}Plugins (it links these PUBLIC): core/ (Core), com/ (COM), messaging/ (Messaging), plugins/ (Plugins), warningreporting/ (WarningReporting), and the legacy tracing/tracing.h compatibility header (installed by Messaging when LEGACY_TRACING_SUPPORT is on). Header-only COM interface declarations interfaces/I*.h need no library. MUST BE LINKED EXPLICITLY: websocket/ → ${NAMESPACE}WebSocket, cryptalgo/ → ${NAMESPACE}Cryptalgo (both are linked PRIVATE by Plugins, so they do not reach the plugin), localtracer/ → ${NAMESPACE}LocalTracer, privilegedrequest/ → ${NAMESPACE}PrivilegedRequest, processcontainers/ → ${NAMESPACE}ProcessContainers, hibernate/ → ${NAMESPACE}Hibernate, bluetooth/ → ${NAMESPACE}Bluetooth (bluetooth/audio/ → ${NAMESPACE}BluetoothAudio), definitions/definitions.h → ${NAMESPACE}Definitions, and ThunderClientLibraries headers (cryptography/, securityagent/, compositor/, ocdm/, displayinfo/, ...) → their client library. Generated JSON-RPC headers (interfaces/json/...) are checked by rule_85 — do not report them again here"
      - "3. If the plugin includes no header that must be linked explicitly (only the ones already provided by Plugins, or header-only interfaces) → SKIP this checkpoint"
      - "4. Read CMakeLists.txt in full: for each target that compiles a file from step 1 (the plugin module, and any separate implementation/helper library), collect what target_link_libraries links to it, including the if()/else() branch each link is in. Accept the templated ${NAMESPACE}<Lib>::${NAMESPACE}<Lib> target, a WPEFramework<Lib> or Thunder<Lib> legacy name or ALIAS, or a <PKG>_LIBRARIES variable set by that package's find_package"
      - "5. For each required library, reason whether it actually reaches the target: (a) find_package is called but the library is never passed to target_link_libraries (e.g. XCast calls find_package(WPEFrameworkSecurityUtil) but never links it, while XCastImplementation.cpp includes securityagent/SecurityTokenUtil.h); (b) the link is only in an if() branch while the include is unconditional; (c) the include is guarded by a macro that CMake sets when the package is found, but the found library is not linked in that same case"
      - "6. If the header is included but nothing from it is used (e.g. rdkservices HdmiCecSink.cpp / HdmiCec_2.cpp include websocket/URL.h and use none of it), still report it — the fix is to remove the include instead of linking"
      - "7. If any required library from step 2 does not reach the target → VIOLATION, one finding per missing library, citing the #include line and the CMakeLists.txt target_link_libraries line where it is missing"
      - "8. Otherwise → PASS"

    conditional: true
    skip_condition: "Plugin includes only Thunder headers that ${NAMESPACE}Plugins already provides (core/, com/, messaging/, plugins/, tracing/), header-only interfaces/I*.h, or generated JSON-RPC headers (rule_85)"

    violation_pattern: "Plugin includes a Thunder header but CMakeLists.txt never links the library that provides it"

    fix_template: |
      # WHY: a plugin is a shared library built with undefined symbols allowed, so a missing link
      # still builds — the symbol only resolves at load time because the Thunder process happens to
      # have the library loaded already. It breaks with -Wl,--no-undefined, in unit-test (L1) binaries
      # that link the plugin code, and whenever Thunder stops pulling that library in (Plugins links
      # WebSocket and Cryptalgo PRIVATE). Without find_package the include directories and compile
      # definitions of that library are also missing.

      # WRONG (rdkservices Messenger): Messenger.cpp includes cryptalgo/Hash.h and calls Crypto::SHA1
      find_package(${NAMESPACE}Plugins REQUIRED)
      find_package(${NAMESPACE}Definitions REQUIRED)
      target_link_libraries(${MODULE_NAME} PRIVATE
          ${NAMESPACE}Plugins::${NAMESPACE}Plugins
          ${NAMESPACE}Definitions::${NAMESPACE}Definitions)

      # Correct: find and link every Thunder library whose headers the plugin uses
      find_package(${NAMESPACE}Plugins REQUIRED)
      find_package(${NAMESPACE}Definitions REQUIRED)
      find_package(${NAMESPACE}Cryptalgo REQUIRED)
      target_link_libraries(${MODULE_NAME} PRIVATE
          ${NAMESPACE}Plugins::${NAMESPACE}Plugins
          ${NAMESPACE}Definitions::${NAMESPACE}Definitions
          ${NAMESPACE}Cryptalgo::${NAMESPACE}Cryptalgo)

      # WRONG (rdkservices XCast): the package is found but its library is never linked
      find_package(WPEFrameworkSecurityUtil)
      if(NOT WPEFRAMEWORK_SECURITYUTIL_FOUND)
          add_definitions(-DSECURITY_TOKEN_ENABLED=0)
      endif()
      target_link_libraries(${MODULE_NAME} PRIVATE ${NAMESPACE}Plugins::${NAMESPACE}Plugins)

      # Correct: link it in the same case the code uses it
      if(WPEFRAMEWORK_SECURITYUTIL_FOUND)
          target_link_libraries(${MODULE_NAME} PRIVATE ${WPEFRAMEWORK_SECURITYUTIL_LIBRARIES})
      endif()

      # Header included but unused (HdmiCecSink: #include "websocket/URL.h") → remove the #include

    citation:
      line_format: "[CMakeLists.txt:LINE] <header> included at [File:LINE] but ${NAMESPACE}<Lib> not linked"
      rule: "thunder-plugin-rules.yaml / rule_92"
```
</details>

---

## ✏️ 2. Changed plugin rules

| Rule | Name | Severity | What changed |
|---|---|---|---|
| [rule_09](#rule09) | No QueryInterfaceByCallsign as Member | `violation` | Also flags a result used without a nullptr check; one finding per call site |
| [rule_24](#rule24) | Constructor Must Be Empty | `violation` | JSON-RPC registration in the constructor now counts as non-trivial logic |
| [rule_29](#rule29) | JSON-RPC Register/Unregister Pairing | `violation` | Checks the constructor too; registration there is a VIOLATION |
| [rule_70](#rule70) | Logging Uses Thunder TRACE Only (No printf) | `warning` | Renamed; now covers every non-TRACE logger with ALLOWED / FLAG / DO NOT FLAG lists |
| [rule_74](#rule74) | Prefer WorkerPool for Background Tasks | `warning` | Detached threads are now always flagged, with the alternatives named |

The severity of these rules did not change.

<a id="rule09"></a>
<details>
<summary><b>rule_09 · No QueryInterfaceByCallsign as Member</b> · <code>violation</code></summary>

**What changed**
- The question now also asks for a nullptr check before use.
- A missing nullptr check is now a VIOLATION of rule_09 (before: an "additional finding" with no clear status).
- Each offending call site is reported as its own finding.
- `violation_pattern` and citation text updated to match.

**⬅️ Before** (`05a5699`)

```yaml
  - rule_id: "rule_09"
    name: "No QueryInterfaceByCallsign as Member"
    severity: "violation"
    phase: "code_style"

    extraction:
      target: "All QueryInterfaceByCallsign() call sites and the storage of their return values"
      method: "Read function bodies and class declarations and reason about the lifetime of the QueryInterfaceByCallsign() result — transient local use (acquired, used, released in same scope) is acceptable; storing in a member variable is not"
      code_block: "The QueryInterfaceByCallsign() call and any assignment of its result"

    bounded_query:
      question: "Is QueryInterfaceByCallsign() result used transiently (acquired, used, and released within the same scope) — never stored as a member variable?"
      expected_answer: "Yes"

    verification_logic:
      - "1. Read all QueryInterfaceByCallsign() call sites"
      - "2. Reason about the lifetime of the returned pointer: is it stored in a local variable or a class member?"
      - "3. If stored in a local variable and released before the function returns → acceptable"
      - "4. If stored in a class member variable as a raw pointer (persists across calls) → VIOLATION"
      - "5. If stored via PluginSmartInterfaceType → acceptable (handles plugin deactivation/dangling automatically)"
      - "6. Also check: is the result checked for nullptr before use? Null result means the plugin is unavailable."
      - "7. If QueryInterfaceByCallsign() result is used without a nullptr check → flag as additional finding"

    conditional: true
    skip_condition: "No QueryInterfaceByCallsign() calls found in the plugin"

    violation_pattern: "QueryInterfaceByCallsign() result stored as member variable — must be transient (acquired, used, released in same scope)"

    fix_template: |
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

    citation:
      line_format: "[PluginName.cpp:LINE] QueryInterfaceByCallsign() result stored as member variable"
      rule: "thunder-plugin-rules.yaml / rule_09"
```

**➡️ After** (this branch)

```yaml
  - rule_id: "rule_09"
    name: "No QueryInterfaceByCallsign as Member"
    severity: "violation"
    phase: "code_style"

    extraction:
      target: "All QueryInterfaceByCallsign() call sites and the storage of their return values"
      method: "Read function bodies and class declarations and reason about the lifetime of the QueryInterfaceByCallsign() result — transient local use (acquired, used, released in same scope) is acceptable; storing in a member variable is not"
      code_block: "The QueryInterfaceByCallsign() call and any assignment of its result"

    bounded_query:
      question: "Is every QueryInterfaceByCallsign() result used transiently (acquired, checked for nullptr, used, and released within the same scope) — never stored as a raw member variable and never used without a nullptr check?"
      expected_answer: "Yes"

    verification_logic:
      - "1. Read all QueryInterfaceByCallsign() call sites"
      - "2. Reason about the lifetime of the returned pointer: is it stored in a local variable or a class member?"
      - "3. If stored in a local variable and released before the function returns → acceptable for lifetime"
      - "4. If stored via PluginSmartInterfaceType → acceptable (handles plugin deactivation/dangling automatically)"
      - "5. Check that the result is tested for nullptr before it is used — a null result means the target plugin is unavailable"
      - "6. If stored in a class member variable as a raw pointer (persists across calls) OR used without a nullptr check → VIOLATION"
      - "7. Report each offending call site as its own finding under rule_09, citing that call site's [File:line]"

    conditional: true
    skip_condition: "No QueryInterfaceByCallsign() calls found in the plugin"

    violation_pattern: "QueryInterfaceByCallsign() result stored as raw member variable or used without nullptr check — must be transient and null-checked"

    fix_template: |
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

    citation:
      line_format: "[PluginName.cpp:LINE] QueryInterfaceByCallsign() result stored as raw member variable or used without nullptr check"
      rule: "thunder-plugin-rules.yaml / rule_09"
```
</details>

<a id="rule24"></a>
<details>
<summary><b>rule_24 · Constructor Must Be Empty</b> · <code>violation</code></summary>

**What changed**
- New step 4: `Register<>()`, `Property<>()`, `Exchange::JXxx::Register()`, `RegisterAll()` or `registerMethod()` in the constructor is non-trivial logic, because the methods can be called before `Initialize()` has run.
- Covers a helper base class (e.g. `AbstractPlugin`) when its source is in the reviewed code; no guessing when it is not.
- Reported under both rule_24 and rule_29.
- New WRONG / Correct example in `fix_template` (reference: ThunderNanoServices Cobalt).

**⬅️ Before** (`05a5699`)

```yaml
  - rule_id: "rule_24"
    name: "Constructor Must Be Empty"
    severity: "violation"
    phase: "lifecycle"

    extraction:
      target: "Plugin class constructor body"
      method: "Read the plugin class constructor implementation and reason about whether it performs any non-trivial initialization"
      code_block: "The complete constructor body"

    bounded_query:
      question: "Is the plugin constructor body empty (no initialization logic, only member initializer list with defaults if any)?"
      expected_answer: "Yes"

    verification_logic:
      - "1. Read the plugin constructor definition"
      - "2. Reason about whether the body performs any work beyond initializing members to null/default values"
      - "3. Resource acquisition, system calls, and service interactions must be in Initialize(), not the constructor"
      - "4. SYSLOG/TRACE calls for lifecycle tracing are harmless and should be IGNORED — do not flag a constructor that only contains logging"
      - "5. If the constructor body contains non-trivial logic (beyond logging) → report at severity level"

    conditional: false
    skip_condition: null

    violation_pattern: "Plugin constructor contains initialization logic — must be empty; initialization belongs in Initialize()"

    fix_template: |
      // WRONG:
      Dictionary::Dictionary() {
          _config.FromString("...");  // ← initialization logic in constructor
          _service = GetService();
      }

      // Correct:
      Dictionary::Dictionary()
          : _service(nullptr)
          , _config()
      {
          // empty — all initialization in Initialize()
      }

    citation:
      line_format: "[PluginName.cpp:LINE] Constructor contains initialization logic"
      rule: "thunder-plugin-rules.yaml / rule_24"
```

**➡️ After** (this branch)

```yaml
  - rule_id: "rule_24"
    name: "Constructor Must Be Empty"
    severity: "violation"
    phase: "lifecycle"

    extraction:
      target: "Plugin class constructor body"
      method: "Read the plugin class constructor implementation and reason about whether it performs any non-trivial initialization"
      code_block: "The complete constructor body"

    bounded_query:
      question: "Is the plugin constructor body empty (no initialization logic, only member initializer list with defaults if any)?"
      expected_answer: "Yes"

    verification_logic:
      - "1. Read the plugin constructor definition"
      - "2. Reason about whether the body performs any work beyond initializing members to null/default values"
      - "3. Resource acquisition, system calls, and service interactions must be in Initialize(), not the constructor"
      - "4. JSON-RPC method registration in the constructor is non-trivial logic: Register<>(), Property<>(), Exchange::JXxx::Register(*this, ...), RegisterAll(), or the rdkservices registerMethod() helper (AbstractPlugin). Methods registered here can be called as soon as the object exists, before Initialize() has run, so a call can reach a plugin with no IShell, no configuration and null members. A plugin's lifecycle is guaranteed only between Initialize() and Deinitialize(). If the main class derives from a helper base class (e.g. AbstractPlugin) whose constructor registers methods and that base class source is part of the reviewed code, flag it too; if the base class source is not available, do not guess. This case is also reported by rule_29 — report it under both rules"
      - "5. SYSLOG/TRACE calls for lifecycle tracing are harmless and should be IGNORED — do not flag a constructor that only contains logging"
      - "6. If the constructor body contains non-trivial logic (beyond logging) → report at severity level"

    conditional: false
    skip_condition: null

    violation_pattern: "Plugin constructor contains initialization logic — must be empty; initialization belongs in Initialize()"

    fix_template: |
      // WRONG:
      Dictionary::Dictionary() {
          _config.FromString("...");  // ← initialization logic in constructor
          _service = GetService();
      }

      // Correct:
      Dictionary::Dictionary()
          : _service(nullptr)
          , _config()
      {
          // empty — all initialization in Initialize()
      }

      // WRONG: JSON-RPC methods callable before Initialize()
      DisplayInfo::DisplayInfo() : PluginHost::JSONRPC() {
          Register<void, JsonData::DisplayInfo::DisplayinfoData>(_T("displayinfo"), &DisplayInfo::get_displayinfo, this);
      }

      // Correct: register in Initialize() once the handlers' dependencies are ready
      // (reference: ThunderNanoServices Cobalt/Cobalt.cpp — empty constructor,
      //  RegisterAll() / Exchange::JApplication::Register(*this, _application) in Initialize())

    citation:
      line_format: "[PluginName.cpp:LINE] Constructor contains initialization logic"
      rule: "thunder-plugin-rules.yaml / rule_24"
```
</details>

<a id="rule29"></a>
<details>
<summary><b>rule_29 · JSON-RPC Register/Unregister Pairing</b> · <code>violation</code></summary>

**What changed**
- Looks at the constructor, `Initialize()` and helpers such as `RegisterAll()`, not only `Initialize()`.
- Recognises `Register<>()`, `Property<>()`, `Exchange::JXxx::Register()` and `registerMethod()`.
- A handler registered in the constructor is now a VIOLATION (also reported by rule_24).
- Unregistration only in the destructor does not count; `JXxx::Unregister()` and `UnregisterAll()`-style helpers do.
- Skip condition, `violation_pattern`, `fix_template` and citation updated to match.

**⬅️ Before** (`05a5699`)

```yaml
  - rule_id: "rule_29"
    name: "JSON-RPC Register/Unregister Pairing"
    severity: "violation"
    phase: "implementation"

    extraction:
      target: "JSON-RPC Register() calls in Initialize() and matching Unregister() in Deinitialize()"
      method: "Read Initialize() and Deinitialize() and reason about JSON-RPC handler registration balance"
      code_block: "All JSONRPC Register() and Unregister() calls"

    bounded_query:
      question: "Is every JSON-RPC handler registered in Initialize() unregistered in Deinitialize()?"
      expected_answer: "Yes"

    verification_logic:
      - "1. If no JSONRPC::Register() calls in Initialize() → SKIP"
      - "2. Read Initialize() and list all JSONRPC::Register() calls and method names"
      - "3. Read Deinitialize() and verify matching JSONRPC::Unregister() for each registered method"
      - "4. Missing unregistration causes stale handler references after plugin deactivation"
      - "5. If any registration lacks a matching unregistration → VIOLATION"

    conditional: true
    skip_condition: "Plugin does not register JSON-RPC handlers"

    violation_pattern: "JSON-RPC handler registered in Initialize() but not unregistered in Deinitialize()"

    fix_template: |
      // WRONG:
      string Initialize(PluginHost::IShell* service) {
          Register<Params, Result>(_T("method"), &PluginName::Method, this);
      }
      void Deinitialize(PluginHost::IShell* service) {
          // Unregister<Result>(_T("method")) missing
      }

      // Correct:
      void Deinitialize(PluginHost::IShell* service) {
          Unregister(_T("method"));
      }

    citation:
      line_format: "[PluginName.cpp:LINE] JSON-RPC handler registered but not unregistered"
      rule: "thunder-plugin-rules.yaml / rule_29"
```

**➡️ After** (this branch)

```yaml
  - rule_id: "rule_29"
    name: "JSON-RPC Register/Unregister Pairing"
    severity: "violation"
    phase: "implementation"

    extraction:
      target: "Every JSON-RPC handler registration (in the constructor, Initialize(), or helpers they call) and the matching Unregister() calls in Deinitialize()"
      method: "Read the constructor, Initialize() and Deinitialize() (and any RegisterAll()/UnregisterAll()-style helper they call) and reason about where JSON-RPC handlers are registered and whether each one is unregistered"
      code_block: "All JSON-RPC Register()/Property()/JXxx::Register()/registerMethod() calls and all Unregister()/JXxx::Unregister() calls"

    bounded_query:
      question: "Is every JSON-RPC handler registered in Initialize() (not in the constructor) and unregistered in Deinitialize()?"
      expected_answer: "Yes"

    verification_logic:
      - "1. Read the constructor, Initialize(), and any helper they call (e.g. RegisterAll()); list every JSON-RPC registration — Register<>(), Property<>(), Exchange::JXxx::Register(*this, ...), the rdkservices registerMethod() helper — and note where each one happens"
      - "2. If the plugin registers no JSON-RPC handlers anywhere → SKIP"
      - "3. If any handler is registered in the constructor (or in a helper called only from the constructor) → VIOLATION: the method can be called as soon as the object exists, before Initialize() has set up IShell, configuration and members; a plugin's lifecycle is guaranteed only between Initialize() and Deinitialize(). Registration must move into Initialize(), after the objects the handlers use are ready (reference: ThunderNanoServices Cobalt/Cobalt.cpp calls RegisterAll() and Exchange::JApplication::Register(*this, _application) only after _application is obtained). This case is also reported by rule_24 — report it under both rules"
      - "4. Read Deinitialize() and check that every handler registered in Initialize() has a matching unregistration — Unregister(name), Exchange::JXxx::Unregister(*this), or an UnregisterAll()-style helper that covers it; unregistration only in the destructor does not count"
      - "5. Missing unregistration causes stale handler references after plugin deactivation"
      - "6. If any handler is registered in the constructor, or any registration lacks a matching unregistration in Deinitialize() → VIOLATION; otherwise PASS"

    conditional: true
    skip_condition: "Plugin registers no JSON-RPC handlers anywhere (constructor or Initialize())"

    violation_pattern: "JSON-RPC handler registered in the constructor, or registered in Initialize() but not unregistered in Deinitialize()"

    fix_template: |
      // WRONG:
      string Initialize(PluginHost::IShell* service) {
          Register<Params, Result>(_T("method"), &PluginName::Method, this);
      }
      void Deinitialize(PluginHost::IShell* service) {
          // Unregister<Result>(_T("method")) missing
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

    citation:
      line_format: "[PluginName.cpp:LINE] JSON-RPC handler registered in constructor / not unregistered in Deinitialize()"
      rule: "thunder-plugin-rules.yaml / rule_29"
```
</details>

<a id="rule70"></a>
<details>
<summary><b>rule_70 · Logging Uses Thunder TRACE Only (No printf)</b> · <code>warning</code></summary>

**What changed**
- Renamed from "No printf — Use Thunder Tracing".
- ALLOWED list: `TRACE`, `TRACE_GLOBAL`, `TRACE_DURATION`, `TRACE_L1`–`TRACE_L5`, and helper macros that expand only to these.
- FLAG list: direct console output, `SYSLOG`, RDK `LOGINFO`/`LOGERR`/…, per-plugin logger macros, syslog, GLib and other third-party loggers.
- DO NOT FLAG list: standalone tools, test and mock code, vendored code, `sprintf`/`snprintf` and other buffer formatting.
- One finding per logging mechanism (not per line), with the TRACE replacement.
- Explains why TRACE is required, and `review_method` / `evidence_requirement` now say to follow macros into their definitions.

**⬅️ Before** (`05a5699`)

```yaml
  - rule_id: "rule_70"
    name: "No printf — Use Thunder Tracing"
    severity: "warning"
    category: "code_quality_security"
    review_question: "Using semantic reasoning over all source files, is the plugin free of printf, fprintf, std::cout, std::cerr, and similar direct output calls — using Thunder tracing (TRACE, TRACE_L1, etc.) exclusively for logging and debug output?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**➡️ After** (this branch)

```yaml
  - rule_id: "rule_70"
    name: "Logging Uses Thunder TRACE Only (No printf)"
    severity: "warning"
    category: "code_quality_security"
    review_question: |
      Using semantic reasoning over every place the plugin writes log or debug output, does the plugin log ONLY through Thunder's TRACE macros — and through nothing else?

      ALLOWED (the only accepted logging):
        - TRACE(<category>, (_T("format"), args...)) with a Thunder trace category — Trace::Information, Trace::Warning, Trace::Error, Trace::Fatal, Trace::Initialisation, Trace::Text — or a category the plugin defines itself on top of Thunder messaging (DEFINE_MESSAGING_CATEGORY / Core::Messaging::BaseCategoryType of type TRACING).
        - TRACE_GLOBAL(...), TRACE_DURATION(...), TRACE_DURATION_GLOBAL(...).
        - TRACE_L1 ... TRACE_L5 (debug-only: compiled out unless _TRACE_LEVEL > 0). Allowed, but if one is used for an error or warning that must also be visible in release builds, mention that TRACE(Trace::Error / Trace::Warning, ...) is needed instead.
        - A plugin-local or shared helper macro/function whose definition expands ONLY to one of the above — follow it into its definition before deciding.

      FLAG (as WARNING) every other logging mechanism — one finding per mechanism (macro family / API), citing its definition (when it is a macro) and up to 5 representative call sites with the total count, NOT one finding per line:
        - Direct output calls: printf / vprintf / fprintf(stdout|stderr) / vfprintf / fputs or putchar to stdout|stderr / write() to file descriptor 1 or 2 / std::cout / std::cerr — reported together as ONE mechanism ("direct console output").
        - Thunder SYSLOG(...) / SYSLOG_GLOBAL(...) / SYSLOG_ANNOUNCE(...) — the project uses TRACE only; replace with TRACE using the matching category (Logging::Startup → Trace::Initialisation, Logging::Error → Trace::Error, Logging::Notification → Trace::Information, Logging::Fatal / Crash → Trace::Fatal).
        - RDK helper macros LOGINFO, LOGERR, LOGWARN, LOGDBG, LOGTRACE (entservices-helpers / rdkservices helpers/UtilsLogging.h — fprintf(stderr) inside a macro) and similar LOG_INFO / LOG_ERR style macros.
        - Per-plugin logger families, after following them into their definition: e.g. NMLOG_* (NetworkManager), DSLOG_*, MIRACASTLOG_*, TTSLOG_*, SAPLOG_*, MM_LOG* — flag unless the definition expands only to TRACE.
        - System and third-party loggers: syslog() / vsyslog() / openlog(), RDK_LOG / rdk_logger, GLib g_message / g_print / g_printerr / g_warning / g_debug / g_log, sd_journal_print, std::clog, puts / perror, spdlog / glog / log4c, and any custom file logger (an ofstream or FILE* the plugin writes log lines to).
        - A MACRO that hides printf/fprintf/cout (like LOGINFO) is reported as that macro family, not again as direct console output.

      WHY: TRACE goes through Thunder's messaging framework: every message is tagged with the plugin's module and category, each category can be switched on/off per plugin at runtime (Thunder config / Controller), the text is not even formatted when the category is disabled, and output is routed to wherever the platform sends Thunder messages (console, syslog, network, file). Other loggers always format and write, cannot be filtered per plugin or category, interleave unsynchronised on stdout/stderr, and bypass Thunder's routing — so logs from different plugins cannot be controlled or collected the same way.

      DO NOT FLAG:
        - Standalone programs in the repository with their own main() (tools, test apps), unit/L1/L2 test and mock code, and vendored third-party library sources.
        - Formatting into a buffer or string (sprintf, snprintf, std::ostringstream, Core::Format) — it prints nothing, whether or not the result is then passed to TRACE.
        - fprintf to a data file (not stdout/stderr) that is not a log.
        - ASSERT / VERIFY, JSON-RPC responses and event payloads, and writing data files that are not logs.

      FIX: replace each call with TRACE and the matching category, e.g. printf("x=%d\n", x) → TRACE(Trace::Information, (_T("x=%d"), x)); LOGINFO("x=%d", x) → TRACE(Trace::Information, (_T("x=%d"), x)); LOGERR → Trace::Error; LOGWARN → Trace::Warning. When a shared helper macro (such as LOGINFO in UtilsLogging.h) is used in many places, the smallest fix is to redefine the helper so it expands to TRACE — then every call site passes.
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks. Read every source and header file of the plugin, including shared helper headers it includes from the repository (e.g. helpers/UtilsLogging.h); follow every logging macro or wrapper function into its definition and decide from what it expands to, not from its name; group findings by mechanism."
    evidence_requirement: "Provide exact [File:line] citation for any failure: for each non-TRACE logging mechanism, its definition line (for a macro or wrapper), up to 5 representative call sites and the total number of calls, what it expands to (e.g. fprintf(stderr), syslog(), SYSLOG), and the TRACE replacement with the matching Trace:: category (or the one-line change to the helper definition)."
```
</details>

<a id="rule74"></a>
<details>
<summary><b>rule_74 · Prefer WorkerPool for Background Tasks</b> · <code>warning</code></summary>

**What changed**
- New strict section: every detached `std::thread` / pthread is flagged, one finding per detach site, with no exceptions.
- Explains why (thread per job, no limit, can outlive `Deinitialize()`, no part in Thunder shutdown).
- Names the correct alternatives: a member `Core::WorkerPool::JobType<T&>`, or `IWorkerPool::Instance().Submit()`.
- A joined long-lived worker thread is still reported as a WARNING; only detached threads are strict.
- `review_method` / `evidence_requirement` updated: find every thread and follow it to its join or detach.

**⬅️ Before** (`05a5699`)

```yaml
  - rule_id: "rule_74"
    name: "Prefer WorkerPool for Background Tasks"
    severity: "warning"
    category: "concurrency"
    review_question: "Using semantic reasoning over all background work and thread usage, does the plugin prefer Core::WorkerPool jobs over raw thread spawning (std::thread, pthread_create) for one-shot or periodic background tasks? WorkerPool jobs are managed, thread-pooled, and integrate with Thunder's shutdown sequence. Raw threads require manual join/detach in Deinitialize and do not participate in Thunder's cooperative shutdown."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

**➡️ After** (this branch)

```yaml
  - rule_id: "rule_74"
    name: "Prefer WorkerPool for Background Tasks"
    severity: "warning"
    category: "concurrency"
    review_question: |
      Using semantic reasoning over all background work and thread usage, does the plugin use Core::WorkerPool jobs instead of raw thread spawning (std::thread, pthread_create) for one-shot or periodic background tasks? WorkerPool jobs are managed, thread-pooled, and integrate with Thunder's shutdown sequence. Raw threads require manual join in Deinitialize and do not participate in Thunder's cooperative shutdown.

      DETACHED THREADS — STRICT, NO EXCEPTIONS: every std::thread (or pthread) that is detached — .detach() called on it, pthread_detach(), or a thread object let go so that nothing ever joins it — MUST be flagged, one finding per detach site. This includes the "one-shot" pattern: a thread created for a single job (e.g. inside a notification callback, a JSON-RPC handler, or a per-request helper such as launchRequestThread()) and immediately detached. Do NOT accept any justification for a detach: not a short task, not a comment saying it is safe, not a flag or sleep that "should" let it finish, not "it only runs once". Do NOT downgrade or skip it because the thread body looks harmless.

      WHY: (1) a new OS thread is created and destroyed for every job instead of reusing a WorkerPool thread; (2) there is no limit — a burst of events (e.g. during startup) creates a burst of threads; (3) nothing can wait for or cancel a detached thread, so it can still be running after Deinitialize() and touch destroyed plugin members — a crash risk (rule_61 also reports it when nothing guarantees the thread ends before Deinitialize() returns); (4) it does not take part in Thunder's shutdown.

      CORRECT ALTERNATIVES (name the one that fits in the finding):
        - Repeating or re-triggered job owned by the plugin: a member Core::WorkerPool::JobType<T&> created in the constructor with *this, started with Submit() or Reschedule(time), work done in T::Dispatch(), and Revoke()d in Deinitialize() (reference: ThunderNanoServicesRDK WebBridge/WebBridge.h:175 — `Core::WorkerPool::JobType<WebBridge&> _cleaner;`, rescheduled from WebBridge.cpp; add the Revoke() in Deinitialize(), which that reference omits — see rule_49).
        - Single fire-and-forget job: Core::IWorkerPool::Instance().Submit(Core::ProxyType<Core::IDispatch>(...)) with a guard so the job cannot use the plugin after Deinitialize() (rule_49).

      A non-detached std::thread that is a long-lived worker (started in Initialize(), stopped and joined in Deinitialize()) is still reported here as a WARNING to prefer WorkerPool / Core::Thread, but only detached threads are strict.
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks. Find every thread creation in every file, including lambdas passed to std::thread and helper functions, and follow each thread object to see whether it is joined or detached."
    evidence_requirement: "Provide exact [File:line] citation for any failure: the thread creation line and, for detached threads, the .detach()/pthread_detach() line; state the function it is in (callback, handler, helper), what the thread does, and which alternative (member WorkerPool::JobType or IWorkerPool::Instance().Submit()) applies."
```
</details>

---

## ✏️ 3. Changed interface rules

| Rule | Name | Severity | What changed |
|---|---|---|---|
| [core_2_1](#core21) | Interface Declaration Shape | `warning` | Final step now says WARNING (was VIOLATION), matching the rule's severity |
| [core_4_1](#core41) | Pure Virtual Methods Only | `warning` | Final step now says WARNING (was VIOLATION), matching the rule's severity |
| [core_5_1](#core51) | Return Type Conventions | `violation` | Pre-Thunder 5.0 (`WPEFramework`) interfaces are now skipped |
| [core_10_1](#core101) | @json Tag (CRITICAL) | `warning` | Final step now says WARNING (was VIOLATION) and asks whether JSON-RPC was intended |
| [advisory_m1_1](#advisorym11) | Single Responsibility Principle | `warning` | Step now says WARNING (was VIOLATION), matching the rule's severity |

The `severity` field of these rules did not change; the steps now lead to the same severity.

<a id="core21"></a>
<details>
<summary><b>core_2_1 · Interface Declaration Shape</b> · <code>warning</code></summary>

**What changed**
- Step 5: "→ VIOLATION" changed to "→ WARNING", matching `severity: "warning"`.

**⬅️ Before** (`05a5699`)

```yaml
  - id: "core_2_1"
    name: "Interface Declaration Shape"
    severity: "warning"
    description: |
      Thunder COM interfaces must follow the correct declaration shape:
      - Must be a struct (not class) with the EXTERNAL macro
      - Must inherit virtually from Core::IUnknown
      - Must declare a nested enum with the ID value (RPC::ID_*)
      - All methods must be pure virtual
    extraction_logic: |
      1. Read the interface struct declaration
      2. Examine the struct keyword, EXTERNAL macro, and inheritance list
      3. Check for the nested enum { ID = RPC::ID_* }
      4. Examine all method declarations for pure virtual (= 0)
    verification_logic: |
      1. Verify the declaration uses 'struct EXTERNAL IName'
      2. Verify inheritance is 'virtual public Core::IUnknown'
      3. Verify a nested enum contains ID = RPC::ID_*
      4. Verify all methods are pure virtual (= 0)
      5. If any fails → VIOLATION
    violation_pattern: "Interface missing EXTERNAL macro, wrong inheritance, missing ID enum, or non-pure-virtual methods"
    fix_template: |
      // WRONG:
      class IDictionary : public Core::IUnknown {
          enum { ID = 0x100 };  // ← raw value, not RPC::ID_*
          virtual void Get(const string& key) { }  // ← not pure virtual
        };

      // Correct:
      struct EXTERNAL IDictionary : virtual public Core::IUnknown {
          enum { ID = RPC::ID_DICTIONARY };
          virtual Core::hresult Get(const string& key, string& value /* @out */) = 0;
      };
    citation: |
      ThunderInterfaces/interfaces/IDictionary.h:LINE - struct EXTERNAL shape
```

**➡️ After** (this branch)

```yaml
  - id: "core_2_1"
    name: "Interface Declaration Shape"
    severity: "warning"
    description: |
      Thunder COM interfaces must follow the correct declaration shape:
      - Must be a struct (not class) with the EXTERNAL macro
      - Must inherit virtually from Core::IUnknown
      - Must declare a nested enum with the ID value (RPC::ID_*)
      - All methods must be pure virtual
    extraction_logic: |
      1. Read the interface struct declaration
      2. Examine the struct keyword, EXTERNAL macro, and inheritance list
      3. Check for the nested enum { ID = RPC::ID_* }
      4. Examine all method declarations for pure virtual (= 0)
    verification_logic: |
      1. Verify the declaration uses 'struct EXTERNAL IName'
      2. Verify inheritance is 'virtual public Core::IUnknown'
      3. Verify a nested enum contains ID = RPC::ID_*
      4. Verify all methods are pure virtual (= 0)
      5. If any fails → WARNING
    violation_pattern: "Interface missing EXTERNAL macro, wrong inheritance, missing ID enum, or non-pure-virtual methods"
    fix_template: |
      // WRONG:
      class IDictionary : public Core::IUnknown {
          enum { ID = 0x100 };  // ← raw value, not RPC::ID_*
          virtual void Get(const string& key) { }  // ← not pure virtual
        };

      // Correct:
      struct EXTERNAL IDictionary : virtual public Core::IUnknown {
          enum { ID = RPC::ID_DICTIONARY };
          virtual Core::hresult Get(const string& key, string& value /* @out */) = 0;
      };
    citation: |
      ThunderInterfaces/interfaces/IDictionary.h:LINE - struct EXTERNAL shape
```
</details>

<a id="core41"></a>
<details>
<summary><b>core_4_1 · Pure Virtual Methods Only</b> · <code>warning</code></summary>

**What changed**
- Step 5: "→ VIOLATION" changed to "→ WARNING", matching `severity: "warning"`.

**⬅️ Before** (`05a5699`)

```yaml
  - id: "core_4_1"
    name: "Pure Virtual Methods Only"
    severity: "warning"
    description: |
      Thunder COM interface methods must be pure virtual (= 0). No default
      implementations, no inline code, no static methods, no non-virtual methods.
      The interface is a pure abstract contract - all implementation is in the
      implementing class, not in the interface.
    extraction_logic: |
      1. Read all method declarations in the interface struct
      2. Check each method for the = 0 specifier
      3. Look for any inline code, default implementations, or static methods
    verification_logic: |
      1. Every method in the interface must end with = 0
      2. No method may have a body (even {})
      3. No static methods allowed in interfaces
      4. No non-virtual methods (constructors, operators excepted)
      5. If any violation → VIOLATION
    violation_pattern: "Non-pure-virtual method, inline implementation, or static method in COM interface"
    fix_template: |
      // WRONG:
      virtual Core::hresult Get(const string& key, string& value) {
          value = "default";   // ← inline implementation
          return Core::ERROR_NONE;
      }

      // Correct:
      virtual Core::hresult Get(const string& key, string& value /* @out */) = 0;
    citation: |
      ThunderInterfaces/interfaces/IDictionary.h - pure virtual methods
```

**➡️ After** (this branch)

```yaml
  - id: "core_4_1"
    name: "Pure Virtual Methods Only"
    severity: "warning"
    description: |
      Thunder COM interface methods must be pure virtual (= 0). No default
      implementations, no inline code, no static methods, no non-virtual methods.
      The interface is a pure abstract contract - all implementation is in the
      implementing class, not in the interface.
    extraction_logic: |
      1. Read all method declarations in the interface struct
      2. Check each method for the = 0 specifier
      3. Look for any inline code, default implementations, or static methods
    verification_logic: |
      1. Every method in the interface must end with = 0
      2. No method may have a body (even {})
      3. No static methods allowed in interfaces
      4. No non-virtual methods (constructors, operators excepted)
      5. If any of the above is broken → WARNING
    violation_pattern: "Non-pure-virtual method, inline implementation, or static method in COM interface"
    fix_template: |
      // WRONG:
      virtual Core::hresult Get(const string& key, string& value) {
          value = "default";   // ← inline implementation
          return Core::ERROR_NONE;
      }

      // Correct:
      virtual Core::hresult Get(const string& key, string& value /* @out */) = 0;
    citation: |
      ThunderInterfaces/interfaces/IDictionary.h - pure virtual methods
```
</details>

<a id="core51"></a>
<details>
<summary><b>core_5_1 · Return Type Conventions</b> · <code>violation</code></summary>

**What changed**
- Pre-5.0 interfaces (namespace `WPEFramework`) are out of scope: their `uint32_t` returns are correct.
- New first step: work out the Thunder version from the namespace.
- Removed the old "legacy interfaces → flag as warning" step, which conflicted with the skip.

**⬅️ Before** (`05a5699`)

```yaml
  - id: "core_5_1"
    name: "Return Type Conventions"
    severity: "violation"
    description: |
      In Thunder 5.0+, all COM interface methods annotated with @json (i.e. methods
      that generate JSON-RPC code) MUST return Core::hresult. Void return types and
      other return types are not allowed for JSON-RPC-generating methods.
      Methods in pure COM interfaces (no @json) should also use Core::hresult for
      error reporting where applicable.

      Exceptions:
      - Notification/event methods (methods in interfaces tagged with @event, such as
        INotification or ICallback) MUST return void, not Core::hresult.
      - Legacy/old interfaces (pre-Thunder 5.0) may not adhere to this rule.
    extraction_logic: |
      1. Read all interface method declarations
      2. Note which methods are under a @json-tagged interface or have @json annotations
      3. Identify notification/event interfaces (tagged with @event)
      4. Check the return type of each method
    verification_logic: |
      1. For interfaces tagged with @json (or in Thunder 5.0+ contexts), all methods must return Core::hresult
      2. Exception: methods in @event-tagged notification interfaces MUST return void
      3. Void return types are not allowed for non-notification JSON-RPC methods
      4. Custom return types (not Core::hresult) for non-status purposes are not allowed - use @out parameters instead
      5. Legacy interfaces (pre-Thunder 5.0) may not comply - flag as warning, not violation
      6. If any non-notification JSON-RPC method lacks Core::hresult return type → VIOLATION
    violation_pattern: "Interface method does not return Core::hresult - required for @json interfaces in Thunder 5.0+"
    fix_template: |
      // WRONG:
      virtual void SetVolume(const uint8_t volume) = 0;
      virtual string GetStatus() = 0;

      // Correct:
      virtual Core::hresult SetVolume(const uint8_t volume) = 0;
      virtual Core::hresult GetStatus(string& status /* @out */) = 0;
    citation: |
      ThunderInterfaces/interfaces/IAudioOutput.h - Core::hresult return types
```

**➡️ After** (this branch)

```yaml
  - id: "core_5_1"
    name: "Return Type Conventions"
    severity: "violation"
    description: |
      In Thunder 5.0+, all COM interface methods annotated with @json (i.e. methods
      that generate JSON-RPC code) MUST return Core::hresult. Void return types and
      other return types are not allowed for JSON-RPC-generating methods.
      Methods in pure COM interfaces (no @json) should also use Core::hresult for
      error reporting where applicable.

      Exceptions:
      - Notification/event methods (methods in interfaces tagged with @event, such as
        INotification or ICallback) MUST return void, not Core::hresult.
      - Legacy/old interfaces (pre-Thunder 5.0, namespace WPEFramework) are out of scope for this
        rule: they correctly use uint32_t and are not flagged.
    extraction_logic: |
      1. Determine the Thunder version: namespace WPEFramework → pre-5.0; namespace Thunder → 5.0+
      2. Read all interface method declarations
      3. Note which methods are under a @json-tagged interface or have @json annotations
      4. Identify notification/event interfaces (tagged with @event)
      5. Check the return type of each method
    verification_logic: |
      1. If the interface is pre-Thunder 5.0 (namespace WPEFramework) → SKIP this rule (uint32_t returns are correct there)
      2. For Thunder 5.0+ interfaces tagged with @json, all methods must return Core::hresult
      3. Exception: methods in @event-tagged notification interfaces MUST return void
      4. Void return types are not allowed for non-notification JSON-RPC methods
      5. Custom return types (not Core::hresult) for non-status purposes are not allowed - use @out parameters instead
      6. If any non-notification JSON-RPC method lacks Core::hresult return type → VIOLATION
    violation_pattern: "Interface method does not return Core::hresult - required for @json interfaces in Thunder 5.0+"
    fix_template: |
      // WRONG:
      virtual void SetVolume(const uint8_t volume) = 0;
      virtual string GetStatus() = 0;

      // Correct:
      virtual Core::hresult SetVolume(const uint8_t volume) = 0;
      virtual Core::hresult GetStatus(string& status /* @out */) = 0;
    citation: |
      ThunderInterfaces/interfaces/IAudioOutput.h - Core::hresult return types
```
</details>

<a id="core101"></a>
<details>
<summary><b>core_10_1 · @json Tag (CRITICAL)</b> · <code>warning</code></summary>

**What changed**
- Step 4: "→ VIOLATION" changed to "→ WARNING (and ask whether JSON-RPC generation was intended)", matching `severity: "warning"`.

**⬅️ Before** (`05a5699`)

```yaml
  - id: "core_10_1"
    name: "@json Tag (CRITICAL)"
    severity: "warning"
    description: |
      Without the @json tag, ZERO JSON-RPC code is generated for the interface.
      This is the most common critical omission. The tag must appear immediately
      above the struct declaration as: // @json 1.0.0
      No blank lines are allowed between the @json tag and the struct declaration.
      If an interface intentionally does not need JSON-RPC (pure COM only), the
      absence of @json is acceptable - but this must be an intentional design choice.

      Hints that an interface was meant to be a JSON-RPC interface:
      - Presence of tags like @alias, @text, @opaque, @bitmask, @index in comments
      - Methods using @in/@out parameter annotations
      - Interface resembles a service API (properties, events, methods)
      If such hints are present but @json is missing, flag as warning and ask
      whether the interface was intended to generate JSON-RPC code.
    extraction_logic: |
      1. Read the lines immediately above the 'struct EXTERNAL I...' declaration
      2. Look for a // @json comment with a version number
      3. Check there are no blank lines between the tag and the struct declaration
    verification_logic: |
      1. If the interface is intended to generate JSON-RPC code: verify // @json N.N.N appears immediately above the struct declaration
      2. No blank lines between the @json tag and the struct line
      3. If the interface is intentionally JSON-RPC-free (pure COM) → acceptable, note as design choice
      4. If @json is missing from an interface that should have it → VIOLATION
    violation_pattern: "@json tag missing above interface struct declaration - no JSON-RPC code will be generated"
    fix_template: |
      // WRONG:
      struct EXTERNAL IDictionary : virtual public Core::IUnknown {
          // ← @json tag missing - no RPC code will be generated

      // Correct:
      // @json 1.0.0
      struct EXTERNAL IDictionary : virtual public Core::IUnknown {
    citation: |
      ThunderInterfaces/interfaces/IDictionary.h:LINE - @json 1.0.0 above struct
```

**➡️ After** (this branch)

```yaml
  - id: "core_10_1"
    name: "@json Tag (CRITICAL)"
    severity: "warning"
    description: |
      Without the @json tag, ZERO JSON-RPC code is generated for the interface.
      This is the most common critical omission. The tag must appear immediately
      above the struct declaration as: // @json 1.0.0
      No blank lines are allowed between the @json tag and the struct declaration.
      If an interface intentionally does not need JSON-RPC (pure COM only), the
      absence of @json is acceptable - but this must be an intentional design choice.

      Hints that an interface was meant to be a JSON-RPC interface:
      - Presence of tags like @alias, @text, @opaque, @bitmask, @index in comments
      - Methods using @in/@out parameter annotations
      - Interface resembles a service API (properties, events, methods)
      If such hints are present but @json is missing, flag as warning and ask
      whether the interface was intended to generate JSON-RPC code.
    extraction_logic: |
      1. Read the lines immediately above the 'struct EXTERNAL I...' declaration
      2. Look for a // @json comment with a version number
      3. Check there are no blank lines between the tag and the struct declaration
    verification_logic: |
      1. If the interface is intended to generate JSON-RPC code: verify // @json N.N.N appears immediately above the struct declaration
      2. No blank lines between the @json tag and the struct line
      3. If the interface is intentionally JSON-RPC-free (pure COM) → acceptable, note as design choice
      4. If @json is missing from an interface that should have it → WARNING (and ask whether JSON-RPC generation was intended)
    violation_pattern: "@json tag missing above interface struct declaration - no JSON-RPC code will be generated"
    fix_template: |
      // WRONG:
      struct EXTERNAL IDictionary : virtual public Core::IUnknown {
          // ← @json tag missing - no RPC code will be generated

      // Correct:
      // @json 1.0.0
      struct EXTERNAL IDictionary : virtual public Core::IUnknown {
    citation: |
      ThunderInterfaces/interfaces/IDictionary.h:LINE - @json 1.0.0 above struct
```
</details>

<a id="advisorym11"></a>
<details>
<summary><b>advisory_m1_1 · Single Responsibility Principle</b> · <code>warning</code></summary>

**What changed**
- Step 2: "→ VIOLATION" changed to "→ WARNING", matching `severity: "warning"`.

**⬅️ Before** (`05a5699`)

```yaml
  - id: "advisory_m1_1"
    name: "Single Responsibility Principle"
    severity: "warning"
    description: |
      Each COM interface should have a single, clearly defined responsibility.
      An interface that mixes unrelated concerns (e.g. audio control + network management)
      is harder to implement, test, and maintain. If an interface is doing too many
      unrelated things, it should be split into multiple focused interfaces.
    extraction_logic: |
      1. Read the full interface and identify all the method groups
      2. Reason about whether all methods serve a single coherent purpose
      3. Look for method groups that could logically belong to separate interfaces
    verification_logic: |
      1. Reason about the interface's overall purpose from its name and method set
      2. If methods clearly belong to two or more distinct responsibilities → VIOLATION
      3. Minor convenience methods on an otherwise focused interface are acceptable
      4. Apply judgment: is the mixing of concerns gratuitous or is there a clear design reason?
    violation_pattern: "Interface mixes multiple unrelated responsibilities - consider splitting into focused interfaces"
    fix_template: |
      // WRONG: IDictionaryAndNetwork mixes dictionary and network concerns
      struct EXTERNAL IDictionaryAndNetwork : virtual public Core::IUnknown {
          virtual Core::hresult Get(const string& key, string& value) = 0;
          virtual Core::hresult GetNetworkStatus(string& status) = 0;  // ← unrelated
      };

      // Correct: split into IDictionary and INetwork
    citation: |
      ThunderInterfaces/interfaces/IHdmiCecSink.h - single responsibility
```

**➡️ After** (this branch)

```yaml
  - id: "advisory_m1_1"
    name: "Single Responsibility Principle"
    severity: "warning"
    description: |
      Each COM interface should have a single, clearly defined responsibility.
      An interface that mixes unrelated concerns (e.g. audio control + network management)
      is harder to implement, test, and maintain. If an interface is doing too many
      unrelated things, it should be split into multiple focused interfaces.
    extraction_logic: |
      1. Read the full interface and identify all the method groups
      2. Reason about whether all methods serve a single coherent purpose
      3. Look for method groups that could logically belong to separate interfaces
    verification_logic: |
      1. Reason about the interface's overall purpose from its name and method set
      2. If methods clearly belong to two or more distinct responsibilities → WARNING
      3. Minor convenience methods on an otherwise focused interface are acceptable
      4. Apply judgment: is the mixing of concerns gratuitous or is there a clear design reason?
    violation_pattern: "Interface mixes multiple unrelated responsibilities - consider splitting into focused interfaces"
    fix_template: |
      // WRONG: IDictionaryAndNetwork mixes dictionary and network concerns
      struct EXTERNAL IDictionaryAndNetwork : virtual public Core::IUnknown {
          virtual Core::hresult Get(const string& key, string& value) = 0;
          virtual Core::hresult GetNetworkStatus(string& status) = 0;  // ← unrelated
      };

      // Correct: split into IDictionary and INetwork
    citation: |
      ThunderInterfaces/interfaces/IHdmiCecSink.h - single responsibility
```
</details>
