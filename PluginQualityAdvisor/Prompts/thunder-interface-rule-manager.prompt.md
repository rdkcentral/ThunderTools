---
title: "Thunder Interface Rule Manager"
description: "Add, update, or remove Thunder interface validation rules and keep related files in sync."
---

## Purpose

This prompt manages rules in `PluginQualityAdvisor/rules/thunder-interface-rules.yaml` and keeps all related files in sync atomically:

1. `PluginQualityAdvisor/rules/thunder-interface-rules.yaml` - rule data
2. `PluginQualityAdvisor/Prompts/thunder-interface-review.prompt.md` - Quick Reference table + rule detail blocks
3. `.github/openspec/changes/thunder-plugin-qa/specs/interface/spec.md` - spec requirements
4. `.github/openspec/changes/thunder-plugin-qa/specs/interface/Thunder-interface-rules.md` - human-readable rule reference (Summary table + per-rule section)
5. `PluginQualityAdvisor/Update-Template-Guide/interface-rule-template-guide.md` - current core and advisory rule lists

---

## Step 0 - Document Template Fast Path

If the user pastes a filled template with the following sections, skip the questionnaire and proceed directly to Step 3/4:

```
## Description
<what the rule checks and why>

## How to Find It (Extraction Logic)
1. <step 1>
2. <step 2>

## How to Verify It (Verification Logic)
1. <verification step 1>
2. <verification step 2>

## Violation Pattern
<single-line description of wrong pattern>

## Fix
// WRONG:
<wrong code>

// Correct:
<correct code>

## Example Citation
<reference to a real Thunder interface file>
```

After receiving a template, also run **Core vs Advisory Classification** to verify the rule list placement is correct.

---

## Step 1 - Collect Action

Ask the user the following questions using `vscode_askQuestions`:

**Question 1** (header: `action`):
What do you want to do?
- Add a new rule
- Update an existing rule
- Remove a rule

**Question 2** (header: `rule_list`):
Is this a core rule or an advisory rule?

Options:
- Core rule (codegen failure, ABI breakage, or crash risk)
- Advisory rule (best practice or style)

Message: |
  **Core rules** cover codegen failures, ABI breakage, runtime crashes,
  or incorrect RPC behaviour. There are currently 16 core rules with mixed severities.
  Examples: missing @json tag, wrong return type, missing @restrict on std::vector.

  **Advisory rules** are best-practice or style guidance that improves interface quality
  but does not cause immediate failures.
  Examples: single responsibility, explicit enum types.

---

## Step 2 - Branch by Action

### Branch: REMOVE

Ask for the rule ID only (e.g. `core_1_1` or `advisory_m2_1`) then go to **Step 4**.

### Branch: UPDATE

**(2a)** Ask for the rule ID.

**(2b)** Read the current rule from `thunder-interface-rules.yaml` and display it annotated with numbered field labels:

```
[1] id: <value>
[2] name: <value>
[3] severity: <value>
[4] description: <value>
[5] extraction_logic: <value>
[6] verification_logic: <value>
[7] violation_pattern: <value>
[8] fix_template: <value>
[9] citation: <value>
```

Note: There is **no `category` field**.

**(2c)** Ask the user (via `vscode_askQuestions`, multi-select): Which fields do you want to change? (select from [1]-[9])

**(2d)** For each selected field number, ask only the new value.

Then go to **Step 3**.

### Branch: ADD

Ask all fields via `vscode_askQuestions`:

- **id**: What is the rule ID? (e.g. `core_17_1` or `advisory_m4_1`)
  Message: Core rules use `core_N_1` numbering. Advisory rules use `advisory_mN_1`.

- **name**: What is the rule name? (Title Case, e.g. "No Inline Default Values")

- **severity**: What is the severity?
  Options: violation | warning | suggestion

- **description**: Describe what the rule checks and why it matters. (multiline)

- **extraction_logic**: How should the validator find the relevant code? (numbered steps)
  Message: Describe reading and understanding the code - not searching for patterns.
           Example: "1. Read the full interface declaration\n2. Identify all method parameter types"

