---
name: system-design
description: Apply Android system design standards for architecture decisions, module boundaries, data flow, scalability, and technical design reviews. Use when designing new features, planning refactors, reviewing architecture, or making tech stack decisions.
---

# Android System Design Standards

## Module Structure

- Multi-module by feature: `:feature:home`, `:feature:profile`, `:core:network`, `:core:database`, `:core:ui`
- `:app` module: DI wiring + navigation only; no business logic
- `:core` modules: no dependency on `:feature` modules
- Shared UI components: `:core:ui`; shared models: `:core:domain`
- Use `api` vs `implementation` deliberately; expose only what consumers need

## Navigation

- Single-activity; Jetpack Navigation Component
- Navigation graph per feature module; root graph in `:app`
- Pass only IDs/primitives as nav arguments — never full objects
- Deep links declared in manifest and nav graph

## Performance Design

- Lazy loading: `LazyColumn` / `LazyRow` in Compose
- Image loading: Coil only; no Glide/Picasso
- Background work: WorkManager for deferrable/guaranteed tasks
- Baseline Profiles for startup-critical paths
- Pagination: Paging 3 — never manual offset pagination

## Security Design

- No secrets in source or `BuildConfig`; use server-side or encrypted keystore
- Certificate pinning for sensitive endpoints
- ProGuard/R8 rules required for all release builds
- Input validation at ViewModel before passing to domain

## Scalability Checklist (before approving design)

- [ ] Feature can be developed/tested in isolation (modular)
- [ ] No circular dependencies between modules
- [ ] Offline scenario handled explicitly
- [ ] Error states mapped at every layer boundary
- [ ] Background tasks survive process death (WorkManager)
- [ ] No memory leaks: no static Context refs, no unregistered listeners
- [ ] New module adds `build.gradle` + Hilt module + nav graph fragment

## Testing Strategy by Layer

| Layer | Tool | Scope |
|---|---|---|
| UI (Compose) | `composeTestRule` | Interaction, state rendering |
| ViewModel | JUnit + Turbine + `TestScope` | State transitions, error handling |
| Use Case / Domain | JUnit | Pure logic, no mocks needed |
| Repository | JUnit + MockK | Source selection, mapping, caching |
| Data Source | Robolectric / Room in-memory | Query correctness, migrations |
| E2E | Espresso / UI Automator | Critical user journeys only |
