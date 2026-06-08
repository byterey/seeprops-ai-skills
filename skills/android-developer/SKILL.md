---
name: android-developer
description: Build, debug, and improve Android applications using modern Android practices. Use when requests involve Kotlin Android code, Jetpack Compose or XML UI, Gradle and build issues, Android SDK integrations, architecture decisions, testing, performance, or release hardening.
globs: ["**/*.kt", "**/*.kts", "**/build.gradle*", "**/AndroidManifest.xml", "**/res/**/*.xml"]
---

# Android Developer Skill

Implement Android solutions that are correct, maintainable, and production-ready.

## Pre-conditions (check before starting)

- Minimum SDK / target SDK known — default to `minSdk 26` / `targetSdk 36` if unspecified
- UI layer identified: Compose-first, XML-first, or mixed
- Offline requirement: yes/no
- If any blocker is unknown and unresolvable, state the assumption made and proceed

## Workflow

### 1. Architecture
- MVVM for standard features; MVI for complex unidirectional state flows
- Layer boundaries: UI → ViewModel → Domain (use cases) → Data (repository + sources)
- Hilt for DI — no Koin, no manual service locators
- Domain layer: pure Kotlin, zero Android imports
- One `StateFlow<UiState>` per ViewModel; sealed `UiState` with `Loading / Success / Error`

### 2. Implementation
- Coroutines + Flow for all async; `viewModelScope` only — no `GlobalScope`
- Room + migrations for structured data; DataStore for preferences — no SharedPreferences
- Retrofit + OkHttp for networking: always set connect/read timeouts and map HTTP errors to domain errors
- No deprecated APIs (`AsyncTask`, `LiveData` for new code, `findViewById` in Compose screens)
- No `!!` force-unwrap; no magic numbers; `val` over `var`

### 3. Build & Gradle
- Always pipe Gradle through distill script:
  `.\gradlew.bat <task> 2>&1 | python distill_gradle_output.py`
- Prefer targeted tasks over full builds (`assembleDebug` not `build`)
- New dependencies: check for conflicts with `.\gradlew.bat dependencies 2>&1 | python distill_gradle_output.py`

### 4. Testing
- Unit tests mandatory for every new/modified function — same change, not follow-up
- ViewModel: `TestCoroutineDispatcher` + Turbine for Flow assertions
- Repository: MockK for data sources; test mapping and cache logic
- Compose UI: `composeTestRule` for interaction tests on key flows
- Run tests before handoff: `.\gradlew.bat testDebugUnitTest 2>&1 | python distill_gradle_output.py`

### 5. Hardening (before handoff)
- Invoke `$security-review` for any change touching auth, permissions, storage, or network
- Invoke `$verification-loop` before PR or release candidate
- ProGuard/R8 rules validated for any new library added
- No `Log.d/v` in release paths; no secrets in source, `BuildConfig`, or `strings.xml`
- `debuggable false`, `allowBackup false` confirmed in release manifest

## Guardrails
- No legacy APIs unless existing codebase requires them — document why if used
- No over-abstraction; simple testable boundaries first, refactor when complexity justifies it
- No API keys, tokens, or secrets in source or logs — Keystore or encrypted storage only