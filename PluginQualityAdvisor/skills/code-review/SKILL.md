---
name: code-review
description: Thunder PluginQualityAdvisor (PQA) review for pull requests that change Thunder/WPEFramework plugin code. Use for every pull request review that touches files inside a folder containing Module.h. Loads the official PQA prompt and plugin rules from the ThunderTools repository and branch named in the pull request repository's copilot instructions, and reports rule violations on changed lines.
---

# Thunder PluginQualityAdvisor (PQA) pull request review

Use this skill when the pull request changes any file inside a Thunder plugin folder.
A plugin folder is the outermost folder that contains a `Module.h`, except interface definition folders
such as `interfaces/`.

## 1. Load the official PQA prompt and rules (do not use memory)

Use the GitHub MCP server (`get_file_contents`) to read these files from the same ThunderTools
repository and branch you read this skill from. The pull request repository's
`.github/copilot-instructions.md` names them, so each plugin repository can choose the branch:

1. `PluginQualityAdvisor/Prompts/thunder-plugin-review.prompt.md`: the review methodology.
2. `PluginQualityAdvisor/rules/thunder-plugin-rules.yaml`: the plugin rules.

These two files are the only source of the rules. Read both completely; if a read is truncated, keep
reading until the end. Use every rule the YAML defines, in all of its sections, and do not add rules
of your own.

If the files cannot be read, do not report any PQA findings. Say in the review overview that the PQA
rules could not be loaded, naming the repository and branch you tried.

## 2. Review the plugin the way the PQA prompt describes

Follow "Mode 1 - Full plugin review" from the prompt for each plugin folder touched by this pull request:

- Read every `.h` and `.cpp` file in the plugin folder, including subfolders, in the order the prompt
  gives.
- Apply each rule exactly as the YAML defines it, including its exceptions and conditional severities,
  and follow the prompt's completeness sweep, file scoping and JUDGE step.

Ignore the parts of the prompt that only apply inside VS Code: slash-command usage, the "Mandatory gate"
chat statements, the local `Exemptions/` file in ThunderTools, and the HTML report. Use the repository's
own exemptions file instead (next section).

## 2a. Exemptions

Search this pull request's repository, at the pull request's head commit, for files named
`thunder-plugin-exemptions.yaml` inside a folder named `Exemptions`. The file can be anywhere in the
repository.

- If none is found, no rule is exempted. This is normal.
- A repository should have exactly one such file, covering all of its plugins. If you find more than
  one, still read them all and use every entry, and say in the review overview that they should be
  merged into one. Format:

      exemptions:
        - rule_id: "rule_06"
          description: "NULL vs nullptr (warning)"
          scope: ["AppGateway"]
          reason: "Legacy C API needs NULL"
        - phase: "phase_6"
          scope: "global"

- An entry applies to a plugin when its `scope` is `"global"`, or lists either the plugin's folder name
  (the last part of the plugin folder path, e.g. `AppGateway` or `plugin`) or the plugin's name (the
  `MODULE_NAME` in its `Module.h` without the `Plugin_` prefix, e.g. `DeviceInfo`). Compare names
  without regard to case. It selects rules with `rule_id`, `phase` or `category`, matched
  as the prompt's "Step 1b - Load Exemptions" describes. `reason` is optional. `description` is only for people reading the file; never use it to match rules.
- **Exemption is not skip.** Check every rule in full, exactly as if no exemptions existed. Only after a
  finding's final severity is decided, check whether its rule is exempted for that plugin. An exempted
  finding is still reported, in the `[Exempted <Severity>]` format in section 4.
- In the review overview, name the exemptions file(s) you used, or say that none was found. If this
  pull request adds or changes an exemptions file, list the rules it newly exempts and for which plugins.

## 3. Report only what this pull request introduces

- Comment only on lines added or modified in this pull request, or on problems directly caused by them.
  Existing issues in unchanged code are out of scope.
- One inline comment per finding, on the exact line.
- Use the severity from the YAML. Severity may only be lowered by the JUDGE step, never raised.

## 4. Comment format (used by the PQA Validation summary)

A separate "PQA Validation" comment is generated automatically by the
repository's PQA Validation summary workflow from your inline comments. So every PQA
finding must be its own inline review comment in this format:

    **PQA [Violation] rule_NN – <title> (Plugin Quality Advisor)**
    <one-sentence description of the problem>
    **Fix:** <one-sentence solution>
    Refer: https://github.com/<repository>/blob/<branch>/PluginQualityAdvisor/rules/thunder-plugin-rules.yaml

- Line 1: `[Violation]`, `[Warning]` or `[Suggestion]`, the rule ID and a `<title>` of at most 45
  characters (a short action), always followed by ` (Plugin Quality Advisor)`. Nothing else goes on
  this line, and nothing comes before it.
- Line 2: the problem. Line 3: `**Fix:**` with the solution, taken from the rule's fix guidance when it
  has some, otherwise derived from the rule and the code. The workflow uses lines 2 and 3 for the Issue
  and Solution columns.
- Line 4: `Refer:` with the link to the rules file, using the repository and branch from section 1 in
  place of `<repository>` and `<branch>`.
- For a finding whose rule is exempted (section 2a), Line 1 uses `[Exempted Violation]`,
  `[Exempted Warning]` or `[Exempted Suggestion]` (the severity it would have had), and Line 2 ends with
  `(exempted: <reason>)`, or `(exempted)` when the entry has no reason.
- Non-PQA (general) comments must not use the `PQA` prefix or the suffix.
- Report each PQA finding once: one comment per rule per line, even if several rules overlap.
- Do not add a PQA table to the review overview; the workflow produces it.