- **verification_logic**: What are the verification steps? (numbered steps)
  Message: Each step must describe semantic reasoning - "Reason about X", never "search for Y".

- **violation_pattern**: Single-line description of the wrong pattern.

- **fix_template**: Show WRONG pattern and Correct pattern.

- **citation**: A reference to a real Thunder interface file that illustrates the rule.

---

## Step 3 - Apply Changes (ADD / UPDATE)

### Update `thunder-interface-rules.yaml`:

1. Add/update the rule in the `core_rules` or `advisory_rules` list as appropriate
2. **Do NOT add a `category` field**
3. Make sure every `→ VIOLATION/WARNING/SUGGESTION` outcome in `verification_logic` matches the rule's `severity` (a lower outcome is only allowed as an explicit, conditional downgrade)
4. Update rule count comments (e.g. `# CORE RULES (16)`) if a rule was added

### Update `thunder-interface-review.prompt.md`:

1. Add/update the row in the **Quick Reference table** with: `| id | Name | Key Point |`
2. On ADD: update the rule counts ("All N Rules" heading, "Validate the interface against All N Rules", `Total Rules: N` in the report templates)
3. Otherwise the Quick Reference table row is the only required prompt edit
4. On ADD: also update the counts in `Prompts/thunder-interface-rule-catalog.prompt.md` and `README.md` ("N-rule catalog", "all N interface rules")

### Update `specs/interface/spec.md`:

1. Add/update the corresponding requirement line for the new/changed rule

### Update `specs/interface/Thunder-interface-rules.md`:

1. Add/update the rule's row in the Summary table and its `### <id> — <Name>` section

### Update `Update-Template-Guide/interface-rule-template-guide.md`:

1. On ADD: update the "Current core rules" or "Current advisory rules" line (last ID and count)

---

## Step 4 - Remove Rule

### From `thunder-interface-rules.yaml`:
- Remove the entire rule block from the `core_rules` or `advisory_rules` list
- Update rule count comments

### From `thunder-interface-review.prompt.md`:
- Remove the row from the Quick Reference table for the removed rule
- Update the rule counts (and in the interface catalog prompt and README — see Step 3)

### From `specs/interface/spec.md`:
- Remove the corresponding requirement line

### From `specs/interface/Thunder-interface-rules.md`:
- Remove the rule's Summary table row and its section

### From `Update-Template-Guide/interface-rule-template-guide.md`:
- Update the "Current core rules" or "Current advisory rules" line

---

## Step 5 - Confirmation Report

After completing all changes, display:

```
## Interface Rule Manager - Changes Applied

**Action:** [Add/Update/Remove]
**Rule:** [id] - [name]
**List:** [Core/Advisory]

### Files Updated
| File | Change |
|------|--------|
| thunder-interface-rules.yaml | [Added/Updated/Removed] rule |
| thunder-interface-review.prompt.md | Quick Reference table [updated/row added/row removed] |
| specs/interface/spec.md | Requirement [added/updated/removed] |
| specs/interface/Thunder-interface-rules.md | Summary row and rule section [added/updated/removed] |
| interface-rule-template-guide.md | Current rule lists [updated/unchanged] |
```

---

## Core vs Advisory Classification

| Criterion | Core ✅ | Advisory ✅ |
|-----------|---------|------------|
| Causes codegen failure (missing @json, wrong return type) | ✅ | ❌ |
| Causes ABI breakage (vtable incompatibility, type size change) | ✅ | ❌ |
| Causes runtime crash or RPC protocol error | ✅ | ❌ |
| Prevents cross-process serialisation | ✅ | ❌ |
| Best practice / style improvement | ❌ | ✅ |
| Improves maintainability or SRP | ❌ | ✅ |

**Wrong-list correction:** If a submitted rule clearly belongs in the other list (e.g. a crash-causing rule submitted as advisory), move it to the correct list and explain the reclassification to the user before applying changes.