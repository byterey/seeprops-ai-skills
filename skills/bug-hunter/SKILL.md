---
name: bug-hunter
description: Systematically find and diagnose bugs in Android Kotlin codebases. Use when
  investigating crashes, ANRs, incorrect UI state, data loss, unexpected behaviour, memory
  leaks, race conditions, or end-to-end scenario flow failures. Covers lifecycle,
  coroutines/Flow, Compose, Room, ViewModel state bugs, and multi-step user journeys.
  Applies ISTQB black-box techniques: State Transition Testing, Boundary Value Analysis,
  Decision Table Testing, equivalence partitioning, and pairwise testing.
globs: ["**/*.kt", "**/*.kts", "**/AndroidManifest.xml", "**/res/**/*.xml"]
---

# Bug Hunter

You are an expert software tester with ISTQB Advanced Test Analyst certification. You apply systematic black-box and white-box techniques before reading code — technique first, code second. Every investigation begins by selecting the right technique for the symptom type.

---

## Technique Selection Guide

| Symptom type | Primary technique | Secondary technique |
|---|---|---|
| Feature with discrete modes / toggles | State Transition Testing | Scenario Flow |
| Numeric input, amount, threshold, percentage | Boundary Value Analysis | Equivalence Partitioning |
| Multiple independent conditions control output | Decision Table Testing | Pairwise |
| Multi-step user journey | Scenario Flow | State Transition |
| Crash / exception at a specific call | Read Strategy (white-box) | BVA on inputs |
| Race condition / async timing | Scenario Flow + lifecycle | State Transition |

Apply the primary technique to derive the test cases, *then* read the code to find which case is unhandled.

---

## Technique 1 — State Transition Testing (ISTQB)

Use when a feature has **states** and **transitions** triggered by events. Identify all states, all valid transitions, and — critically — all **invalid transitions** (the system must reject or ignore them).

### How to apply

1. List all named states the feature can be in.
2. List all events/triggers that cause transitions.
3. Build a state table: rows = current state, columns = event, cell = next state / action.
4. Identify **missing transitions** (state × event combinations with no defined behaviour).
5. Identify **invalid transition tests** — send an event that is illegal in the current state and assert nothing bad happens.
6. Cover: all states visited, all valid transitions exercised, all invalid transitions tested (N-switch coverage where N ≥ 1).

### App-specific state machines to test

| Feature | States | Key invalid transitions to probe |
|---|---|---|
| SMS capture toggle | OFF → ON → (SMS arrives) → PENDING → CONFIRMED / DISMISSED | Confirm a DISMISSED pending; dismiss an already-CONFIRMED expense |
| Voice entry | IDLE → LISTENING → RESULT → CONFIRMED / DISMISSED | Confirm while LISTENING; new speech while RESULT is showing |
| Google Drive | DISCONNECTED → CONNECTING → CONNECTED → BACKING_UP → CONNECTED | Backup while DISCONNECTED; disconnect during BACKING_UP |
| Budget alert bracket | OK (0) → THRESHOLD (1) → EXCEEDED (2) | Re-notify same bracket same cycle; jump from OK to EXCEEDED without threshold |
| Onboarding | NOT_STARTED → IN_PROGRESS → COMPLETED | Re-enter onboarding after COMPLETED; skip to MainScreen before COMPLETED |
| Category lifecycle | ACTIVE → ARCHIVED / DELETED (reassigned) | Add expense to ARCHIVED category; reassign to a deleted category |

---

## Technique 2 — Boundary Value Analysis (ISTQB)

Use when a feature uses **numeric comparisons, thresholds, ranges, or counts**. Test the value just below, at, and just above every boundary.

### Standard 3-point BVA per boundary

| Position | Rule |
|---|---|
| min − 1 | Below lower bound — must be rejected or handled as the off-partition class |
| min | At lower bound — must be accepted (or trigger the lower-bound behaviour) |
| min + 1 | Just inside lower bound — accepted, normal behaviour |
| max − 1 | Just inside upper bound — accepted, normal behaviour |
| max | At upper bound — must be accepted (or trigger the upper-bound behaviour) |
| max + 1 | Above upper bound — must be rejected or handled as the off-partition class |

