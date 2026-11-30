# API Folder Refactor Plan (Auth + Easy Client Instantiation)

Goal: Make clients easy to instantiate, config discoverable in `config/`, lazy imports for auth deps, user doesn't need to know internals.

---

## Phase 0: Baseline & Safety ✓
### 1. **Inventory & freeze interfaces** ✓
- Created `API/README.md` with public API
- Identified public modules imported by UseCases

### 2. **Baseline test/verification** ✓
- Created `API/PHASE0_VERIFICATION.md`

### 3. **Secrets safety** ✓
- Documented in README

---

## Phase 1: Auth Foundation ✓
### 4. **Error hierarchy** ✓
- Created `API/core/errors.py`

### 5. **Auth strategy base** ✓
- Created `API/core/auth.py` with AuthProvider protocol
- Added `auth_provider` to AbstractRequester (backward compatible)

### 6. **Better retry with urllib3** ✓
- Exponential backoff, retry on status codes and connection/read errors

### 7. **Timeouts everywhere** ✓
- Default timeouts on all requests

---

## Phase 2: Easy Instantiation & Config Discovery

### 8. **Smart settings finder**
- [ ] Create/update `API/settings_finder.py` to look in `config/` first (next to cwd), then fallbacks
- [ ] Cross-platform with pathlib
- [ ] Keep backward compatible with existing behavior

### 9. **AWVAppAuthenticator (A+B pattern)**
- [ ] Create `API/Authenticator.py` 
- [ ] Accept `env`, `auth_type`, `cookie` (explicit, no env vars)
- [ ] Can load from config automatically
- [ ] Add convenience methods: `eminfra()`, `sngateway()`, `emson()`, `locatieservices2()`, `fs()`, `onedrive()`
- [ ] Support `create_requester(service_path="")` for flexibility
- [ ] Export from `API/__init__.py`

### 10. **Make RequesterFactory lazy & flexible**
- [ ] Lazy imports of requesters (JWT/Cert/Cookie) based on auth type
- [ ] Accept `authenticator` kwarg
- [ ] Load settings via settings_finder
- [ ] Cookie can come from param or settings
- [ ] Keep backward compatible

### 11. **Update EMInfraClient (A+B)**
- [ ] Accept `authenticator` parameter
- [ ] Keep accepting `auth_type`, `env`, etc. for backward compat
- [ ] Use kwargs for extendability

### 12. **Update other clients (A+B)**
- [ ] Update `SNGatewayClient`, `EMSONClient`, `Locatieservices2Client`, `FSClient`, `OneDriveClient`
- [ ] All accept `authenticator` or old style params
- [ ] Lazy imports where appropriate
- [ ] Keep backward compatible

### 13. **Consider TypedDict for settings (optional)**
- [ ] Add TypedDict definitions for settings structure if useful
- [ ] Don't force validation, just typing

---

## Guidelines
- **Explicit over implicit** - no env vars
- **Easy by default** - find config in `config/` automatically
- **Lazy imports** - don't load JWT/crypto unless needed
- **A+B pattern** - authenticator methods + direct client instantiation both work
- **kwargs for extendability** - flexible APIs
- **Backward compatible** - all existing code keeps working
- **Keep it simple** - TypedDict yes, full models/pydantic no

- [x] Removed overkill dataclasses/config models

- [x] Step 8 completed: Improved settings_finder to prioritize config/ folder, cross-platform

- [x] Step 9 completed: Created AWVAppAuthenticator with A+B pattern (methods + direct client instantiation)

- [x] Step 10 completed: RequesterFactory lazy imports, accepts authenticator, uses settings_finder

- [x] Step 11 completed: EMInfraClient accepts authenticator with backward compat
- [x] Step 12 started: SNGatewayClient updated for authenticator support

- [x] Step 9 updated: Exported AWVAppAuthenticator and settings helpers from API/__init__

- [x] Step 12 completed: Updated EMSONClient, Locatieservices2Client, FSClient for authenticator support

- [x] Step 13 completed: Added TypedDict definitions for settings

---

## Summary

**Done:**
- Phase 0: Baseline, README, verification
- Phase 1: Auth strategy base, urllib3 Retry, timeouts, error hierarchy
- Phase 2: AWVAppAuthenticator (A+B pattern), smart settings finder (config/ first), lazy imports in RequesterFactory, all main clients support authenticator, TypedDict for settings

**Usage:**
```python
from API import AWVAppAuthenticator
from API.Enums import Environment, AuthType

auth = AWVAppAuthenticator(env=Environment.PRD, auth_type=AuthType.COOKIE)
client = auth.eminfra()  # or pass authenticator to EMInfraClient
```

All backward compatible. No env vars. Config found in `config/` next to cwd.

- [x] Fixed settings finder to default to settings_AWV_applications.json and search config/ first
- [x] JWTRequester resolves key paths relative to settings file location


## Phase 3: Testing & Code Quality Improvements

### 14. **Fix ruff integration in code_quality bundle**
- [x] Install ruff and fix qa_report.py for Python 3 compatibility
- [x] Fix empty argument passing to ruff commands
- [x] Regenerate reports correctly
- [x] Document fixes in code_quality/HANDOFF-RUFF-FIX.md

### 15. **Refactor high-complexity code (CRAP reduction)**
- [x] Refactor `_sync_local_dir_to_library` in sharepoint.py (CRAP reduced significantly)
- [x] Refactor `SharepointClient.__init__` (CRAP reduced)
- [x] Refactor `validate_local_mirror` in sharepoint.py
- [x] Refactor `_main()` in sharepoint.py
- [x] Refactor `search_events_by_uuid_generator` in EventService
- [x] Refactor `_download_tree` in sharepoint.py
- [x] Refactor `search_identiteit` in ToezichterService
- [x] Refactor `_is_retryable_library_error` in sharepoint.py
- [x] Refactor `create_requester` in RequesterFactory
- [x] Refactor `modify_kwargs_for_bearer_token` in JWTRequester
- [x] Refactor `search_postits_generator` in PostitService

### 16. **EMInfra client/service unit tests with sanitized fixtures from non-prod**
- [ ] Create `UnitTests/fixtures/eminfra/` directory for sanitized response fixtures
- [ ] Create fixture capture script that hits TEI/DEV (non-prod) to record real API responses
- [ ] Implement data sanitization: scramble PII, hash/replace names/emails, remap UUIDs consistently with mapping tables
- [ ] Create mock requester/base test helpers for loading fixtures
- [ ] Write unit tests for EMInfraClient and core services (AssetService, EventService, PostitService, ToezichterService) using mocked requesters
- [ ] Ensure tests are fully offline - no network calls
- [ ] Document fixture capture/sanitization process

**Note:** Use TEI or DEV environment for capturing realistic data shapes. Never hit prod. Scramble/sanitize all data before committing fixtures. Keep UUID mappings consistent to preserve referential integrity.
