# seeprops-ai-skills

A Claude Code plugin with Android development skills — covering architecture, backend patterns, bug analysis, security, system design, verification, and ops delegation.

---

## Installation

### Step 1 — Add the marketplace

Run this once per machine inside Claude Code:

```
/plugin marketplace add byterey/seeprops-ai-skills
```

### Step 2 — Install the plugin

```
/plugin install seeprops-ai-skills@seeprops-ai-skills
```

Skills are installed at **user scope** by default — available across all your projects.

### Step 3 — Reload (if needed)

```
/reload-plugins
```

### Uninstall

```
/plugin uninstall seeprops-ai-skills@seeprops-ai-skills
```

---

## Skills

All skills are invoked with the prefix `/seeprops-ai-skills:`.

### `android-developer`

```
/seeprops-ai-skills:android-developer
```

Full Android development workflow using modern practices. Covers architecture decisions (MVVM/MVI), Hilt DI, Coroutines + Flow, Room, Retrofit, Compose, and release hardening.

**Auto-activates on:** `.kt`, `.kts`, `build.gradle*`, `AndroidManifest.xml`, `res/**/*.xml`

---

### `backend-patterns`

```
/seeprops-ai-skills:backend-patterns
```

Android data layer reference. Covers Retrofit API design, Repository pattern, offline-first caching, error handling, retry/backoff, Room, WorkManager, and Timber logging rules.

**Auto-activates on:** Network calls, database access, offline sync, or background task work.

---

### `bug-hunter`

```
/seeprops-ai-skills:bug-hunter
```

Systematic bug diagnosis using ISTQB black-box techniques. Select the right technique for the symptom — the skill guides you through it before opening any source file.

| Symptom | Technique |
|---|---|
| Feature with modes/toggles | State Transition Testing |
| Numeric inputs, thresholds | Boundary Value Analysis |
| Multiple conditions control output | Decision Table Testing |
| Multi-step user journey | Scenario Flow |
| Crash at a specific call | Read Strategy (white-box) |
| Race condition / async timing | Scenario Flow + lifecycle |

Bug Hunter **reports only** — it never modifies code.

---

### `security-review`

```
/seeprops-ai-skills:security-review
```

Android security engineering. Runs a four-phase workflow: threat model → assess → remediate → verify. Covers auth/session, IPC, secrets, network, build flags, and permissions.

**Auto-activates on:** Auth, user input, secrets, API integrations, permissions, or pre-release review.

---

### `system-design`

```
/seeprops-ai-skills:system-design
```

Architecture and design standards for Android. Covers multi-module structure, navigation, performance design, security design, scalability checklist, and testing strategy by layer.

**Auto-activates on:** New feature design, refactor planning, or tech stack decisions.

---

### `verification-loop`

```
/seeprops-ai-skills:verification-loop
```

Pre-PR quality gate. Runs five phases in order — stops on first failure:

1. **Build** — `assembleDebug`
2. **Lint** — error-level issues
3. **Unit Tests** — `testDebugUnitTest`
4. **Security Scan** — secrets, HTTP, debuggable flags, exported components
5. **Diff Review** — unintended changes, TODOs, sensitive logs

Produces a `VERIFICATION REPORT` with `READY / NOT READY` status.

---

### `haiku-ops`

```
/seeprops-ai-skills:haiku-ops
```

Delegates routine operations to a Haiku subagent to preserve the main model's context for complex reasoning.

| Operation | Execution |
|---|---|
| `git commit` | Delegated to Haiku agent |
| `git status` / `git diff --stat` | Delegated to Haiku agent |
| Gradle compile check | Delegated to Haiku agent |
| Wiki / file writes | Inline — Write tool directly |

**Always active** — applies automatically whenever these operations occur.

---

### `tia-scenario-validation`

```
/seeprops-ai-skills:tia-scenario-validation
```

Validates that a Test Impact Analysis tool (`assess_impact.py`) selects the correct test projects for a given code change — no more, no less. Applies to multi-layer .NET solutions with a known dependency graph.

---

## How it works

```
GitHub repo
└── .claude-plugin/
    ├── plugin.json        ← identifies this as a Claude Code plugin
    └── marketplace.json   ← makes the repo a discoverable marketplace
├── bin/
│   └── distill_gradle_output.py   ← added to PATH by the plugin system
└── skills/
    └── <skill-name>/
        └── SKILL.md       ← skill instructions + frontmatter
```

When you run `/plugin marketplace add byterey/seeprops-ai-skills`, Claude Code reads the `marketplace.json` to discover available plugins. Installing a plugin pulls the skill files and registers the `bin/` directory with the Bash tool's PATH — this is how `distill_gradle_output.py` becomes available to Gradle commands without a hardcoded path.

Skills load on-demand: only the `name` and `description` from frontmatter are held in context at startup. The full `SKILL.md` loads only when the skill is invoked.

---

## Adding a new skill

1. Create a folder under `skills/`:

```
skills/
  your-skill-name/
    SKILL.md
```

2. Write `SKILL.md` with frontmatter:

```markdown
---
name: your-skill-name
description: One sentence on what it does. Use when <trigger conditions>.
---

# Your Skill Title

Your skill instructions here.
```

3. Push to GitHub — the plugin updates on next `/plugin marketplace update seeprops-ai-skills` or reinstall.

### Frontmatter fields

| Field | Required | Purpose |
|---|---|---|
| `name` | Yes | Kebab-case skill name |
| `description` | Yes | Used by Claude to decide when to auto-activate |
| `globs` | No | File patterns that trigger auto-activation |

---

## `distill_gradle_output.py`

A utility script in `bin/` that condenses verbose Gradle output to a single `PASS` or `FAIL: <reason>` line. Used by `android-developer` and `verification-loop` to minimize token usage during builds.

```bash
.\gradlew.bat assembleDebug 2>&1 | python distill_gradle_output.py
python distill_gradle_output.py --file build.log
```

Returns `PASS`, `FAIL: <short reason>`, or `UNKNOWN`.
