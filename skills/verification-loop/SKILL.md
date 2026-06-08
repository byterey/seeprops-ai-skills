---
name: verification-loop
description: Android verification skill. Run after completing a feature, before a PR, after refactoring, or when quality gates must pass. Executes build, lint, test, security, and diff checks in sequence.
---

# Verification Loop

Run all phases in order. STOP and fix on any FAIL before proceeding.
Always pipe Gradle output through distill script to minimize token usage.

```
DISTILL="distill_gradle_output.py"
```

## Phase 1: Build

```bash
.\gradlew.bat assembleDebug 2>&1 | python $DISTILL
```

FAIL → fix compile errors before any other phase.

## Phase 2: Lint

```bash
.\gradlew.bat lint 2>&1 | python $DISTILL
```

- Distill output reports Error-level issues — never read `build/` lint XML directly.
- Fix all `Error` severity; log `Warning` if intentional.

## Phase 3: Unit Tests

```bash
.\gradlew.bat testDebugUnitTest 2>&1 | python $DISTILL
```

Report: `Tests: X passed / Y failed / Z skipped`
FAIL → fix before continuing. Read logs only on failure; inspect failing test only.

## Phase 4: Security Scan

```bash
# Secrets in source
git grep -n "api_key\|apiKey\|secret\|password\|Bearer\|token" -- "*.kt" "*.xml" "*.properties"

# Hardcoded HTTP
git grep -n "http://" -- "*.kt" "*.xml"

# Debuggable/backup flags in release manifest
grep -n "debuggable\|allowBackup" app/src/main/AndroidManifest.xml

# Exported components without permissions
grep -n 'exported="true"' app/src/main/AndroidManifest.xml
```

Flag any hit as FAIL. Each finding must be resolved or documented as `SECURITY-RISK:`.

## Phase 5: Diff Review

```bash
git diff --stat
git diff --name-only HEAD~1
```

Per changed file check:
- Unintended changes present?
- Error states handled?
- No `TODO`/`FIXME` left without tracking issue?
- No `Log.d/v` calls leaking sensitive data in release paths?

## Report Format

```
VERIFICATION REPORT
===================
Build:     [PASS/FAIL]
Lint:      [PASS/FAIL] (X errors, Y warnings)
Tests:     [PASS/FAIL] (X passed, Y failed)
Security:  [PASS/FAIL] (X findings)
Diff:      [X files changed]

Status: [READY / NOT READY]

Blockers:
1. <file:line> — <issue>
```

READY = all phases PASS and no unresolved blockers.