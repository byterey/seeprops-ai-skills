---
name: backend-patterns
description: Android data layer patterns for API design, repository implementation, caching, error handling, background work, and logging. Use when implementing network calls, database access, offline sync, background tasks, or data layer architecture.
globs: ["**/*.kt", "**/*.kts", "**/build.gradle*", "**/res/xml/network_security_config.xml"]
---

# Android Backend Patterns

## API Layer (Retrofit)

- One interface per domain area: `UserApi`, `OrderApi` — not one god interface
- All functions `suspend`; no callbacks, no `Call<T>`
- Timeouts on `OkHttpClient`: connect 10s, read 30s, write 30s
- Auth via `Interceptor` (attach token); token refresh via `Authenticator` (retry on 401)
- Single `OkHttpClient` instance shared across all Retrofit instances (`@Singleton`)
- DTOs live in `:core:network`; never leak into ViewModel or UI

## Repository Pattern

- Single source of truth; decides cache vs network
- Expose `Flow<T>` for observable data; `suspend fun` for one-shot operations
- Map DTOs → domain models at the repository boundary — never above
- Interface in `:core:domain`; implementation in `:core:data`

## Offline-First / Caching

- Room as local cache; network is sync source — not primary read source
- Emit Room `Flow` immediately, trigger network sync separately
- TTL via `last_synced_at` column; invalidate on explicit user action or expiry
- No in-memory caches unless profiling proves Room is a bottleneck

## Error Handling

- Sealed `Result` at repository boundary; never throw across layers
- Map HTTP errors to domain errors in repository — ViewModel never sees `HttpException`
- Network, timeout, and parse errors each map to distinct domain error types

## Retry & Backoff

- OkHttp `Interceptor` for retry on transient failures (503, timeout); max 3 retries
- Exponential backoff: 1s → 2s → 4s
- Do not retry on 4xx — only 5xx and network errors

## Room Database

- DAOs: `Flow<T>` for observable queries; `suspend` for writes
- `@Transaction` for multi-table reads and writes
- Migrations required for every schema change; no `fallbackToDestructiveMigration` in production
- Entities in `:core:database`; never expose above repository

## Background Work (WorkManager)

- WorkManager for all deferrable/guaranteed background work — no bare `Thread`, no `Service` for periodic tasks
- `CoroutineWorker` over `Worker`; tag all workers for cancellation
- Constraints explicit: `NetworkType.CONNECTED` for sync workers
- Backoff: `BackoffPolicy.EXPONENTIAL`

## Logging (Timber)

- Timber only — no bare `Log.*` in production code
- `DebugTree` planted in `Application.onCreate()` guarded by `BuildConfig.DEBUG`
- No PII, tokens, or sensitive data in any log message
