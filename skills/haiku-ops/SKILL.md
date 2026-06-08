---
name: haiku-ops
description: Route nominated routine operations (git commit, Gradle compile, wiki write) to a Haiku subagent to preserve the main context model for complex reasoning. Always active — apply automatically whenever these operations are performed as part of a larger task.
---

# Haiku Ops — Routine Operation Delegation

Nominated operations below must be executed by spawning an Agent with `model: "haiku"`, not run inline by the main model. The main Sonnet context handles reasoning, diagnosis, and code changes only.

## Nominated Operations

| Operation | How to run |
|---|---|
| `git commit` | Delegate to Haiku agent |
| `git status` / `git diff --stat` | Delegate to Haiku agent |
| Gradle compile check (`compileDebugKotlin`) | Delegate to Haiku agent |
| Wiki file write/update | **Inline** — use Write tool directly (no agent spawn) |

**Wiki writes must NOT be delegated.** Agent spawn overhead (~15k tokens) far exceeds the cost of a simple file write. Use Write tool inline.

**VERSION is no longer manually bumped per change.** The beta/alpha counter is derived in CI from `git rev-list --count <last-stable-tag>..HEAD`. Only edit `VERSION` for MAJOR/MINOR/PATCH base promotion (e.g. after a stable ships from `release`).

## How to Delegate

Use the Agent tool with `model: "haiku"` and a self-contained prompt. The Haiku agent must not need to ask follow-up questions — provide all values it needs inline.

### Git commit

```
Agent(
  model="haiku",
  description="git commit",
  prompt="""
    Working directory: <project-root>
    Stage these files (explicit list — no git add -A):
      <file1>
      <file2>
      ...
    Commit message (use exactly as given):
      <short imperative summary> [v<VERSION>]

      Co-Authored-By: AGENT <noreply@agent>
    Run git status after to confirm success.
  """
)
```

### Gradle compile check

```
Agent(
  model="haiku",
  description="gradle compile",
  prompt="""
    Working directory: <project-root>
    Run: .\gradlew.bat :app:compileDebugKotlin 2>&1 | python distill_gradle_output.py
    Return: PASS or FAIL + top 3 errors with file:line if failed.
    Do not explain. Do not read source files.
  """
)
```

### VERSION bump (manual only, rare)

VERSION holds the bare next-stable target (e.g. `2.2.6`). CI auto-derives the beta/alpha counter from git tag distance. Only edit VERSION when:
- A stable just shipped (`release` job tagged `vX.Y.Z`) → bump PATCH on `develop`: `2.2.6` → `2.2.7`.
- MAJOR/MINOR promotion is intended (maintainer decision).

Use Read then Write inline. Never edit VERSION as part of a routine code change.

### Wiki file write (inline — no agent)

Write directly with the Write tool to `docs/changelog/wiki-<version>-<yyyy-mm-dd>.md`. No agent spawn.

## Rules

- VERSION bump and wiki writes: always inline (Read/Write tools). Never spawn an agent — overhead exceeds the work.
- Git commit and Gradle compile: always delegate to a Haiku agent.
- Pass all required values (file lists, commit messages) in the agent prompt — Haiku has no conversation context.
- If the Haiku agent returns FAIL on a compile check, diagnose in the main (Sonnet) context, fix, then re-delegate.
- The Haiku agent must not read source files or explore the codebase — it only executes the specific command given.
