---
name: tia-scenario-validation
description: Use when validating that a Test Impact Analysis (TIA) tool correctly selects only the necessary tests for a given code change. Use when verifying layer-isolation behavior, transitive dependency coverage, INFRA escalation, ignored-file short-circuits, or after changes to assess_impact.py. Applies to multi-layer .NET solutions with a known dependency graph.
---

# TIA Scenario Validation

## Overview

Validates that a TIA tool (e.g. `assess_impact.py`) selects the right test projects for a given change — no more, no less. Each scenario makes a minimal isolated change, captures JSON output, restores the file, and checks actual vs. expected projects.

## Protocol

```
1. Stash any existing working-tree changes  →  git stash push -m "tia-test-stash"
2. For each scenario:
   a. Make minimal change  →  echo "" >> <file>
   b. Run TIA              →  python assess_impact.py --unstaged --root <root> --output json
   c. Restore              →  git checkout <file>
3. Restore stash           →  git stash pop
4. Report as table
```

**Never skip the stash step** — a dirty working tree contaminates every scenario.

## multi-app Dependency Graph

```
MultiApp.Domain          ← no deps
    ↑        ↑
Application  Infrastructure
    ↑        ↑
      Batch (depends on both)
```

Test projects mirror source: Domain.Tests, Application.Tests, Infrastructure.Tests, Batch.Tests.

## Scenario Matrix

| # | Change file | Expected projects | Key assertion |
|---|---|---|---|
| 1 | `Domain/Entities/Order.cs` | All 4 | transitive BFS from root |
| 2 | `Application/Services/OrderService.cs` | Application + Batch | skips Domain, Infrastructure |
| 3 | `Infrastructure/Repositories/InMemoryOrderRepository.cs` | Infrastructure + Batch | skips Domain, Application* |
| 4 | `Batch/Jobs/OrderExpiryJob.cs` | Batch only | leaf isolation |
| 5 | Any `.csproj` | All 4, `run_all: true`, no class filter | INFRA escalation |
| 6 | `README.md` | None, `run_all: false` | ignored-file short-circuit |
| 7 | `Application/Interfaces/IOrderService.cs` | Application + Batch | dep graph; check if class filter present |
| 8 | `Order.cs` + `OrderExpiryJob.cs` | All 4 | multi-file union |

*Scenario 3: symbol search may add Application.Tests if test files reference the concrete class directly — this is a safe over-select, not a bug.

## Commands

```bash
# Stash
git stash push -m "tia-test-stash"

# One scenario (repeat per file)
echo "" >> <target-file>
python assess_impact.py --unstaged --root multi-app --output json
git checkout <target-file>

# Restore
git stash pop
```

## Reading JSON Output

| Field | What to check |
|---|---|
| `run_all` | `true` = full suite (correct for INFRA; wrong for leaf changes) |
| `affected_test_projects` | Names of selected test projects |
| `test_filter` | Empty = full project run; non-empty = class-scoped |
| `reason` | Explains why TIA chose this scope |

## Pass / Fail Criteria

- **PASS** — actual projects match expected exactly, or are a strict superset where the extras have a valid symbol-search reason.
- **SAFE OVER-SELECT** — extra projects present but traceable to symbol search finding real cross-references. Document it; don't fail.
- **UNDER-SELECT** — missing expected projects. This is a bug — open an issue.
- **GAP** — correct projects selected but no class filter when one was expected. Lower severity; document.

## Reporting

Return a markdown table with columns: `#`, `Changed File`, `Expected Projects`, `Actual Projects`, `Class Filter?`, `Result`.

Add a "Notable findings" section below for any SAFE OVER-SELECT or GAP entries.
