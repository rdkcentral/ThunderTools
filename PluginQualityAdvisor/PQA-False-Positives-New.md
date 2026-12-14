# PQA False Positives

PluginQualityAdvisor findings that were checked against the real plugin code and found to be **false positives**.

**Verdicts:** ❌ False positive · ⚠️ Partly right (real issue, wrong rule or severity) · ✅ Confirmed (not a false positive)

---

<a id="fp-01"></a>
## FP-01 · rule_41 Reverse-Order Cleanup · AudioOutput

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-audiooutput`, branch `develop` @ `70ab051` (2026-12-09) |
| **File / lines** | `plugin/AudioOutput.cpp`: `Initialize()` 61–97, `Deinitialize()` 99–125 |
| **Source report** | Issue 4, row 42 |
| **Advisor claim** | **VIOLATION**: "Deinitialize releases plugin resources before unregistering the service notification" |
| **Verdict** | ❌ **False positive** for rule_41; the observation belongs to **rule_53** |
| **Root cause** | The prompt's completeness sweep line for rule_41 includes rule_53's check |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_41"
    name: "Reverse-Order Cleanup"
    severity: "violation"
    category: "lifecycle_integrity"
    review_question: "Using semantic reasoning over Initialize() and Deinitialize(), does Deinitialize() release resources in reverse order of how they were acquired in Initialize()?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

### Why the advisor got it wrong

**Report:** [entservices-audiooutput validation report (2026-11-20), Issue 4](http://10.6.57.74:8765/Reports/plugin/entservices-audiooutput_validation_2026-11-20.html#issue-4)

1. **The code passes rule_41.** `Initialize()` acquires in this order, and `Deinitialize()` undoes it in exact reverse:

   | Step | `Initialize()`: acquire | `Deinitialize()`: release |
   |---|---|---|
   | 1 | `_service->AddRef()` (73) | `_service->Release()`, **last** |
   | 2 | `_service->Register(&_connectionNotification)` (74) | `_service->Unregister(&_connectionNotification)` (121) |
   | 3 | `_audioOutput = _service->Root<IAudioOutput>(…)` (76) | `_audioOutput->Release()` |
   | 4 | `_configure = _audioOutput->QueryInterface<IConfiguration>()` (79) | `_configure->Release()` |
   | 5 | `Exchange::JAudioOutput::Register(*this, _audioOutput)` (88) | `Exchange::JAudioOutput::Unregister(*this)` |
   | 6 | `_audioOutput->Register(&_notification)` (89) | `_audioOutput->Unregister(&_notification)` (106), **first** |

2. **The prompt adds rule_53's check to rule_41.** The completeness sweep in `Prompts/thunder-plugin-review.prompt.md` (line 132 in ThunderTools master `05a5699`) says:
   > **rule_41** (Reverse-order cleanup): list acquisition order in `Initialize()`; verify `Deinitialize()` releases in strict reverse; **`service->Unregister()` must be FIRST**

   "Unregister must be FIRST" is rule_53's check, and for this plugin it contradicts "strict reverse": strict reverse puts `Unregister` near the end (line 121 ✅), "must be FIRST" puts it at the start (❌). The model followed the more concrete instruction and filed the result under rule_41.

3. **The real issue is rule_53.** `_service->Unregister` at line 121 comes after `_audioOutput->Release()`, so it is a genuine rule_53 finding and should be reported once, under rule_53, not under rule_41.

### rule_41 vs rule_53

The finding is really about rule_53, which reads in full:

```yaml
  - rule_id: "rule_53"
    name: "Handler Registration Order in Initialize/Deinitialize"
    severity: "violation"
    category: "jsonrpc_compliance"
    review_question: "Using semantic reasoning over Initialize() and Deinitialize(): (1) Are notification handlers registered AFTER the interfaces they observe are fully acquired and set up? (2) Is service->Unregister() the FIRST operation performed in Deinitialize() — before any resource release, interface release, or state teardown? Calling service->Unregister() at the very start of Deinitialize() is mandatory: the plugin must stop receiving IPlugin::INotification callbacks (Activated, Deactivated, Unavailable) before it begins releasing its own resources. If Unregister() happens late, a notification callback can fire on a partially-deinitialized plugin and access already-released state, causing undefined behavior or crashes."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure. For Deinitialize() ordering violations, cite both the line where service->Unregister() appears AND the line of the first resource release that precedes it."
```

| | **rule_41** Reverse-Order Cleanup | **rule_53** Handler Registration Order |
|---|---|---|
| Severity / category | violation · lifecycle_integrity | violation · jsonrpc_compliance |
| Asks | Is cleanup the **reverse** of acquisition? | (1) Handlers registered after their interfaces are acquired? (2) Is `service->Unregister()` the **FIRST** operation in `Deinitialize()`? |
| Protects against | Using an object after the thing it came from was released | A callback (`Activated` / `Deactivated` / `Unavailable`) running on a half-torn-down plugin |
| Where `service->Unregister()` belongs | Near the **end** under strict reverse (the observer was registered early) | At the **start** |
| AudioOutput today | ✅ PASS | ❌ FAIL: `_service->Unregister` is at line 121 |

Both rules judge the **same line**, `_service->Unregister(&_connectionNotification)`, and want it in **opposite places**. The check that failed here, "Unregister must be first", is rule_53's.

---

<a id="fp-02"></a>
## FP-02 · rule_62 Deinitialize Pointer Safety · AudioOutput

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-audiooutput`, branch `develop` @ `70ab051` (2026-12-09) |
| **File / lines** | `plugin/AudioOutput.cpp`: `Deinitialize()` 120–123, `Deactivated()` 135–138 |
| **Framework checked** | `rdkcentral/Thunder` master @ `7456f45`: `Source/com/Communicator.h`, `Source/Thunder/PluginServer.h`, `Source/plugins/IShell.h` |
| **Source report** | Issue 7, row 45 |
| **Advisor claim** | **VIOLATION**: "There is no synchronization guaranteeing an already-running `Deactivated` callback has finished using `_service` before teardown proceeds" |
| **Verdict** | ❌ **False positive** (actual severity: informational) |
| **Root cause** | The guarantee is in Thunder's code, not the plugin's; rule_62 does not say that `IShell::Unregister()` already provides it |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_62"
    name: "Deinitialize Pointer Safety"
    severity: "violation"
    category: "lifecycle_integrity"
    review_question: "Using semantic reasoning over Deinitialize() and all background tasks: (1) Is every pointer member explicitly set to nullptr in Deinitialize() after being released, so a double-Deinitialize cannot cause a double-release? (2) Is there a guarantee that no worker thread, background job, or async callback can access framework pointers (IShell*, service pointers, notification interfaces) after Deinitialize() has completed and nulled them?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

### Why the advisor got it wrong