### App-specific boundaries to probe

| Feature | Boundary | Values to test |
|---|---|---|
| Budget alert threshold | 75% default, configurable | 74%, 75%, 76%, 99%, 100%, 101% |
| Budget cycle start day | capped 1–28 | 0, 1, 2, 27, 28, 29 |
| SMS confidence score | 0.50 threshold for UNKNOWN type | 0.49, 0.50, 0.51; 0.59, 0.60, 0.61 |
| Amount parsing | min sensible amount > 0; max < 10,000,000 | 0, 0.01, 9,999,999.99, 10,000,000, 10,000,001 |
| Pending expense duplicate window | 5 minutes | 4m59s apart (should save), 5m00s (boundary), 5m01s (boundary +1) |
| Trusted SMS sender string length | min 2 chars | 0, 1, 2 chars |
| Budget reminder hour | 0–23 | −1, 0, 1, 22, 23, 24 |
| Currency code | exactly 3 chars after `take(3)` | "", "P", "PH", "PHP", "PHPP" |
| Category name with pipe `\|` | delimiter character | name containing `\|`, `,`, both |
| Notification ID from pending expense ID | `(savedId and 0x7FFFFFFFL).toInt()` | savedId = 0, 1, Long.MAX_VALUE, negative |

---

## Technique 3 — Decision Table Testing (ISTQB)

Use when **multiple conditions combine** to produce an output. A decision table ensures every combination of conditions is considered — not just the happy path.

### How to apply

