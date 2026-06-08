---
name: security-review
description: Android security engineer skill. Activate when implementing auth, handling user input, working with secrets, creating API integrations, managing permissions, or reviewing code before release.
---

# Android Security Review Skill

## Workflow

### 1. Threat Model
- Identify trust boundaries: user input, deep links, intents, IPC, network responses
- Map sensitive data flows: where PII/tokens enter, transit, and are stored
- STRIDE per component: Spoofing, Tampering, Repudiation, Info Disclosure, DoS, Elevation

### 2. Assess
Review against Android-specific attack surface:

**Auth & Session**
- Token storage: Keystore or `EncryptedSharedPreferences` only — never plaintext `SharedPreferences` or `DataStore`
- Token scope and expiry enforced server-side; refresh logic handles revocation
- Biometric auth uses `BiometricPrompt` with `CryptoObject` — not deprecated `FingerprintManager`

**Input & IPC**
- All untrusted input (intents, deep links, push payloads) validated by allowlist before use
- `exported` components in `AndroidManifest.xml` minimized; all exported components permission-gated
- Implicit intents not used for sensitive actions; use explicit intents or signature-level permissions
- Deep link parameters never trusted without validation; no direct SQL/command injection via URI params

**Secrets & Data**
- No secrets in `BuildConfig`, `strings.xml`, or hardcoded in source
- Sensitive data not logged via `Log.*` or sent to crash reporters (Crashlytics field scrubbing configured)
- PII not stored in `Intent` extras passed to external components
- Room tables with sensitive columns use `@ColumnInfo` encryption or SQLCipher

**Network**
- Certificate pinning on sensitive endpoints via `network_security_config.xml`
- `cleartextTrafficPermitted` is `false` in production; any exception explicitly justified
- API responses validated before use; no blind deserialization

**Build & Runtime**
- `debuggable false` and `allowBackup false` in release manifest
- ProGuard/R8 enabled; security-sensitive class names obfuscated
- Root/emulator detection for high-security flows (banking, payments)
- `FLAG_SECURE` set on sensitive Activities to block screenshots

**Permissions**
- Dangerous permissions requested just-in-time; never at launch unless required immediately
- `uses-permission` list audited — remove any permission not actively used
- Third-party SDKs audited for permission and data collection scope

### 3. Remediate
- Prioritize: Critical (exploit = data breach) → High (exploit = auth bypass) → Medium → Low
- Provide fix at exact file + line
- Each fix paired with a test reproducing the vulnerability

### 4. Verify
- Re-run lint security checks: `./gradlew lint` — review `lint-results.xml` for security issues
- Run dependency audit: `./gradlew dependencyCheckAnalyze`
- Confirm no secrets in git history: `git log -p | grep -i 'password\|secret\|key\|token'`
- Deferred issues logged as: `SECURITY-RISK: <description> | reason | owner | due date`

## On Any Finding
- Block task completion on Critical and High
- Document Medium and Low with `SECURITY-RISK:` inline comment
- Never disable a security control as a fix