**Report:** [entservices-audiooutput validation report (2026-11-20), Issue 7](http://10.6.57.74:8765/Reports/plugin/entservices-audiooutput_validation_2026-11-20.html#issue-7)

**The code the advisor flagged:**

```cpp
// Deinitialize()
120  _connectionId = 0;
121  _service->Unregister(&_connectionNotification);   // stop receiving connection callbacks
122  _service->Release();
123  _service = nullptr;

// Deactivated(): called by Thunder when the out-of-process part's connection closes
135  if (connection->Id() == _connectionId) {
136      ASSERT(nullptr != _service);
137      Core::IWorkerPool::Instance().Submit(
138          PluginHost::IShell::Job::Create(_service, PluginHost::IShell::DEACTIVATED, PluginHost::IShell::FAILURE));
     }
```

The advisor's concern: `Deinitialize()` and `Deactivated()` run on **different threads**, so `Deactivated()` could still be at lines 136–138 while `Deinitialize()` runs lines 122–123 and uses a released or `nullptr` `_service`. It found no lock in the plugin and applied rule_62 part (2). (This only matters when the plugin is built out-of-process, `PLUGIN_AUDIOOUTPUT_MODE=LOCAL`; the default `Off` has no `Deactivated()` at all.)

**What Thunder actually does:**

1. `Closed()` calls `Deactivated()` **while holding a lock** (`Communicator.h:1371-1403`):
   ```cpp
   _adminLock.Lock();
   ...
   while (observer != _observers.end()) {
       (*observer)->Deactivated(...);   // AudioOutput::Deactivated() runs here, lock held
       observer++;
   }
   ...
   _adminLock.Unlock();
   ```
2. `Unregister()` takes the **same lock** to remove the observer (`Communicator.h:1267-1285`).
3. The job owns its own reference: `IShell::Job` calls `AddRef()` in its constructor and `Release()` in its destructor (`IShell.h`), so the job submitted at line 138 keeps the shell alive after the plugin's `Release()`.

So when `Deinitialize()` reaches line 121, there are only two possibilities:

| When `Deinitialize()` reaches `Unregister` (121) | Result |
|---|---|
| `Deactivated()` is **not** running | The listener is removed at once. Thunder never calls `Deactivated()` again, so lines 122–123 are safe |
| `Deactivated()` **is** running | `Unregister` **waits** for the lock until `Deactivated()` returns, which used a valid `_service`. Then the listener is removed, so lines 122–123 are safe |

**Against rule_62:**

| rule_62 asks | AudioOutput | Result |
|---|---|---|
| (1) Every released pointer set to `nullptr` | `_configure`, `_audioOutput`, `_service` all nulled | ✅ PASS |
| (2) No callback can use framework pointers after teardown | `Unregister` waits for a running callback and blocks new ones; the job holds its own reference | ✅ PASS |

**In short:**
- The synchronisation is in **Thunder** (`Communicator.h`), not in the plugin. The advisor reads only the plugin's files, saw no lock there and concluded there was none.
- rule_62 part (2) asks for a "guarantee" but does not say that `IShell::Unregister()` already provides one for connection and plugin observers.
- Its suggested fix (an extra plugin lock around `Deactivated()` and teardown) would add a second lock taken in the opposite order to Thunder's `_adminLock` on another thread, which risks a **deadlock**.

### Suggested fix

- **rule_62 part (2)**: add
  > `IShell::Unregister()` for `RPC::IRemoteConnection::INotification` / `IPlugin::INotification` waits for a running callback and prevents new ones (framework lock). Releasing or nulling a pointer **after** that `Unregister()` is safe and needs no extra plugin lock. Do not flag this pattern.
- **Expected after fix:** rule_62 PASS for AudioOutput. The separate `_connectionId = 0` (line 120) data race stays under its own finding (Issue 5).

---

<a id="fp-03"></a>
## FP-03 · rule_73 PluginSmartInterfaceType for Persistent COMRPC Proxies · AVInput

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-avinput`, branch `develop` @ `d4781f8` (2026-12-09) |
| **File / lines** | `plugin/AVInput.h:73-75` (member `_avInput`), `plugin/AVInput.cpp`: `Initialize()` 80–82, `Deinitialize()` 117–153, `Deactivated()` 344 |
| **Framework checked** | `rdkcentral/Thunder` master @ `7456f45`: `Source/plugins/Types.h` (`PluginSmartInterfaceType`) |
| **Source report** | Issue 12 · `entservices-avinput_2026-11-11.html:L30` · validation report `entservices-avinput_validation_2026-11-23.html#issue-12` |
| **Advisor claim** | **WARNING**: "The persistent `IAVInput` proxy is a raw pointer and may become invalid on plugin deactivation." Fix: use `PluginSmartInterfaceType` |
| **Validation report said** | PARTIALLY VALID (actual severity: MEDIUM) |
| **Verdict** | ❌ **False positive** for rule_73 (actual severity: informational) |
| **Root cause** | rule_73 is about interfaces of **other plugins**; `_avInput` is the plugin's **own implementation**, created with `Root<>()`. Neither the rule nor the prompt sweep says how to tell the two apart |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_73"
    name: "Use PluginSmartInterfaceType for Persistent COMRPC Proxies"
    severity: "warning"
    category: "inter_plugin_design"
    review_question: "Using semantic reasoning over all persistent COMRPC proxy storage (member variables holding a COMRPC interface to another plugin), does the plugin use PluginSmartInterfaceType to store such proxies — rather than a raw pointer OR RPC::SmartInterfaceType directly? PluginSmartInterfaceType automatically handles the case where the remote plugin is deactivated (dangling proxy), invalidating the local reference safely by registering for IPlugin::INotification. RPC::SmartInterfaceType operates only at the COMRPC channel level via the Operational() callback — it does NOT register for Thunder plugin Activated/Deactivated lifecycle notifications and therefore does not protect against dangling references when a plugin is deactivated while the channel remains up. Exception: proxies to IController interfaces do not require this. Exception: a class that inherits RPC::SmartInterfaceType as a base class AND implements Operational() with proper event registration/unregistration (effectively reimplementing plugin-level lifecycle awareness) may be acceptable — but must be carefully reviewed to confirm it handles all deactivation cases that PluginSmartInterfaceType would handle automatically."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure, stating whether the violation is a raw pointer or RPC::SmartInterfaceType usage and why PluginSmartInterfaceType is more appropriate."
```

### Why the advisor got it wrong

**Report:** [entservices-avinput validation report (2026-11-23), Issue 12](http://10.6.57.74:8765/Reports/plugin/entservices-avinput_validation_2026-11-23.html#issue-12)

**The code the advisor flagged:**

```cpp
// plugin/AVInput.h:75
Exchange::IAVInput* _avInput {};

// plugin/AVInput.cpp:82 (Initialize)
_avInput = service->Root<Exchange::IAVInput>(_connectionId, 5000, _T("AVInputImplementation"));
```

The advisor read `_avInput` as a long-lived raw pointer to **another plugin's** interface, which could dangle if that plugin is deactivated, and recommended `PluginSmartInterfaceType`.

**1. `_avInput` is not another plugin.** It is AVInput's own implementation (`AVInputImplementation`, same repo), started with `Root<>()` and a **class name**. rule_73 covers interfaces of other plugins, which are obtained by **callsign**. AVInput itself has both kinds, so the difference is visible in the same plugin:

| Question | DeviceSettings, used by AVInput (another plugin) | AVInput's `_avInput` (own implementation) |
|---|---|---|
| How is the pointer obtained? | `DSHelper::Open(service, "AVInput")` (`AVInput.cpp:89`) → `PluginSmartInterfaceType::Open(service, "org.rdk.DeviceSettings")`, by **callsign** | `Root<>()` (`AVInput.cpp:82`), by **class name** `"AVInputImplementation"` |
| Does it have a callsign? | Yes (`org.rdk.DeviceSettings`) | **No**: it is not a plugin |
| Can it be deactivated on its own while AVInput runs? | **Yes**: crash, restart, `Controller.1.deactivate` | **No**: it starts and stops with AVInput |
| rule_73's danger ("the remote plugin is deactivated") | ✅ Real, so `PluginSmartInterfaceType` is used | ❌ Cannot happen |

**2. The suggested fix cannot be applied.** `PluginSmartInterfaceType` (Thunder `Source/plugins/Types.h`) watches a plugin **by callsign** (`shell->Register(this, _callsign)`). `AVInputImplementation` has no callsign, so `_avInput` cannot be stored in one. The validation report reached the same point: "the recommendation's applicability is not established".

**3. Where rdkcentral really uses `PluginSmartInterfaceType`.** In the rdkcentral entservices repos (`develop`), it is used for exactly one purpose: talking to the **DeviceSettings plugin**, through the shared helper `DSHelper` in `rdkcentral/entservices-helpers` (`helpers/DeviceSettingsInterface.h`):

```cpp
class DSHelper : public RPC::PluginSmartInterfaceType<Exchange::IDeviceSettings>   // line 753
{
    static constexpr const char* kDefaultCallsign = "org.rdk.DeviceSettings";       // line 759
    ...
    const uint32_t result = BaseClass::Open(_service, callsign);                     // line 808
```

Thirteen plugins use it: AVInput, AudioOutput, AVOutput, DeviceInfo, DisplayInfo, DisplaySettings, FrameRate, FrontPanel, HdcpProfile, HdmiCecSink, HdmiCecSource, PlayerInfo and SystemServices. A typical user, HdcpProfile (`entservices-hdcpprofile`, `HdcpProfileImplementation.cpp`):

```cpp
class HdcpProfileImplementation : ..., public DSHelper                         // .h:43

void HdcpProfileImplementation::OnDeviceSettingsActivated()                     // .cpp:103  DeviceSettings came up
{
    auto* vp = DSHelper::AcquireSubInterface<Exchange::IDeviceSettingsVideoPort>();
    if (vp != nullptr) { vp->Register("HdcpProfile", &_DSVideoPortNotification); vp->Release(); }
}

void HdcpProfileImplementation::OnDeviceSettingsDeactivated()                   // .cpp:146  DeviceSettings went down
{
    auto* vp = DSHelper::AcquireSubInterface<Exchange::IDeviceSettingsVideoPort>();
    if (vp != nullptr) { vp->Unregister(&_DSVideoPortNotification); vp->Release(); }
}

DSHelper::Close();                                                              // .cpp:76   on shutdown
```

```
10:00  HdcpProfile starts → DSHelper::Open() → DeviceSettings is up → OnDeviceSettingsActivated() → subscribed
10:30  DeviceSettings crashes → OnDeviceSettingsDeactivated() → pointer dropped, nothing dangling
10:31  Thunder restarts DeviceSettings → OnDeviceSettingsActivated() again → re-subscribed automatically
```

No rdkcentral plugin stores a `Root<>()` proxy in `PluginSmartInterfaceType`; the only other user is Thunder's own sample (`ThunderNanoServices/examples/PluginSmartInterfaceType/`, Castor calling the Pollux plugin by callsign). AVInput follows this exactly: `PluginSmartInterfaceType` (via `DSHelper`) for DeviceSettings, a raw pointer for its own `Root<>()` implementation.

**4. The real risk is already handled.** The only way `_avInput` can go bad while AVInput runs is the implementation process crashing (out-of-process mode). AVInput handles that with Thunder's standard `Root<>()` pattern:

| Mechanism | Where |
|---|---|
| Watch the connection: `_service->Register(&_avInputNotification)` | `AVInput.cpp:80`, before `Root<>()` |
| On connection loss, deactivate itself: `Submit(IShell::Job::Create(_service, DEACTIVATED, FAILURE))` | `AVInput.cpp:344` (`Deactivated()`) |
| Stop watching, release and null the proxy, terminate the connection | `AVInput.cpp:117`, `137`, `139`, `153` (`Deinitialize()`) |

**5. The validation report's "valid part" is not a defect.** It says the plugin "retains a raw interface pointer … and explicitly releases it at teardown". That is the correct storage for a `Root<>()` proxy, and the same report notes the source "does not establish a concrete stale dereference". So nothing remains for rule_73 to report: the finding is a false positive, not partly valid.

**In short:**
- The prompt's rule_73 sweep line (`Prompts/thunder-plugin-review.prompt.md:138` in ThunderTools master `05a5699`) says: *"list all member variables that are raw `I*` pointers to another plugin's interface … each should use `PluginSmartInterfaceType`"*.
- The advisor saw a raw pointer to an `Exchange::` interface, the kind normally used between plugins, and concluded "another plugin" from how the member **looks**.
- It did not check **how** the pointer is obtained (`Root<>()` with a class name, not a callsign). Neither the rule nor the sweep tells it to, or says that `Root<>()` proxies are out of scope.

### Suggested fix

- **rule_73 YAML** (`review_question`), add an exception:
  > Exception: a proxy obtained with `service->Root<>()` to the plugin's **own** implementation is out of scope: it has no callsign and its lifetime is handled by the `RPC::IRemoteConnection::INotification` observer and `Deinitialize()`. rule_73 applies only to interfaces of **other plugins** obtained by callsign (e.g. `QueryInterfaceByCallsign`).
- **Prompt sweep line** (`Prompts/thunder-plugin-review.prompt.md:138` in ThunderTools master `05a5699`), replace with:
  ```markdown
  - **rule_73** (PluginSmartInterfaceType): list member variables holding an interface of ANOTHER plugin obtained
    by callsign (`QueryInterfaceByCallsign` or similar) as a raw `I*` or via `RPC::SmartInterfaceType` — each
    should use `PluginSmartInterfaceType`. Do NOT list proxies obtained with `service->Root<>()` (the plugin's
    own implementation); their lifetime is covered by the IRemoteConnection observer and `Deinitialize()`.
  ```
- **Expected after fix:** rule_73 PASS for `_avInput`. A raw member holding another plugin's interface obtained by callsign is still flagged.

---

<a id="fp-04"></a>
## FP-04 · rule_79 No Hardcoded Plugin Callsigns · AVInput

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-avinput`, branch `develop` @ `d4781f8` (2026-12-09) |
| **File / line** | `plugin/AVInput.cpp:82` |
| **Framework checked** | `rdkcentral/Thunder` master @ `7456f45`: `Source/plugins/IShell.h:399` (`Root()` signature) |
| **Source report** | Issue 14 · `entservices-avinput_2026-11-11.html:L32` · validation report `entservices-avinput_validation_2026-11-20.html#issue-14` |
| **Advisor claim** | **WARNING**: "The implementation locator is embedded in the Root call and couples the wrapper to a fixed implementation name" |
| **Validation report said** | PARTIALLY VALID (actual severity: INFORMATIONAL) |
| **Verdict** | ❌ **False positive** for rule_79 (actual severity: informational) |
| **Root cause** | `"AVInputImplementation"` is a C++ **class name** passed to `Root<>()`, not a plugin callsign; the prompt sweep asks to flag "any other hardcoded plugin callsign" by searching string literals, and this literal looks like a plugin name |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_79"
    name: "No Hardcoded Plugin Callsigns"
    severity: "warning"
    category: "inter_plugin_design"
    review_question: "Using semantic reasoning over all inter-plugin communication, does the plugin avoid hardcoding callsign strings (e.g. \"org.rdk.DeviceInfo\", \"LocationSync\") directly in code? Hardcoded callsigns create brittle dependencies on specific plugin names that may differ across platforms or deployments. Callsigns should come from plugin configuration."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

### Why the advisor got it wrong

**Report:** [entservices-avinput validation report (2026-11-20), Issue 14](http://10.6.57.74:8765/Reports/plugin/entservices-avinput_validation_2026-11-20.html#issue-14)

**The code the advisor flagged:**

```cpp
// plugin/AVInput.cpp:82
_avInput = service->Root<Exchange::IAVInput>(_connectionId, 5000, _T("AVInputImplementation"));
```

The advisor read `"AVInputImplementation"` as a hardcoded plugin name ("implementation locator") that should come from configuration.

**1. rule_79 is about callsigns used to reach another plugin.** A **callsign** is the name a plugin instance is known by in Thunder. It is set in configuration and can differ per platform. Code that reaches **another** plugin with a hardcoded callsign, e.g. `QueryInterfaceByCallsign<…>("org.rdk.DisplaySettings")`, breaks if a platform names that plugin differently. That is what rule_79 targets.

**2. `"AVInputImplementation"` is not a callsign.** Thunder's `IShell::Root()` (`Source/plugins/IShell.h:399`) takes a **class name**:

```cpp
REQUESTEDINTERFACE* Root(uint32_t& pid, const uint32_t waitTime, const string className, const uint32_t version = ~0)
//                                                                ↑ a CLASS NAME, not a callsign
```

AVInput has three different names, and only one of them is a callsign:

| Identifier | What it is | Where it is defined | Configurable? |
|---|---|---|---|
| `org.rdk.AVInput` | **Callsign** of the plugin | `AVInput.conf.in:2`, `AVInput.config` | Yes, already in configuration |
| `libAVInputImplementation.so` | **Locator**: the library that holds the implementation | `AVInput.conf.in:10`: `rootobject.add("locator", "lib@PLUGIN_IMPLEMENTATION@.so")`, set from `plugin/CMakeLists.txt:20` | Yes, already in configuration |
| `"AVInputImplementation"` | **Class name** inside that library, which `Root<>()` creates | `AVInputImplementation.cpp:42`: `SERVICE_REGISTRATION(AVInputImplementation, 1, 0)` | No: a compile-time identity |

- The class name must **match** `SERVICE_REGISTRATION(AVInputImplementation, …)` in the same repo. It is not another plugin and is not used for inter-plugin communication.
- The advisor's wording "implementation locator" mixes up two things: the **locator** (library name) is already in configuration; the **class name** is not meant to be.
- A class-name literal in `Root<>()` is the standard Thunder pattern, e.g. ThunderNanoServicesRDK `DeviceInfo.cpp:70` (`_T("DeviceInfoImplementation")`) and `DisplayInfo.cpp:55` (`_T("DisplayInfoImplementation")`).

**3. Moving it to configuration would make things worse.** The class name and `SERVICE_REGISTRATION(AVInputImplementation, …)` are compiled together. If the name came from configuration, a typo or a platform override could make `Root<>()` ask for a class that does not exist in the library; `Root<>()` then returns `nullptr` and the plugin fails to activate. The validation report warns about the same regression risk: moving it "could … prevent Root from resolving the implementation".

**4. The validation report's "valid part" is not a rule_79 issue.** It says "the implementation class name is a literal at the Root call site". That is true, but a literal class name is not a callsign, and rule_79 is only about callsigns. The same report says the finding "treats that local implementation locator as a plugin callsign" and that "no fix is warranted". So nothing remains for rule_79 to report: the finding is a false positive, not partly valid.

**In short:**
- The prompt's rule_79 sweep line (`Prompts/thunder-plugin-review.prompt.md:147` in ThunderTools master `05a5699`) says: *"search every file for string literals containing `"org.rdk.`, `"org.metrological.`, or **any other hardcoded plugin callsign** — flag each one; callsigns must come from configuration"*.
- "Any other hardcoded plugin callsign" is open-ended and driven by a **string-literal search**. `"AVInputImplementation"` is a string literal containing the plugin's name, so it looks like a callsign.
- Neither the rule nor the sweep says that the `className` argument of `Root<>()` and `SERVICE_REGISTRATION` names are not callsigns. The advisor did not check which **parameter** the literal is passed to.

### Suggested fix

- **rule_79 YAML** (`review_question`), add:
  > A callsign is the configured name of a plugin instance used to reach **another** plugin (e.g. `QueryInterfaceByCallsign`, JSON-RPC link targets). Class names are **not** callsigns: the `className` argument of `service->Root<>()` and names in `SERVICE_REGISTRATION(...)` / `Metadata<...>` must not be reported.
- **Prompt sweep line** (`Prompts/thunder-plugin-review.prompt.md:147` in ThunderTools master `05a5699`), replace with:
  ```markdown
  - **rule_79** (No hardcoded callsigns): search every file for string literals containing `"org.rdk.`,
    `"org.metrological.` or another plugin's callsign that are USED TO REACH ANOTHER PLUGIN (QueryInterfaceByCallsign,
    JSON-RPC link/client targets, IShell lookups) — flag each one; callsigns must come from configuration.
    Do NOT flag the className argument of `service->Root<>()` or SERVICE_REGISTRATION names.
  ```
- **Expected after fix:** rule_79 PASS for `AVInput.cpp:82`. A literal like `QueryInterfaceByCallsign<…>("org.rdk.DisplaySettings")` is still flagged.

---

<a id="fp-05"></a>
## FP-05 · rule_34 Startmode Declaration · DeviceDiagnostics

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-devicediagnostics`, branch `develop` @ `0b502ea` (2026-12-09) |
| **File / line** | `plugin/DeviceDiagnostics.conf.in:3` (also `plugin/DeviceDiagnostics.config:1`) |
| **Source report** | Issue 11, row 48 · validation report `entservices-devicediagnostics_validation_2026-11-20.html#issue-11` |
| **Advisor claim** | 💡 **SUGGESTION** (downgraded from VIOLATION): "The .conf.in has no startmode entry … autostart is the legacy equivalent." Fix: `startmode = "Deactivated"` |
| **Validation report said** | FALSE POSITIVE: "Rule_34 explicitly says that absence of startmode with autostart for a pre-Thunder 5.0 WPEFramework plugin is the valid legacy equivalent." Actual severity: informational |
| **Verdict** | ⚠️ **Rule-design issue**: the advisor **followed rule_34 exactly**; the rule contradicts itself |
| **Root cause** | rule_34 step 4 says `autostart` is "the valid legacy equivalent" **and** "downgrade to SUGGESTION"; the prompt's "Downgrade ≠ Discard" then forces a finding for something the rule calls valid |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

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

### Why the advisor got it wrong

**Report:** [entservices-devicediagnostics validation report (2026-11-20), Issue 11](http://10.6.57.74:8765/Reports/plugin/entservices-devicediagnostics_validation_2026-11-20.html#issue-11)

**The configuration the advisor flagged:**

```
# plugin/DeviceDiagnostics.conf.in
1  precondition = ["Platform"]
2  callsign = "org.rdk.DeviceDiagnostics"
3  autostart = "false"
4  startuporder = "@PLUGIN_DEVICEDIAGNOSTICS_STARTUPORDER@"

# plugin/DeviceDiagnostics.config
1  set (autostart false)
```

- There is no `startmode` anywhere in `plugin/`.
- `DeviceDiagnostics.cpp`, `DeviceDiagnostics.h`, `DeviceDiagnosticsImplementation.cpp` and `DeviceDiagnosticsImplementation.h` all use `namespace WPEFramework`, so this is a **pre-Thunder 5.0** plugin.

**1. `autostart` and `startmode` say the same thing.** Both tell Thunder what to do with the plugin when Thunder starts:

| Setting | Thunder generation | Values |
|---|---|---|
| `autostart` | Older (R2 – R4) | `true` = activate at boot, `false` = don't |
| `startmode` | Newer (later R4 releases; expected in Thunder 5) | `Activated`, `Deactivated`, `Unavailable` |

`autostart = "false"` means the same as `startmode = "Deactivated"`. DeviceDiagnostics already declares how it starts.

**2. The advisor did exactly what rule_34 says.**

| Step | Check | DeviceDiagnostics | Result |
|---|---|---|---|
| 3 | `startmode` present? | No | Not PASS |
| 4 | `autostart` present **and** `namespace WPEFramework`? | Yes / yes | **Downgrade to SUGGESTION** |
| Prompt JUDGE step | Downgraded finding must still be reported | — | 💡 SUGGESTION reported |

The JUDGE step in `Prompts/thunder-plugin-review.prompt.md:164` (ThunderTools master `05a5699`) says:
> **CRITICAL: Downgrade ≠ Discard.** A downgraded finding MUST still appear in the report at its reduced severity.

**3. But step 4 contradicts itself.** In one sentence it says `autostart` is **"the valid legacy equivalent"** (so nothing is wrong) and **"downgrade to SUGGESTION"** (so report it):

| Reader | Reads step 4 as | Outcome |
|---|---|---|
| Advisor | "downgrade to SUGGESTION" + "Downgrade ≠ Discard" | 💡 Reported |
| Validator | "valid legacy equivalent" | ❌ Should not be reported |

Both are reading the rule correctly. The result can also change between runs, depending on which half of step 4 the model gives more weight to.

**4. The suggestion is only useful on some platforms.** `namespace WPEFramework` alone does not tell which Thunder version DeviceDiagnostics runs on:
- On an R4 release that **already supports `startmode`**, adding `startmode = "Deactivated"` is a harmless, forward-looking improvement.
- On an **older** R4 / R2 that does not know `startmode`, `autostart` is the correct and only setting, so there is nothing to suggest.

**5. The fix template is wrong for this plugin.** The template always shows `startmode = Activated`. For a plugin with `autostart = "false"` the equivalent is `startmode = "Deactivated"`; copying the template as written would make DeviceDiagnostics start at boot.

**In short:** this is not a mistake by the advisor. It is a **rule-design issue**: rule_34 step 4 calls `autostart` valid and asks for a finding at the same time, and the prompt's "Downgrade ≠ Discard" turns that into a reported suggestion.

### Suggested fix

Make step 4 state one clear outcome. Choose one:

| Option | New step 4 | Effect on DeviceDiagnostics |
|---|---|---|
| **A: legacy is fine** (matches the validator) | "…autostart present and namespace WPEFramework → **PASS** (autostart is the valid legacy equivalent; no finding)" | No finding |
| **B: nudge migration** | "…→ **SUGGESTION**: add `startmode` alongside `autostart` **only if the target Thunder version supports `startmode`**; otherwise PASS" | 💡 Only where the platform supports it |

- **Fix template:** make it match the existing `autostart` value: `autostart = "false"` → `startmode = "Deactivated"`, `autostart = "true"` → `startmode = "Activated"`.
- **No code change** is needed in DeviceDiagnostics now.
- **Expected after fix (option A):** rule_34 PASS for DeviceDiagnostics. A `namespace Thunder` plugin with only `autostart` is still a VIOLATION (step 6), and a plugin with neither `startmode` nor `autostart` is still a VIOLATION (step 5).

---

<a id="fp-06"></a>
## FP-06 · rule_73 PluginSmartInterfaceType for Persistent COMRPC Proxies · DeviceSettings

**Same as [FP-03](#fp-03) (AVInput): the pointers are the plugin's own `Root<>()` implementation, not another plugin. Same root cause, same rule fix. This entry shows the pattern repeats across plugins.**

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-devicesettings`, branch `develop` @ `62606e3` (2026-12-09) |
| **File / lines** | `plugin/DeviceSettings.h:312-320` (members), `plugin/DeviceSettings.cpp`: `Initialize()` 120–170, `Deactivated()` 425–432, `Deinitialize()` |
| **Source report** | Issue 12, source report line 49 |
| **Advisor claim** | **WARNING**: "The wrapper keeps remote interface proxies as raw `Exchange::IDeviceSettings*` members; because the Root() connection can be deactivated independently, a plain pointer does not provide PluginSmartInterfaceType deactivation tracking." |
| **Validation report said** | FALSE POSITIVE (actual severity: informational) |
| **Verdict** | ❌ **False positive**; the validation is correct |
| **Root cause** | As FP-03: rule_73 and its sweep line do not exclude proxies obtained with `Root<>()` (or with `QueryInterface` on a `Root<>()` object), so the advisor judged by the look of raw `Exchange::I…*` members |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_73"
    name: "Use PluginSmartInterfaceType for Persistent COMRPC Proxies"
    severity: "warning"
    category: "inter_plugin_design"
    review_question: "Using semantic reasoning over all persistent COMRPC proxy storage (member variables holding a COMRPC interface to another plugin), does the plugin use PluginSmartInterfaceType to store such proxies — rather than a raw pointer OR RPC::SmartInterfaceType directly? PluginSmartInterfaceType automatically handles the case where the remote plugin is deactivated (dangling proxy), invalidating the local reference safely by registering for IPlugin::INotification. RPC::SmartInterfaceType operates only at the COMRPC channel level via the Operational() callback — it does NOT register for Thunder plugin Activated/Deactivated lifecycle notifications and therefore does not protect against dangling references when a plugin is deactivated while the channel remains up. Exception: proxies to IController interfaces do not require this. Exception: a class that inherits RPC::SmartInterfaceType as a base class AND implements Operational() with proper event registration/unregistration (effectively reimplementing plugin-level lifecycle awareness) may be acceptable — but must be carefully reviewed to confirm it handles all deactivation cases that PluginSmartInterfaceType would handle automatically."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure, stating whether the violation is a raw pointer or RPC::SmartInterfaceType usage and why PluginSmartInterfaceType is more appropriate."
```

### Why the advisor got it wrong

**Report:** [entservices-devicesettings validation report (2026-11-20), Issue 12](http://10.6.57.74:8765/Reports/plugin/entservices-devicesettings_validation_2026-11-20.html#issue-12)

**The code the advisor flagged:**

```cpp
// plugin/DeviceSettings.h:312-320
Exchange::IDeviceSettings*            _mDeviceSettings;
Exchange::IDeviceSettingsCompositeIn* _mDeviceSettingsCompositeIn;
DeviceSettingsAudio*                  _mDeviceSettingsAudio;
Exchange::IDeviceSettingsFPD*         _mDeviceSettingsFPD;
Exchange::IDeviceSettingsDisplay*     _mDeviceSettingsDisplay;
Exchange::IDeviceSettingsHDMIIn*      _mDeviceSettingsHDMIIn;
Exchange::IDeviceSettingsHost*        _mDeviceSettingsHost;
Exchange::IDeviceSettingsVideoPort*   _mDeviceSettingsVideoPort;
Exchange::IDeviceSettingsVideoDevice* _mDeviceSettingsVideoDevice;
```

The advisor read these nine raw pointers as interfaces of **another plugin** that could be deactivated on its own, and recommended `PluginSmartInterfaceType`.

**1. The main pointer is the plugin's own implementation, via `Root<>()`** (`DeviceSettings.cpp:128`, and the same call at `:227`, so both the `USE_LEGACY_INTERFACE` path and the `#else` path):

```cpp
_mDeviceSettings = service->Root<Exchange::IDeviceSettings>(mConnectionId, RPC::CommunicationTimeOut, _T("DeviceSettingsImp"));
```

`"DeviceSettingsImp"` is the class registered in the same repo (`DeviceSettingsImplementation.cpp:89`: `SERVICE_REGISTRATION(DeviceSettingsImp, 1, 0)`): a **class name**, not a callsign.

**2. The other eight are other "faces" of that same object** (`DeviceSettings.cpp:151-170`):

```cpp
_mDeviceSettingsFPD    = _mDeviceSettings->QueryInterface<Exchange::IDeviceSettingsFPD>();
_mDeviceSettingsHDMIIn = _mDeviceSettings->QueryInterface<Exchange::IDeviceSettingsHDMIIn>();
_mDeviceSettingsAudio  = _mDeviceSettings->QueryInterface<Exchange::IDeviceSettingsAudio>();
// … VideoPort, VideoDevice, Host, CompositeIn, Display
```

`DeviceSettingsImp` implements all these interfaces, so `QueryInterface` returns another part of **the same object**. All nine pointers lead to one object, DeviceSettings' own implementation; none of them is another plugin.

| Question | Another plugin | DeviceSettings' nine pointers |
|---|---|---|
| Obtained how? | By **callsign**, e.g. `PluginSmartInterfaceType::Open(service, "org.rdk.X")` | `Root<>("DeviceSettingsImp")` + `QueryInterface` |
| Has a callsign? | Yes | **No**: `DeviceSettingsImp` is not a plugin |
| Can be deactivated on its own? | Yes | **No**: lives and dies with DeviceSettings |
| Can `PluginSmartInterfaceType` wrap it? | Yes | **No**: no callsign to watch |

**3. DeviceSettings is the plugin others watch with `PluginSmartInterfaceType`.** `INTERFACE_AGGREGATE` (`DeviceSettings.h:283-292`) publishes these nine pointers so **other** plugins can reach DeviceSettings. Those consumers, the 13 plugins that use `DSHelper` (see [FP-03](#fp-03)), track DeviceSettings with `PluginSmartInterfaceType` by its callsign `org.rdk.DeviceSettings`. That protection belongs on the consumer side, not inside DeviceSettings itself.

**4. The real risk is already handled.** The only real danger is the implementation's **process crashing** (out-of-process mode). DeviceSettings uses Thunder's standard `Root<>()` pattern:

| Step | Code |
|---|---|
| Watch the connection to the implementation | `DeviceSettings.cpp:120`: `mService->Register(mNotificationSink.baseInterface<RPC::IRemoteConnection::INotification>())` |
| On connection loss, deactivate the whole plugin | `DeviceSettings.cpp:425-432`: `Deactivated()` → `if (mConnectionId == connection->Id()) Submit(IShell::Job::Create(mService, DEACTIVATED, FAILURE))` |
| Release and null all nine pointers | `Deinitialize()`: each sub-interface `->Release(); … = nullptr;`, then `_mDeviceSettings->Release(); _mDeviceSettings = nullptr;` (main object last) |

All nine pointers sit behind **one** connection (`mConnectionId`), so this one handler covers all of them.

**5. The advisor's fix would be risky.** `INTERFACE_AGGREGATE` and the release sequence expect plain pointers; wrapping them in a smart type would change reference counting.

**In short:**
- The prompt's rule_73 sweep line (`Prompts/thunder-plugin-review.prompt.md:138` in ThunderTools master `05a5699`) says: *"list all member variables that are raw `I*` pointers to another plugin's interface … each should use `PluginSmartInterfaceType`"*.
- The advisor saw nine raw `Exchange::I…*` members, the kind normally used between plugins, and concluded "another plugin" from how they **look**.
- It did not check **how** they are obtained (`Root<>()` with a class name, then `QueryInterface` on that object). Neither the rule nor the sweep tells it to, or says that such pointers are out of scope.

### Suggested fix

- **rule_73 YAML** (`review_question`): the same exception as [FP-03](#fp-03), widened to cover `QueryInterface` on a `Root<>()` object:
  > Exception: proxies obtained with `service->Root<>()` to the plugin's **own** implementation, **and interfaces obtained from such a proxy with `QueryInterface`**, are out of scope: they have no callsign and their lifetime is handled by the `RPC::IRemoteConnection::INotification` observer and `Deinitialize()`. rule_73 applies only to interfaces of **other plugins** obtained by callsign.
- **Prompt sweep line** (`Prompts/thunder-plugin-review.prompt.md:138`): as in [FP-03](#fp-03), plus "and interfaces obtained from them with `QueryInterface`" in the "Do NOT list" part.
- **Expected after fix:** rule_73 PASS for DeviceSettings and AVInput. A raw member holding another plugin's interface obtained by callsign is still flagged.

---

<a id="fp-07"></a>
## FP-07 · rule_39 `#pragma once` · DeviceSettings (DeviceSettingsLogger.h)

**New type of false positive: the rule and prompt are clear, but the model mis-observed the file. `#pragma once` is on line 1, and has been in every version of the file. Better rule wording alone cannot fully prevent this; the fix is to make the model quote what it saw.**

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-devicesettings`, branch `develop` @ `62606e3` (2026-12-09) |
| **File / line** | `plugin/DeviceSettingsLogger.h:1` |
| **Source report** | Issue 18, source report line 55 · validation report `entservices-devicesettings_validation_2026-11-18.html#issue-18` |
| **Advisor claim** | 💡 **SUGGESTION**: "DeviceSettingsLogger.h is the only header in the inventory without #pragma once; it begins with macro definitions." |
| **Validation report said** | FALSE POSITIVE: line 1 is `#pragma once`; all 43 headers in `plugin/` carry it, including this one. Actual severity: informational |
| **Verdict** | ❌ **False positive**; the validation is correct |
| **Root cause** | Model **mis-observation** (hallucination-type error), not a rule-wording problem |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_39"
    name: "#pragma once"
    severity: "suggestion"
    category: "conventions"
    review_question: "Using semantic reasoning over all header files in the plugin, does every header file use #pragma once as its include guard?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

### Why the advisor got it wrong

**Report:** [entservices-devicesettings validation report (2026-11-18), Issue 18](http://10.6.57.74:8765/Results/entservices-devicesettings_validation_2026-11-18.html#issue-18)

**The file the advisor flagged:**

```cpp
// plugin/DeviceSettingsLogger.h (develop @ 62606e3)
1  #pragma once                 ← present on line 1
2
3  #include <cstdio>
4  #include <sys/syscall.h>
5  #include <unistd.h>
6
7  #define DSLOG_INFO(fmt, ...) do { fprintf(stderr, "[DSMGR] [%d] INFO ...
8  #define DSLOG_WARN(fmt, ...) ...
9  #define DSLOG_ERR(fmt, ...)  ...
```

**1. The claim is simply untrue, in every version of the file.** The file has 4 versions in git; **all** start with `#pragma once` on line 1:

| Commit | Date | Line 1 |
|---|---|---|
| `4cbf285` | 2026-09-11 | `#pragma once` |
| `ddd7fca` | 2026-11-19 | `#pragma once` |
| `59ab0c4` | 2026-12-01 | `#pragma once` |
| `37be912` | 2026-12-09 | `#pragma once` |

All 43 headers under `plugin/` have `#pragma once`, so "the only header … without `#pragma once`" does not exist. The validation report quotes a slightly different version (a `UtilsLogging.h` include at line 7, macros at 9–11), but line 1 is `#pragma once` there too.

**2. The header looks different from the others.** The other headers start with a ~20-line Apache license comment and have `#pragma once` after it (e.g. `DeviceSettings.h:20`). This one has **no license block**, so `#pragma once` is on line 1. A model expecting it "after the license" can miss it.

**3. `#define` lines near the top.** The prompt's rule_39 sweep line (`Prompts/thunder-plugin-review.prompt.md:131` in ThunderTools master `05a5699`) says: *"check every `.h` file — flag any that use `#ifndef`/`#define`/`#endif` guard instead of `#pragma once`"*. This file has three `#define` macros at lines 7–9. The claim "it begins with macro definitions" shows the model noticed them and mistook the file for one with a `#define` include guard.

**4. Large inventory.** DeviceSettings has 43 headers; the prompt makes the model read all files and then summarise. "The **only** header … without `#pragma once`" is an inventory-summary error about a single file.

**5. A real issue in the same file (separate finding).** The file has **no Apache 2.0 copyright header** at all, which is a ⚠️ **rule_40** finding. This is also why it looks different from the other headers.

**In short:** the rule and the sweep line are clear, and the file passes them. The advisor mis-read an unusual header (no license block, `#define` macros near the top) and reported something that is not in the file.

### Suggested fix

- **rule_39 sweep line** (`Prompts/thunder-plugin-review.prompt.md:131`), add:
  > `#pragma once` may be on line 1 (files without a license block). `#define` macros are not include guards: only `#ifndef X` + `#define X` + `#endif` wrapping the whole file counts as a guard.
- **rule_39 `evidence_requirement`:** the citation must **quote the first non-comment line** of the header. This forces the model to look at the file, and makes a wrong claim obvious in the report.
- **Expected after fix:** rule_39 PASS for `DeviceSettingsLogger.h`; rule_40 still FAIL (missing license).

---

<a id="fp-08"></a>
## FP-08 · rule_62 Deinitialize Pointer Safety · PlayerInfo

**Same as [FP-02](#fp-02) (AudioOutput): Thunder's `Unregister()` waits for a running `Deactivated()` and blocks new ones, so releasing `_service` afterwards is safe. Even clearer here: PlayerInfo unregisters FIRST (the recommended pattern) and was still flagged, showing the cause is rule_62's missing framework knowledge, not the code's order.**

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-playerinfo`, branch `develop` @ `9b9c98e` (2026-12-09) |
| **File / lines** | `plugin/PlayerInfo.cpp`: `Deinitialize()` 142–185 (Unregister 146, release/null 180–184), `Deactivated()` 332–339 |
| **Framework checked** | `rdkcentral/Thunder` master @ `7456f45`: `Source/com/Communicator.h`, `Source/plugins/IShell.h` (see [FP-02](#fp-02)) |
| **Source report** | Issue 10 · `entservices-playerinfo_2026-11-11.html:140` · validation report `entservices-playerinfo_validation_2026-11-23.html#issue-10` |
| **Advisor claim** | **VIOLATION**: "Nothing guarantees an in-flight Deactivated finishes before `_service` is released and nulled; it could still submit a job." |
| **Validation report said** | FALSE POSITIVE (actual severity: INFORMATIONAL): "The guarantee exists: Deinitialize unregisters the observer first … Unregister waits for an in-flight callback and no new one can start." |
| **Verdict** | ❌ **False positive**; the validation is correct |
| **Root cause** | As FP-02: the guarantee is in Thunder's code; rule_62 part (2) does not state that `IShell::Unregister()` provides it |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_62"
    name: "Deinitialize Pointer Safety"
    severity: "violation"
    category: "lifecycle_integrity"
    review_question: "Using semantic reasoning over Deinitialize() and all background tasks: (1) Is every pointer member explicitly set to nullptr in Deinitialize() after being released, so a double-Deinitialize cannot cause a double-release? (2) Is there a guarantee that no worker thread, background job, or async callback can access framework pointers (IShell*, service pointers, notification interfaces) after Deinitialize() has completed and nulled them?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

### Why the advisor got it wrong

**Report:** [entservices-playerinfo validation report (2026-11-23), Issue 10](http://10.6.57.74:8765/Reports/plugin/entservices-playerinfo_validation_2026-11-23.html#issue-10)

**The code the advisor flagged:**

```cpp
// Deinitialize()
146  _service->Unregister(&_notification);        // FIRST cleanup step
     … _audioCodecs / _videoCodecs / _dolbyOut released and set to nullptr (151–164)
     connection = _service->RemoteConnection(_connectionId);
     _player->Release();  _player = nullptr;
     connection->Terminate();  connection->Release();
180  _service->Release();
181  _service = nullptr;
184  _connectionId = 0;

// Deactivated(): called by Thunder when the implementation's process dies
336  if (_connectionId == connection->Id()) {
337      ASSERT(_service != nullptr);
338      Core::IWorkerPool::Instance().Submit(PluginHost::IShell::Job::Create(_service, PluginHost::IShell::DEACTIVATED, PluginHost::IShell::FAILURE));
     }
```

The advisor's concern: `Deactivated()` runs on a different thread from `Deinitialize()`, so it could still be at lines 337–338 while `Deinitialize()` releases and nulls `_service` at 180–181. It found no lock in the plugin and applied rule_62 part (2).

**1. Thunder already guarantees this cannot happen.**
1. Thunder calls `Deactivated()` while holding `_adminLock` (`Communicator.h`, `Closed()`).
2. `_service->Unregister(&_notification)` (146) needs the same lock. If `Deactivated()` is running, `Unregister` waits for it; after `Unregister` returns, Thunder never calls `Deactivated()` again.
3. So by line 180 no `Deactivated()` can be running or start.
4. The job submitted at line 338 holds its own reference to the shell (`IShell::Job` calls `AddRef()`), so it stays valid after line 180.

The full mechanism, the two threads and timelines are in [FP-02](#fp-02).

**2. PlayerInfo is written the recommended way and was still flagged.**

| | AudioOutput ([FP-02](#fp-02)) | PlayerInfo (this entry) |
|---|---|---|
| Position of `_service->Unregister` | Line 121, near the end | Line 146, **first** cleanup step |
| Follows the recommended Thunder pattern (rule_53) | No | **Yes** |
| `_connectionId = 0` | Before `Unregister`: data race with `Deactivated()` | At the end (184), **after** `Unregister`: no race |
| Advisor verdict | rule_62 VIOLATION | rule_62 VIOLATION |

rule_62 flags **any** plugin whose `Deactivated()` uses `_service`, whatever the teardown order. The cause is the rule's missing framework knowledge, not the code.

**3. Against rule_62, both parts pass.**

| Part | PlayerInfo | Result |
|---|---|---|
| (1) Released pointers set to `nullptr` | `_audioCodecs`, `_videoCodecs`, `_dolbyOut`, `_player`, `_service` | ✅ PASS |
| (2) No callback uses framework pointers after teardown | `Unregister` first + framework lock + job holds its own reference | ✅ PASS |

**4. The advisor's fix would be harmful.** Adding a plugin lock around `Deactivated()` and teardown adds a second lock taken in the opposite order to Thunder's `_adminLock`, which risks a **deadlock**. The validation report says the same: "adding locking in the callback/teardown path risks deadlock with the framework's lock for no benefit".

**5. A separate finding (not this one).** The validation report refers to **Issue 2**: a second `Deinitialize()` call would run `_service->Unregister(...)` on a `nullptr` `_service`. That is a different defect and does not make this rule_62 finding valid.

**In short:** the synchronisation is in **Thunder**, not in the plugin. The advisor reads only the plugin's files, saw no lock there and concluded there was none; rule_62 part (2) asks for a "guarantee" but does not say that `IShell::Unregister()` already provides one.

### Suggested fix

- **rule_62 part (2)**: same as [FP-02](#fp-02), add:
  > `IShell::Unregister()` for `RPC::IRemoteConnection::INotification` / `IPlugin::INotification` waits for a running callback and prevents new ones (framework lock). Releasing or nulling a pointer **after** that `Unregister()` is safe and needs no extra plugin lock. Do not flag this pattern.
- **No code change** is needed in PlayerInfo for this finding.
- **Expected after fix:** rule_62 PASS for PlayerInfo and AudioOutput. A plugin whose background thread uses `_service` and is not stopped before `Release()` is still reported.

---

<a id="fp-09"></a>
## FP-09 · rule_64 ASSERT Only for Programmer Invariants · PlayerInfo

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-playerinfo`, branch `develop` @ `9b9c98e` (2026-12-09) |
| **File / line** | `plugin/PlayerInfo.cpp:337` (in `Deactivated()`, 332–339) |
| **Source report** | Issue 15 · `entservices-playerinfo_2026-11-11.html:162` · validation report `entservices-playerinfo_validation_2026-11-23.html#issue-15` |
| **Advisor claim** | **WARNING**: "An in-flight Deactivated can overlap Deinitialize, so `_service == nullptr` is possible and the assert is inappropriate." Fix: synchronise teardown and use a runtime null check |
| **Verdict** | ❌ **False positive** (actual severity: informational); the validation is correct |
| **Root cause** | rule_64's "can **legitimately** occur at runtime" needs the framework's guarantees, which are not in the plugin's files; the advisor assumed a callback/teardown overlap that Thunder prevents |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_64"
    name: "ASSERT Only for Programmer Invariants"
    severity: "warning"
    category: "code_quality_security"
    review_question: "Using semantic reasoning over all ASSERT usages, is ASSERT used only for conditions that represent programmer errors (invariants that should never be false in correct code) and never for conditions that can legitimately occur at runtime (user input errors, network failures, missing configuration)?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

### Why the advisor got it wrong

**Report:** [entservices-playerinfo validation report (2026-11-23), Issue 15](http://10.6.57.74:8765/Reports/plugin/entservices-playerinfo_validation_2026-11-23.html#issue-15)

**The code the advisor flagged:**

```cpp
// Initialize()
63   _service = service;
64   _service->AddRef();
67   _service->Register(&_notification);          // observer registered AFTER _service is set

// Deinitialize()
146  _service->Unregister(&_notification);        // observer removed FIRST
181  _service = nullptr;                          // cleared only AFTER Unregister

// Deactivated()
336  if (_connectionId == connection->Id()) {
337      ASSERT(_service != nullptr);
338      Core::IWorkerPool::Instance().Submit(PluginHost::IShell::Job::Create(_service, …));
     }
```

The advisor's concern: `Deactivated()` could overlap `Deinitialize()`, so `_service` could be `nullptr` at line 337, which would make it a runtime condition that `ASSERT` must not be used for.

**1. `_service != nullptr` is a true invariant inside `Deactivated()`.**
- `Deactivated()` can only be called while the observer is registered: between line 67 and line 146.
- `_service` is set at line 63, **before** the observer is registered, and cleared at line 181, **after** it is unregistered.
- Thunder dispatches `Deactivated()` under `_adminLock`, and `Unregister()` takes the same lock. So `Unregister()` waits for a running `Deactivated()`, and no new one can start afterwards (mechanism: [FP-02](#fp-02), [FP-08](#fp-08)).

So inside `Deactivated()` `_service` is always valid. A `nullptr` there would mean a framework or programmer bug, which is the definition of an invariant, and `ASSERT` is the right tool for it.

**2. Thunder's own plugins use the same line in the same place.** `ThunderNanoServicesRDK/DeviceInfo/DeviceInfo.cpp:506` and `DeviceIdentification/DeviceIdentification.cpp:213` both have `ASSERT(_service != nullptr);` inside `Deactivated()`.

**3. The suggested fix would not help.**

| Suggested change | Effect |
|---|---|
| "Synchronize callback teardown" | Already done by Thunder's lock; an extra plugin lock risks a deadlock |
| Replace `ASSERT` with `if (_service != nullptr)` | Unnecessary; it would hide a real framework bug instead of catching it in debug builds |

**In short:**
- rule_64's test, "can **legitimately** occur at runtime", is subjective. Whether `_service` can be `nullptr` in a callback depends on Thunder's register/unregister guarantees, which are not in the plugin's files.
- Without them, the advisor assumed a callback can overlap teardown and treated the invariant as a runtime condition.
- The overlap it assumed is the same one wrongly reported under rule_62 in [FP-08](#fp-08), for the same code.

### Suggested fix

- **rule_64 YAML** (`review_question`), add:
  > A pointer that the plugin sets **before** registering an observer and clears only **after** `Unregister()` of that observer is a programmer invariant inside the observer's callbacks (e.g. `ASSERT(_service != nullptr)` in `Deactivated()`): do not flag it. Flag `ASSERT` on values from outside the plugin's control: input, configuration, I/O results, return codes of other components.
- **No code change** is needed in PlayerInfo.
- **Expected after fix:** rule_64 PASS for PlayerInfo and for ThunderNanoServicesRDK DeviceInfo / DeviceIdentification. An `ASSERT` on a configuration value, e.g. `ASSERT(config.Value() != "")`, is still reported.

---

<a id="fp-10"></a>
## FP-10 · rule_80 Use ProxyType for COM Interface Parameters · PersistentStore

**First real case of a problem predicted in `PQA-Rule-Consistency-Review.md` (rule_80 "may contradict Thunder's convention"). rule_80, read literally, flags Thunder's standard COM-RPC way of returning interfaces (`IFoo*&` + `/* @out */`), so it can hit every plugin that implements such an interface.**

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-persistentstore`, branch `develop` @ `12f58c6` (2026-12-09) |
| **File / lines** | `plugin/PersistentStoreImplementation.h:182-199` |
| **Interface checked** | `rdkcentral/ThunderInterfaces` `interfaces/IStore2.h:77-79` (`Exchange::IStoreInspector`) |
| **Source report** | Issue 15, source report line 273 · validation report `entservices-persistentstore_validation_2026-11-23.html#issue-15` |
| **Advisor claim** | 💡 **SUGGESTION** (downgraded from WARNING): "GetKeys, GetNamespaces and GetStorageSizes return iterators through raw interface pointer out-parameters." |
| **Verdict** | ❌ **False positive** (actual severity: informational); the validation is correct |
| **Root cause** | rule_80's wording contradicts Thunder's COM-RPC convention and does not exclude `override`s of published `Exchange::` interfaces |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_80"
    name: "Use ProxyType for COM Interface Parameters"
    severity: "warning"
    category: "com_safety"
    review_question: "Using semantic reasoning over all COM interface method signatures and implementations, when a method returns or accepts a COM interface pointer as an out-parameter, is Core::ProxyType<T> used to ensure reference-counted lifetime management? Returning a bare COM interface pointer from a method without ProxyType is a memory safety hazard — the caller may not know whether to AddRef or whether the pointer's lifetime is already managed."
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

### Why the advisor got it wrong

**Report:** [entservices-persistentstore validation report (2026-11-23), Issue 15](http://10.6.57.74:8765/Reports/plugin/entservices-persistentstore_validation_2026-11-23.html#issue-15)

**The code the advisor flagged:**

```cpp
// plugin/PersistentStoreImplementation.h
182  uint32_t GetKeys(const IStoreInspector::ScopeType, const string& ns, RPC::IStringIterator*& keys) override
189  uint32_t GetNamespaces(const IStoreInspector::ScopeType, RPC::IStringIterator*& namespaces) override
196  uint32_t GetStorageSizes(const IStoreInspector::ScopeType, INamespaceSizeIterator*& storageList) override
```

The advisor read these raw `IFoo*&` out-parameters as the "bare COM interface pointer" hazard rule_80 describes, and suggested `Core::ProxyType<T>`.

**1. The interface fixes the signatures.** They are `override`s of `Exchange::IStoreInspector`, declared in ThunderInterfaces (`interfaces/IStore2.h:77-79`):

```cpp
virtual uint32_t GetKeys(const ScopeType scope, const string& ns, IStringIterator*& keys /* @out */) = 0;
virtual uint32_t GetNamespaces(const ScopeType scope, IStringIterator*& namespaces /* @out */) = 0;
virtual uint32_t GetStorageSizes(const ScopeType scope, INamespaceSizeIterator*& storageList /* @out */) = 0;
```

The plugin must use exactly these signatures; a `Core::ProxyType<…>` parameter would not compile as an `override`.

**2. This is Thunder's standard convention.** COM-RPC interfaces never use `Core::ProxyType<T>` in method signatures; the ProxyStubGenerator builds the remote-call code from raw `IFoo*&` parameters marked `/* @out */`. The convention defines who owns the reference:

| Side | Responsibility |
|---|---|
| Callee | Returns the interface **already AddRef'd** |
| Caller | Owns that reference and must `Release()` it |

So the hazard rule_80 describes ("the caller may not know whether to AddRef") does not exist here: `@out` defines it.

**3. The callers follow the convention.** `plugin/PersistentStoreJsonRpc.cpp:118-135`:

```cpp
RPC::IStringIterator* it;
auto result = _storeInspector->GetKeys(scope, ns, it);
if (result == Core::ERROR_NONE) {
    while (it->Next(element) == true) { response.Keys.Add() = element; }
    it->Release();                    // caller releases its reference
}
```

All four call sites release the iterator (lines 130, 148, 168, 189): no leak, no unclear ownership.

**4. The advisor's fix would break things.** Changing the signatures means changing the public interface in ThunderInterfaces: the generated proxy/stub code and every `IStoreInspector` client would break (the validation's "high regression risk").

**In short:**
- rule_80 calls "returning a bare COM interface pointer as an out-parameter" a hazard, but that is how **every** Thunder COM-RPC interface returns interfaces. Applied literally, the rule flags correct code.
- It does not separate methods the plugin designs itself from `override`s of a published `Exchange::` / `RPC::` interface, where the plugin has no choice.
- The advisor downgraded its own finding (WARNING → SUGGESTION), a sign it sensed the conflict, but the prompt's "Downgrade ≠ Discard" still made it report it.

### Suggested fix

- **rule_80 YAML** (`review_question`), reword to match Thunder:
  > Interface pointers returned through COM-RPC interfaces use raw `IFoo*&` out-parameters marked `/* @out */`: the callee returns an AddRef'd reference and the caller must `Release()` it. Do **not** report `override`s of `Exchange::` / `RPC::` interface methods. Instead check that **callers** `Release()` every interface they receive (on every path), and that implementations **AddRef** what they hand out. `Core::ProxyType<T>` applies to Thunder-internal objects (e.g. `Core::ProxyType<Web::Response>`), not to COM-RPC interface parameters.
- **No code change** is needed in PersistentStore.
- **Expected after fix:** rule_80 PASS for PersistentStore. A caller that receives an `@out` iterator and never `Release()`s it is still reported (as a leak).

---

<a id="fp-11"></a>
## FP-11 · rule_69 INTERFACE_MAP Mandatory · XCast

**New type of false positive: right check, wrong class. The check itself is valid, but rule_69 applied it to the out-of-process implementation instead of the plugin class that serves JSON-RPC.**

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-xcast`, branch `develop` @ `4d05a1f` (2026-12-09) |
| **File / lines** | `XCast/XCastImplementation.h:305-308` (report: 325-328; the file has changed since the report) |
| **Interface checked** | `rdkcentral/entservices-apis` `main`, `apis/XCast/IXCast.h:29` (`/* @json 1.0.0 @text:keep */`) |
| **Source report** | Issue 14 · `entservices-xcast_2026-11-10.html:52` · validation report `entservices-xcast_validation_2026-11-23.html#issue-14` |
| **Advisor claim** | **VIOLATION**: "JSON-tagged IXCast lacks IDispatch in the implementation map, so JSON-RPC dispatch cannot be queried there." |
| **Verdict** | ❌ **False positive** (actual severity: informational); the validation is correct |
| **Root cause** | rule_69 applies "JSON interface → dispatcher in the map" to every class that implements a `@json` interface, including the out-of-process implementation, instead of only the class that derives from `PluginHost::JSONRPC`. It also says "IDispatch" where Thunder's JSON-RPC interface is `PluginHost::IDispatcher` |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_69"
    name: "INTERFACE_MAP Mandatory"
    severity: "violation"
    category: "conventions"
    review_question: "Using semantic reasoning over the plugin class declaration, does every class that implements COM interfaces have a proper INTERFACE_MAP (BEGIN_INTERFACE_MAP / END_INTERFACE_MAP), and if the class implements a JSON-RPC interface, is IDispatch listed in the interface map?"
    review_method: "Read the full relevant code context (control flow, ownership, lifecycle, and threading where applicable) before deciding PASS/FAIL/SUGGEST. Do not use pattern-only checks."
    evidence_requirement: "Provide exact [File:line] citation for any failure."
```

### Why the advisor got it wrong

**Report:** [entservices-xcast validation report (2026-11-23), Issue 14](http://10.6.57.74:8765/Reports/plugin/entservices-xcast_validation_2026-11-23.html#issue-14)

**The code the advisor flagged:**

```cpp
// XCast/XCastImplementation.h
62   class XCastImplementation : public Exchange::IXCast, public Exchange::IConfiguration, public XCastNotifier
305  BEGIN_INTERFACE_MAP(XCastImplementation)
306  INTERFACE_ENTRY(Exchange::IXCast)
307  INTERFACE_ENTRY(Exchange::IConfiguration)
308  END_INTERFACE_MAP
```

The advisor saw that `IXCast` is a `@json` interface and that this map has no dispatcher entry, and reported it as a missing JSON-RPC entry.

**1. XCast has two classes, and the dispatcher is in the right one.**

| Class | Job | Interface map |
|---|---|---|
| `XCast` (plugin, `XCast/XCast.h:47`) | Loaded by Thunder; **serves JSON-RPC** | `XCast.h:133-137`, includes `PluginHost::IDispatcher` |
| `XCastImplementation` (`XCast/XCastImplementation.h:62`) | Does the XCast work, out-of-process, reached through COM-RPC | `XCastImplementation.h:305-308`, `IXCast` + `IConfiguration` |

```cpp
// XCast/XCast.h
47   class XCast : public PluginHost::IPlugin, public PluginHost::JSONRPC
133  BEGIN_INTERFACE_MAP(XCast)
134  INTERFACE_ENTRY(PluginHost::IPlugin)
135  INTERFACE_ENTRY(PluginHost::IDispatcher)          // JSON-RPC dispatcher is here
136  INTERFACE_AGGREGATE(Exchange::IXCast, _xcast)
137  END_INTERFACE_MAP

// XCast/XCast.cpp
76   _xcast = _service->Root<Exchange::IXCast>(_connectionId, 5000, _T("XCastImplementation"));
94   Exchange::JXCast::Register(*this, _xcast);       // JSON methods registered on the plugin,
                                                      // forwarding to the implementation
```

Thunder: `class EXTERNAL JSONRPC : public IDispatcher` (`Source/common/JSONRPC.h:55`), so `XCast` gets `IDispatcher` from its `PluginHost::JSONRPC` base and lists it in its map.

**2. JSON-RPC never reaches the implementation.**

```
client ──JSON-RPC──► Thunder ──► XCast (plugin)          IDispatcher in THIS map ✔
                                  │  JXCast handlers
                                  ▼  COM-RPC
                                 XCastImplementation      needs only IXCast + IConfiguration
```

- Thunder asks the **plugin** (`XCast`) for `IDispatcher`, and it is there. `XCastImplementation` never receives JSON, so nobody asks it for a dispatcher.
- `@json` on `IXCast` means a JSON-RPC wrapper (`JXCast`) is generated for the interface. That wrapper is registered on the plugin class (`XCast.cpp:94`), not on the implementation.

**3. The advisor's fix would not even compile.** `XCastImplementation` does not derive from `PluginHost::JSONRPC`, so it has no `IDispatcher` to list. Making it work would add a second, unneeded JSON-RPC entry point on the out-of-process object (the validation's regression risk).

**4. "IDispatch" in the rule is the wrong name.** In Thunder, `Core::IDispatch` (`Source/core/IAction.h:41`) is a job / work-item interface, unrelated to JSON-RPC. The JSON-RPC interface is `PluginHost::IDispatcher`.

**In short:** rule_69 does not separate "implements a `@json` interface" from "serves JSON-RPC for it". In the common split of plugin class + `Root<>()` implementation, these are two different classes. The check is right; the advisor applied it to the wrong class.

### Suggested fix

- **rule_69 YAML** (`review_question`), reword the JSON-RPC part:
  > If a class derives from `PluginHost::JSONRPC`, its interface map must contain `INTERFACE_ENTRY(PluginHost::IDispatcher)`. Do not require it for implementation classes reached through `Root<>()` / COM-RPC, even when they implement a `@json` interface: they need entries only for the COM interfaces they implement.
- **Use the right name:** replace "IDispatch" with `PluginHost::IDispatcher` throughout rule_69.
- **No code change** is needed in XCast.
- **Expected after fix:** rule_69 PASS for XCast. A plugin class that derives from `PluginHost::JSONRPC` but has no `IDispatcher` in its map, or a class implementing COM interfaces with no `BEGIN_INTERFACE_MAP`, is still reported.

---

<a id="fp-12"></a>
## FP-12 · rule_14 Special Members Deleted (Main Class) · UserSettings

**Same type as [FP-05](#fp-05): the advisor followed the rule exactly; the rule itself asks for something C++ already guarantees. The validator is right that there is no defect.**

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-usersettings`, branch `develop` @ `c6b822f` (2026-12-09) |
| **File / lines** | `plugin/UserSettings.h:196-197` (class `UserSettings`, line 37) |
| **Source report** | Issue 9 · validation report `entservices-usersettings_validation_2026-11-16.html#issue-9` |
| **Advisor claim** | **WARNING**: "Copy operations are deleted but move operations are not explicitly deleted." |
| **Validation report said** | FALSE POSITIVE (actual severity: INFORMATIONAL): "User-declared deleted copy operations suppress implicit move generation." No fix warranted |
| **Verdict** | ⚠️ **Rule-design issue**: no defect in the code (the validator is right), but the advisor **followed rule_14 exactly**, which requires all 4 members to be written out |
| **Root cause** | rule_14 step 5 reports a WARNING if any of the 4 special members is not written out, even though deleting the copy operations already makes the class non-movable in C++ |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

```yaml
  - rule_id: "rule_14"
    name: "Special Members Deleted (Main Class)"
    severity: "warning"
    phase: "class_registration"

    extraction:
      target: "The main plugin class declaration (the class implementing PluginHost::IPlugin)"
      method: "Read the main plugin class declaration in the plugin header file and check for deleted special members"
      code_block: "The special member declarations (constructors, assignment operators) in the main class"

    bounded_query:
      question: "Are all 4 special members deleted in the MAIN plugin class — copy constructor, copy assignment operator, move constructor, and move assignment operator?"
      expected_answer: "Yes"

    verification_logic:
      - "1. Read the plugin header file and identify the main plugin class (the one inheriting PluginHost::IPlugin)"
      - "2. Internal helper classes (Notification, Sink, Config, JobWorker, etc.) are explicitly excluded"
      - "3. Check that the main class has: PluginName(const PluginName&) = delete; PluginName& operator=(const PluginName&) = delete; PluginName(PluginName&&) = delete; PluginName& operator=(PluginName&&) = delete;"
      - "4. If all 4 are present and deleted → PASS"
      - "5. If any of the 4 are missing → WARNING"

    conditional: false
    skip_condition: null

    violation_pattern: "One or more of the 4 special members are not explicitly deleted in the main plugin class"

    fix_template: |
      // WRONG: (one or more missing)
      class Dictionary : public PluginHost::IPlugin {
      public:
          Dictionary() = default;
          Dictionary(const Dictionary&) = delete;
          // Missing: move ctor, copy assign, move assign

      // Correct:
      class Dictionary : public PluginHost::IPlugin {
      public:
          Dictionary() = default;
          Dictionary(const Dictionary&) = delete;
          Dictionary& operator=(const Dictionary&) = delete;
          Dictionary(Dictionary&&) = delete;
          Dictionary& operator=(Dictionary&&) = delete;

    citation:
      line_format: "[PluginName.h:LINE] Not all 4 special members deleted in main plugin class"
      rule: "thunder-plugin-rules.yaml / rule_14"
```

### Why the advisor got it wrong

**Report:** [entservices-usersettings validation report (2026-11-16), Issue 9](http://10.6.57.74:8765/Results/entservices-usersettings_validation_2026-11-16.html#issue-9)

**The code the advisor flagged:**

```cpp
// plugin/UserSettings.h
37   class UserSettings: public PluginHost::IPlugin, public PluginHost::JSONRPC
     ...
194  public:
195      // We do not allow this plugin to be copied !!
196      UserSettings(const UserSettings&) = delete;
197      UserSettings& operator=(const UserSettings&) = delete;
     // no move constructor or move assignment declared
```

**1. The advisor did exactly what rule_14 says.**

| Step | Check | UserSettings | Result |
|---|---|---|---|
| 3 | All 4 written out: copy ctor, copy assign, move ctor, move assign? | Copy ctor ✅, copy assign ✅, move ctor ❌, move assign ❌ | Not all 4 |
| 5 | "If any of the 4 are missing → WARNING" | 2 missing | ⚠️ WARNING |

So by the rule's own wording the finding is correct.

**2. But the code has no defect: the class already cannot be moved.** In C++, declaring a copy constructor or copy assignment (and `= delete` counts as declaring it) stops the compiler from generating a move constructor and move assignment. A move request then falls back to the copy operation, which is deleted, so it fails to compile:

| Operation on `UserSettings` | Today (copy deleted only) | With all 4 deleted |
|---|---|---|
| Copy | ❌ compile error | ❌ compile error |
| Move | ❌ compile error | ❌ compile error |

The two extra lines rule_14 asks for change nothing about how the class behaves. This is what the validator means by "suppress implicit move generation".

**3. Thunder's own code mostly deletes only the copy operations.** In ThunderNanoServices (master), 153 header files delete a copy constructor, but only 32 also delete a move constructor. Writing out all 4 is a **style preference**, not a safety requirement.

**In short:** the code is correct, and the advisor is also correct *according to rule_14*. The problem is the rule: it raises a WARNING for missing lines that have no effect, so it flags safe code.

### Suggested fix

Make rule_14 match what C++ actually requires. Choose one:

| Option | New rule_14 | Effect on UserSettings |
|---|---|---|
| **A: copy is enough** (matches the validator) | "PASS if the copy constructor and copy assignment are deleted (this also prevents moving). Report a WARNING only if a copy operation is **not** deleted, or if a move operation is declared **non-deleted**." | No finding |
| **B: keep the style, lower the level** | Keep "all 4 written out", but report a missing move pair as a 💡 **SUGGESTION** (style), not a WARNING | 💡 Suggestion only |

- **No code change** is needed in UserSettings.
- **Expected after fix (option A):** rule_14 PASS for UserSettings. A main plugin class with no deleted copy operations, or one that declares `UserSettings(UserSettings&&) = default;`, is still reported.

---

<a id="fp-13"></a>
## FP-13 · rule_04 VARIABLE_IS_NOT_USED Accuracy · UserSettings

| | |
|---|---|
| **Repo** | `rdkcentral/entservices-usersettings`, branch `develop` @ `c6b822f` (2026-12-09) |
| **File / lines** | `plugin/UserSettings.cpp:156` (annotation), `:163` (`ASSERT`) |
| **Framework checked** | `rdkcentral/Thunder` master @ `7456f45`: `Source/core/Portability.h:612` (`VARIABLE_IS_NOT_USED`), `Source/core/Trace.h:161-288` (`ASSERT`) |
| **Source report** | Issue 1 · validation report `entservices-usersettings_validation_2026-11-16.html#issue-1` |
| **Advisor claim** | **VIOLATION**: "The release result is annotated unused but checked immediately by ASSERT." |
| **Validation report said** | FALSE POSITIVE (actual severity: INFORMATIONAL): "`result` is used by ASSERT, so the unused annotation does not cause the reported defect." |
| **Verdict** | ❌ **False positive**; the annotation is not only harmless but **needed** |
| **Root cause** | The advisor did not know that `ASSERT` compiles to nothing in normal builds, so `result` really is unused there. rule_04 is also written for **parameters**, not local variables |

### The rule (`rules/thunder-plugin-rules.yaml`, ThunderTools master `05a5699`)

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

### Why the advisor got it wrong

**Report:** [entservices-usersettings validation report (2026-11-16), Issue 1](http://10.6.57.74:8765/Results/entservices-usersettings_validation_2026-11-16.html#issue-1)

**The code the advisor flagged:**

```cpp
// plugin/UserSettings.cpp
156  VARIABLE_IS_NOT_USED uint32_t result = _userSetting->Release();
157
158  _userSetting = nullptr;
159
160  // It should have been the last reference we are releasing,
161  // so it should endup in a DESTRUCTION_SUCCEEDED, if not we
162  // are leaking...
163  ASSERT(result == Core::ERROR_DESTRUCTION_SUCCEEDED);
```

The advisor saw `result` marked "not used" and then used in the `ASSERT` at line 163, and concluded the annotation is wrong.

**1. In normal builds `ASSERT` disappears, so `result` really is unused.** Thunder's `ASSERT` (`Source/core/Trace.h`) depends on the build type:

| Build | `ASSERT(result == …)` becomes | Is `result` used? |
|---|---|---|
| Debug (`__DEBUG__`) | A real check that aborts on failure | Yes |
| Production (`_THUNDER_PRODUCTION`) | A real check that only logs | Yes |
| Neither (normal release build) | **Nothing** (`#define ASSERT(x)`, `Trace.h:288`) | **No** |

In the third case `result` is assigned and never read, so the compiler warns "unused variable", and with `-Werror` the build fails. `VARIABLE_IS_NOT_USED` is what prevents that.

**2. `VARIABLE_IS_NOT_USED` means "may be unused", not "is never used".** It is defined as `__attribute__((unused))` (`Source/core/Portability.h:612`). That attribute only tells the compiler not to warn if the variable ends up unused; it is fine for the variable to be used in some builds. So marking `result` this way is exactly right.

**3. This is Thunder's own standard pattern.** ThunderNanoServicesRDK writes the same line before the same kind of `ASSERT`:
- `DeviceInfo/DeviceInfo.cpp:122`: `VARIABLE_IS_NOT_USED uint32_t result = _deviceInfo->Release();`
- `DisplayInfo/DisplayInfo.cpp:127`: `VARIABLE_IS_NOT_USED uint32_t result = _connectionProperties->Release();`
- `DeviceIdentification/DeviceIdentification.cpp:115`: `VARIABLE_IS_NOT_USED uint32_t result = _identifier->Release();`

**4. rule_04 is about parameters, not local variables.** Its question, steps and violation pattern all talk about **parameters** "annotated … in the function body" and about the signature. `result` is a local variable, which the rule was not written for.

**5. A correction to the validation report.** The report calls removing the annotation "optional cleanup". It is not: without it, normal release builds warn about an unused `result` (and fail with `-Werror`). The annotation should stay.

**In short:** the advisor treated `ASSERT` as ordinary code that always runs. In Thunder it is removed in normal builds, which is exactly why `VARIABLE_IS_NOT_USED` is on `result`.

### Suggested fix

- **rule_04 YAML**, add to `verification_logic`:
  > A local variable that is read **only** inside `ASSERT(...)` / `ASSERT_VERBOSE(...)` is correctly marked `VARIABLE_IS_NOT_USED`: `ASSERT` compiles to nothing unless `__DEBUG__` or `_THUNDER_PRODUCTION` is defined, so the variable is unused in those builds. Do not flag it. `VARIABLE_IS_NOT_USED` (`__attribute__((unused))`) means "may be unused", not "never used".
- **Make the scope explicit:** say whether rule_04 covers local variables at all; today its wording covers only parameters.
- **No code change** is needed in UserSettings; keep the annotation.
- **Expected after fix:** rule_04 PASS for `UserSettings.cpp:156` and the ThunderNanoServicesRDK examples. A parameter marked `VARIABLE_IS_NOT_USED` that is used in normal code (not only in `ASSERT`) is still reported.