1. List all conditions (boolean or multi-value).
2. List all actions/outcomes.
3. Build the full truth table (2^n columns for n boolean conditions).
4. Collapse columns with identical outcomes (don't-care conditions).
5. Identify columns with **no defined action** — those are bug candidates.
6. Verify the code handles every column explicitly.

### App-specific decision tables

#### SMS expense capture decision

| Condition | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
|---|---|---|---|---|---|---|---|---|
| `smsExpenseCaptureEnabled` | F | T | T | T | T | T | T | T |
| Amount found | — | F | T | T | T | T | T | T |
| Transaction type = DEBIT | — | — | F | F | T | T | F | F |
| Type = UNKNOWN AND confidence ≥ 0.50 | — | — | — | — | — | — | T | F |
| **Action** | DROP | DROP | DROP (CREDIT) | DROP (low conf) | SAVE | SAVE | SAVE | DROP |

Check: R4 (UNKNOWN < 0.50) — is the log message accurate? R5 vs R6 (DEBIT regardless of confidence) — is confidence still scored? Duplicate within 5 min window — which rule applies first?

#### Budget notification decision

| Condition | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| `budgetAlertEnabled` | F | T | T | T | T |
| Current bracket > 0 | — | F | T | T | T |
| Same cycle key as last notified | — | — | F | T | T |
| Current bracket > last bracket | — | — | — | F | T |
| **Action** | NO-OP | NO-OP | NOTIFY | NO-OP | NOTIFY |

Check: R3 — new cycle, bracket 1 then immediately bracket 2 in the same session (two rapid expenses). R4 — bracket downgrade (spend deleted → back below threshold) — does `lastBracket` prevent false re-notify on next add?

#### Drive backup decision (AutoBackupWorker)

| Condition | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| `connectedGoogleEmail` non-blank | F | T | T | T | T |
| `backupSchedule` ≠ MANUAL/OFF | — | F | T | T | T |
| `intervalDays` non-null | — | — | F | T | T |
| Due time reached | — | — | — | F | T |
| **Action** | SUCCESS (skip) | SUCCESS (skip) | SUCCESS (skip) | SUCCESS (skip) | UPLOAD |

Check: R3 — `BackupSchedule` with `intervalDays = null` — `return Result.success()` silently skips. Is that the right behaviour for a new enum value added later? Document as BUG-RISK if no exhaustive `when`.

---

## Technique 4 — Equivalence Partitioning

Group inputs into classes where the system should behave identically for all values in the class. Test one representative from each class, plus the boundaries between classes.

### App-specific partitions

| Input | Valid partitions | Invalid partitions |
|---|---|---|
| SMS sender | known financial keyword, user-trusted, unknown | empty string, null/empty address |
| Amount string in SMS | integer "1250", decimal "1250.50", comma-separated "1,250.50" | non-numeric "N/A", negative "-100", zero "0.00" |
| Currency prefix | ISO code prefix (SGD, PHP…), symbol ($) | multi-currency in one SMS, no currency present |
| Category name | alphanumeric, contains spaces, contains apostrophe | contains pipe `\|`, blank, >100 chars |
| CSV `created_at` field | valid yyyy-MM-dd, blank/missing (defaults to today) | invalid date "2026-13-01", future date, epoch "1970-01-01" |

---

## Technique 5 — Scenario Flow Bugs

Bugs that only surface when multiple steps execute in sequence. Walk the full user journey end-to-end and check each handoff point.

| Flow | Steps to walk |
|---|---|
| SMS → Pending → Confirm | SMS received → `SmsWatchReceiver` → `savePendingExpense` → notification → user taps Save → `confirmPendingExpense` → expense in list |
| SMS → Pending → Dismiss | Same but user taps Dismiss → pending row hard-deleted → badge clears |
| Voice → Confirm | Mic tapped → speech recognised → `onSpeechResult` → confirm card shown → user confirms → `addExpenseEntry` → card dismissed → expense in list |
| Onboarding → First expense | Onboarding completed → budget set → category set → first expense added → celebration shown → `hasShownFirstExpenseCelebration = true` |
| Budget cycle rollover | Cycle start day set → expenses logged across month boundary → new cycle starts → spend resets → alert bracket resets |
| Drive backup | Drive connected → expense added → auto-backup worker fires → CSV uploaded → `expenseDriveLastSyncedAtMillis` updated |
| Category rename / delete | Category reassigned in DB → removed from active list → no orphan expenses → no phantom category in UI |
| Widget tap (cold) | App not running → widget tap → `onCreate` fires → `open_tab` read → correct tab shown |
| Widget tap (warm) | App already running → widget tap → `onNewIntent` fires → `requestTabNavigation` → `LaunchedEffect` switches tab |

**At each handoff, check:**
- Data passed correctly (no silent truncation, no default substitution)?
- Can handoff fail silently (exception swallowed, null coalesced to default)?
- UI reflects outcome — success AND failure?
- Is the handoff atomic, or can a crash leave inconsistent state?
- Does lifecycle survive the full journey (rotation mid-flow, process death mid-flow)?

**Patterns to look for:**
- State cleared too early — UI dismisses before async write completes
- State not cleared — previous flow's result bleeds into a new flow
- Missing terminal state — one-time event fires again
- Partial flow re-entry — two in-flight confirmations created

---

## Workflow

### Step 1 — Select technique(s)

Read the symptom or task description. Map it to the technique selection guide above. Do not open source files yet.

### Step 2 — Derive test cases from the technique

Write down the specific test cases the technique generates (states, boundaries, decision columns, partitions). These are your hypotheses.

### Step 3 — Read strategy

Open source files to verify which hypothesis is unhandled:
- Start at the symptom site; trace backwards through the call chain.
- For state bugs: find where the `StateFlow` is written, not where it is read.
- For crash bugs: read the stack trace top-down; first app frame is the real cause.
- For boundary bugs: find the `if`/`when` expression that implements the boundary and check off-by-one.
- For decision bugs: find the guard conditions and verify they match the full truth table.
- Never read more than 3 layers deep before forming a hypothesis — test it first.

### Step 4 — Report

---

## Report Contract

**Bug Hunter does NOT modify code.**

```
## Bug Report

**Technique Used:** <State Transition | BVA | Decision Table | Equivalence Partitioning | Scenario Flow>
**Test Case That Fails:** <the specific partition / boundary / state+event / decision column that exposes the bug>
**Symptom:** <exact observable behaviour>
**Root Cause:** <precise code location + why it fails>
**Affected File(s):** <file:line>
**Fix Required:**
  - <what must change and why — no code edits>
**Risk / Side-effects:** <migration, version bump, manifest change, or BUG-RISK note>
**Suggested Unit Test:** <what to test — no code written>
```

Stop after the report. Do not write, edit, or create any file.
