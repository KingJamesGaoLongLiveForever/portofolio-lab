# PortfolioLab — Security event logging design

This document follows the OWASP [**Logging Cheat Sheet**](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) (application logging) and aligns with [**C9: Implement Security Logging and Monitoring**](https://top10proactive.owasp.org/the-top-10/c9-security-logging-and-monitoring/) (OWASP Top 10 Proactive Controls). It covers the assignment sections **Where to record event data**, **Which events to log**, and **Event attributes**, including **Data to exclude** (the subsection that follows Event attributes in the cheat sheet).

**Implemented in this repository:** Structured security events are emitted as **JSON Lines** via stdlib `logging` (logger `portfoliolab.security`). See **§0** for file pointers. **Implement** in the tables below means shipped unless the row explicitly says **Partially implement** or **Not implementing**.

**Design summary (as implemented):**

- **Sinks:** Default **stderr** (`StreamHandler`) so `gunicorn`, **journald**, or containers can aggregate logs without extra files. Optional append-only **file** when `SECURITY_LOG_PATH` is set (see `config.py`); use a non–web-accessible path (e.g. `logs/security.log`); `logs/` is gitignored.
- **Correlation:** `before_request` assigns **`g.request_id`** (16 hex chars); every emitted line includes it when a request context exists.
- **Privacy:** Passwords, session secrets, and new passwords are never logged. Prefer numeric **`user_id`** over email/username; **User-Agent** truncated; free text passed through **`sanitize_free_text`**.
- **Failure behavior:** `emit_security_event` wraps work in `try`/`except` so logging cannot break request handling.

Legend: **Implement** = done in code (see §0). **Partially implement** = subset done or ops-only. **Not implementing** = out of scope with rationale.

---

## 0. Implementation map (code)

| Concern | Location |
|--------|----------|
| `emit_security_event`, sanitization, stderr/file handlers, `request_id`, HTTP **403** logging | [`portfoliolab/security_logging.py`](../portfoliolab/security_logging.py) — `init_security_logging`, `emit_security_event` |
| Registration in the app factory | [`portfoliolab/__init__.py`](../portfoliolab/__init__.py) — `init_security_logging(app)` inside `create_app` |
| `SECURITY_LOG_PATH`, `APP_VERSION` | [`config.py`](../config.py) |
| Auth, trade, report, quote emissions | [`portfoliolab/auth/routes.py`](../portfoliolab/auth/routes.py), [`portfoliolab/routes/main.py`](../portfoliolab/routes/main.py) |
| Admin emissions | [`portfoliolab/routes/admin.py`](../portfoliolab/routes/admin.py) |
| Regression tests | [`tests/test_security_logging.py`](../tests/test_security_logging.py) |

**`event_type` values currently emitted:** `auth.register.validation_fail`, `auth.register.duplicate_email`, `auth.register.duplicate_username`, `auth.register.success`, `auth.login.validation_fail`, `auth.login.fail`, `auth.login.success`, `auth.logout.success`, `trade.submit.validation_fail`, `trade.submit.fail`, `trade.submit.success`, `market.quote.not_found`, `reports.export.success`, `admin.user.set_active.validation_fail`, `admin.user.set_active.blocked`, `admin.user.set_active.success`, `admin.user.reset_password.validation_fail`, `admin.user.reset_password.fail`, `admin.user.reset_password.success`, `authz.access_denied`.

---

## 1. Where to record event data

| Cheat sheet guidance | Decision | Rationale / PortfolioLab mapping |
|---------------------|----------|--------------------------------|
| Applications commonly write event log data to the **file system** or a **database** (SQL or NoSQL). | **Implement** | Use **stderr** as the default stream (see summary); optionally **append-only file** when env sets a path. **Not** using the application SQLite DB for security events (keeps logs separate from trading data and avoids a second DB user for this course scope). |
| Desktop/mobile apps may use **local storage** / local DB and send to remote storage. | **Not implementing** | PortfolioLab is a **server-rendered Flask web app**, not a desktop or mobile client with local log stores. |
| Framework may limit choices; apps may send event data to **remote systems** (SIEM/SEM, etc.). | **Partially implement** | **Implement** stderr (and optional file) as the practical sink. **Not implementing** SIEM/SEM forwarding in-app; operators can forward **journald** or container logs externally without code changes. |
| Consider sending the event stream **unbuffered to stdout** for the execution environment to manage. | **Implement** | Use **stderr** for security lines (distinct from access logs if any); stdlib handlers flush per record or use sensible buffering; document that production should aggregate via process manager. |
| Prefer a **separate disk partition** for file-based logs from OS/app/user content. | **Not implementing** | Course/VCM VMs typically use a **single volume**; separating partitions is operational infrastructure, not app code. Mitigation: optional small log file under `logs/`, logrotate or manual cleanup, monitor disk. |
| **Strict permissions** on log directories and files. | **Implement** (operations) | When file logging is enabled: create directory with restrictive umask, document `chmod`/`chown` for deployer; app does not need to run as root. |
| Web apps: logs **not** in web-accessible locations; if exposed, restrict access and use **plain text MIME**, not HTML. | **Implement** | **Never** serve `logs/` as static files; Flask `static/` does not include logs. No log viewer route in design. |
| DB logging: **separate DB account** with minimal privileges for log writes only. | **Not implementing** | Would require a second DB role and log tables; **out of scope** for this project. File/stderr avoids this. |
| **Standard formats** over **secure protocols** (e.g. CEF over syslog) to centralized services. | **Partially implement** | **Implement** a **stable JSON field schema** per line (interoperable with many collectors). **Not implementing** CEF/syslog/TLS syslog client in-app; forwarder can transform JSON Lines if needed. |
| **Separate files/tables** for extended data (stack traces, full HTTP request/response headers and bodies). | **Not implementing** | Extended payloads risk **secrets and PII**; cheat sheet warns about volume and sensitivity. PortfolioLab will log **compact** security events only; use application debug logging separately in dev if needed, not merged into security stream. |

---

## 2. Which events to log

The cheat sheet requires **proportionate** monitoring and warns that a blind checklist causes **alarm fog**. PortfolioLab will log a **focused** subset aligned to auth, trading, and admin flows, and document the rest as deferred or N/A.

### 2.1 Always log (where possible) — cheat sheet items

| Event category (cheat sheet) | Decision | Rationale / PortfolioLab mapping |
|-----------------------------|----------|--------------------------------|
| **Input validation failures** (protocol violations, unacceptable encodings, invalid parameter names/values) | **Partially implement** | **Implement** for **auth** (missing fields, bad formats) and **trade POST** (invalid quantity, missing risk acknowledgement, invalid side/symbol where checked). **Not implementing** exhaustive validation logging on every query arg across all routes in this phase (noise vs. value). |
| **Specific event** for value **not in finite allowed list** (e.g. dropdown tampering) — high security signal | **Partially implement** | **Implement** where the app uses discrete sets (e.g. trade **side** not BUY/SELL after normalization, admin **is_active** not matching expected). **Not implementing** a separate event for every HTML select in static forms without server-side enum checks. |
| **Output validation failures** (DB mismatch, invalid encoding) | **Not implementing** | Repository layer uses parameterized SQL and typed rows; no separate output-validation pipeline to hook without broad refactors. Defer unless a concrete integrity check is added. |
| **Authentication successes and failures** | **Implement** | Login success/failure (without logging passwords); registration success and validation/duplicate failures as appropriate. |
| **Authorization (access control) failures** | **Partially implement** | **Implement** where routes return **403** or flash errors for **admin** actions (e.g. invalid target user). **Not implementing** a global hook for every `@login_required` redirect (302 to login is normal user behavior, not logged as security failure per line). |
| **Session management failures** (cookie/session tampering, suspicious JWT) | **Not implementing** | App uses **Flask-Login** sessions, not JWT validation paths in this codebase. Cookie tampering typically surfaces as failed auth; no separate JWT events. |
| **Application errors and system events** (runtime errors, connectivity, performance, third-party errors, FS errors, virus scan, config changes) | **Partially implement** | **Implement** only **high-level** trade/market failures surfaced to the user (e.g. trade `ValueError`, optional ticker-not-found) as security-relevant **business** events where designed. **Not implementing** global exception handler security logging or performance metrics in this design pass. |
| **Start-ups, shut-downs, logging initialization** | **Not implementing** | Flask dev/prod process lifecycle is managed by **run.py** / **gunicorn**; optional one-line logger init message can be added when code ships—documented here as **recommended** but not required for minimal footprint. |
| **Higher-risk: user administration** (add/delete users, privilege changes, tokens) | **Partially implement** | **Implement** for **admin** routes: **set active/inactive**, **reset password** (log action + target user id, **never** new password). **Not implementing** separate events for “list users” page views (low signal). |
| **Higher-risk: use of admin / elevated privileges** | **Partially implement** | Same as above for `/admin/*` mutating routes. **Not implementing** log line on every admin GET (optional later). |
| **Default, shared, or break-glass accounts** | **Not implementing** | No break-glass account model in app; if introduced later, add explicit events. |
| **Access to sensitive data** (e.g. cardholder data) | **Not implementing** | Application does not process **PCI** cardholder data; holdings are simulated. |
| **Encryption / key rotation** | **Not implementing** | No application-managed key rotation; TLS termination is environment-level. |
| **Creation/deletion of system-level objects** | **Not implementing** | No system-object lifecycle API beyond normal trades/users; defer if added. |
| **Data import/export** (screen-based reports) | **Implement** | **CSV export** on `/reports/export.csv` — log **success** (and optional failure if auth fails) with user id, no file contents. |
| **User-generated content / file uploads** | **Not implementing** | No file upload endpoints in scope. |
| **Deserialization failures** | **Not implementing** | No unsafe deserialization paths targeted for logging. |
| **Network / TLS failures, unexpected HTTP verb** | **Not implementing** | Backend TLS to third parties is inside services; **not implementing** low-level connection logs without instrumentation. Unexpected verbs return Flask **405** by default—optional future `after_request` filter. |
| **Legal opt-ins** (mobile permissions, terms, marketing consent) | **Not implementing** | Web app registration does not record granular consent events in this design. |
| **Suspicious business logic** (out-of-order actions, nonsense context, exceed limits) | **Partially implement** | **Implement** for **trade** failures (insufficient funds, oversell, risk gate) via structured reasons from `portfolio_service`. **Not implementing** full workflow state machine logging. |

### 2.2 Optional events — cheat sheet list

| Optional event | Decision | Rationale |
|----------------|----------|-----------|
| Sequencing failure | **Not implementing** | No dedicated detector; could add if multi-step flows expand. |
| Excessive use | **Not implementing** | Rate limiting / abuse detection out of scope. |
| Data changes | **Partially defer** | Trades create **transactions** rows (audit trail in DB); duplicate logging optional. |
| Fraud / criminal activity | **Not implementing** | Requires domain models and analyst workflow not in course scope. |
| Suspicious / unexpected behavior | **Partially implement** | Covered indirectly by **failed trades** and **auth failures**. |
| Modifications to configuration | **Not implementing** | Config via env files; operational concern. |
| Application code / memory changes | **Not implementing** | Host integrity monitoring, not app logging. |

---

## 3. Event attributes

Each record should support monitoring and analysis. PortfolioLab will use a **single JSON object per line** with the following mapping to the cheat sheet’s **when / where / who / what** model.

### 3.1 When

| Attribute (cheat sheet) | Decision | PortfolioLab field / notes |
|-------------------------|----------|----------------------------|
| **Log date and time** (international format) | **Implement** | `ts` — ISO 8601 UTC (e.g. `2026-04-10T18:00:00.000Z`). |
| **Event date and time** (may differ from log time) | **Not implementing** | Single web request timeline; event time equals log time for HTTP-handled events. |
| **Interaction identifier** (Note A) | **Implement** | `request_id` — UUID fragment in `g`, ties all lines for one request. |

### 3.2 Where

| Attribute (cheat sheet) | Decision | PortfolioLab field / notes |
|-------------------------|----------|----------------------------|
| **Application identifier** (name and version) | **Implement** | `app` = `PortfolioLab`; `app_version` from config `APP_VERSION` (default `1.0`, overridable via env). |
| **Application address** (host, IP, port) | **Partially implement** | Optional `host` from `request.host` if available; may omit behind reverse proxy without `X-Forwarded-*` trust config. |
| **Service** (name and protocol) | **Partially implement** | `service` = `flask` or implicit via `app` field. |
| **Geolocation** | **Not implementing** | No GeoIP dependency; would add latency and privacy review. |
| **Window/form/page** (URL, HTTP method) | **Implement** | `path`, `method` from Flask `request`. |
| **Code location** (module/script) | **Partially implement** | `component` string set by caller (e.g. `auth.login`, `trade.execute`, `admin.users`). |

### 3.3 Who

| Attribute (cheat sheet) | Decision | PortfolioLab field / notes |
|-------------------------|----------|----------------------------|
| **Source address** | **Implement** | `remote_addr` from `request.remote_addr` (trust only after reverse-proxy hardening if used). |
| **User identity** | **Implement** | `user_id` integer when `current_user.is_authenticated`; omit when anonymous. **Do not** log email/username in security lines by default. |

### 3.4 What

| Attribute (cheat sheet) | Decision | PortfolioLab field / notes |
|-------------------------|----------|----------------------------|
| **Type of event** (Note B) | **Implement** | `event_type` — short stable code (e.g. `auth.login.success`, `auth.login.fail`, `trade.submit.fail`). |
| **Severity** (Note B) | **Implement** | `severity` — `info`, `warning`, `error` (documented enum). |
| **Security-relevant flag** | **Implement** | `security_relevant`: `true` for all lines in this stream (stream is security-only). |
| **Description** | **Implement** | `description` — short fixed English phrase; optional `reason_code` for machine parsing. |

### 3.5 Additionally consider recording (cheat sheet)

| Attribute | Decision | Notes |
|-----------|----------|-------|
| Secondary time source (e.g. GPS) | **Not implementing** | N/A for server web app. |
| **Action** | **Implement** | `action` — e.g. `login`, `register`, `trade`, `admin_set_active`. |
| **Object** | **Implement** | `object` — e.g. `user:123`, `symbol:AAPL` (no PII). |
| **Result status** | **Implement** | `result` — `success` / `fail`. |
| **Reason** | **Implement** | `reason_code` on every line for machine parsing; optional `reason` — sanitized short string (e.g. trade/quote errors) — no stack traces in this stream. |
| **HTTP status code** | **Implement** | `http_status` set on every emitted event at the call site (including redirects where we log). |
| **Request headers / User-Agent** | **Partially implement** | `user_agent` truncated (e.g. 120 chars). **Not** logging full headers. |
| **User type classification** | **Not implementing** | No bot/pen-tester taxonomy in app. |
| **Analytical confidence** | **Not implementing** | Overkill for course scope. |
| **Responses to user / app actions** | **Partially implement** | Encode in `result` + `http_status` where applicable. |
| **Extended details** (stack trace, bodies) | **Not implementing** | Violates minimal-data and secret-exposure rules. |
| **Internal / external classifications** (SCAP, CAPEC) | **Not implementing** | Enterprise SOC integration; defer. |

### 3.6 Note A (interaction identifier)

**Implement:** `request_id` on every line for a request; all validation/trade log lines for that request share the same id.

### 3.7 Note B (consistent classification)

**Implement:** Documented enum for `severity` and naming convention for `event_type` (`domain.entity.outcome`). **Not implementing** organization-wide taxonomy beyond this app.

### 3.8 Data to exclude (cheat sheet — applied to event payload)

| Exclusion rule | Decision |
|----------------|----------|
| Never log without **legal** basis / consent where required | **Implement** — only operational security events; no employee monitoring. |
| Do not exclude events from “known” automated users entirely | **Not implementing** — no classification flags in v1; can add `client_class` later. |
| Do **not** record directly: source code, session IDs, tokens, sensitive PII, passwords, connection strings, keys, PAN, illegal-to-collect data, opted-out data | **Implement** — hard rule for implementation. |
| Sometimes special handling: file paths, internal hostnames, non-sensitive PII | **Implement** — avoid paths/hostnames in v1; no names/emails in security lines. |

---

## References

- OWASP Cheat Sheet Series: [**Logging Cheat Sheet**](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- OWASP Top 10 Proactive Controls: [**C9: Implement Security Logging and Monitoring**](https://top10proactive.owasp.org/the-top-10/c9-security-logging-and-monitoring/)
- Related: OWASP guidance on [**Log Injection**](https://cheatsheetseries.owasp.org/cheatsheets/Log_Injection_Cheat_Sheet.html) (mitigated via `sanitize_free_text` and avoiding secrets in payloads)
