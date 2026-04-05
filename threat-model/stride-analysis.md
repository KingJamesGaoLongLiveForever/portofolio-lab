# STRIDE Analysis

In this section, we identified 12 threats for `big-bucks`. We made sure to cover every STRIDE category at least once. For each threat, we included the actor, the attack, the impact, and at least one mitigation.

## 2. What Can Go Wrong?

### Threat Table

| ID | STRIDE | DFD Element | Actor | Threat and Attack | Impact | Mitigation | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S-1 | Spoofing | Browser -> Auth Routes | External attacker | An attacker could try credential stuffing or repeated password guessing on `/login` because we do not currently see rate limiting, account lockout, or MFA in the app. | This could let the attacker log in as another user and view or change that user's portfolio data. | Add rate limiting, temporary lockout/backoff, suspicious login monitoring, and optional MFA. | Mitigate |
| S-2 | Spoofing | Session boundary | External attacker | If the app is deployed with the fallback `dev-secret-key`, an attacker may be able to forge Flask session cookies and pretend to be a logged-in user. | This could lead to account takeover and unauthorized trades. | Require a strong environment-based `SECRET_KEY`, fail closed outside development, rotate secrets, and expire old sessions. | Mitigate |
| T-1 | Tampering | Browser -> Trade Route | Malicious authenticated user | A logged-in user can edit the POST request to `/trade` and send any `price` value they want, because the backend currently trusts the client-submitted execution price. | This could create fake gains or losses and damage the accuracy of portfolio data. | Validate or fetch the execution price on the server side instead of trusting the browser. | Mitigate |
| T-2 | Tampering | SQLite Database | Local attacker | Someone with access to the host machine could directly modify the SQLite database file and change balances, holdings, or user records. | This would break the integrity of the system and possibly let someone alter another user's account. | Restrict file permissions, use backups, monitor file integrity, and use a stronger managed database in production. | Mitigate |
| R-1 | Repudiation | Auth and Trade Routes | Authenticated user | Right now the system stores normal business records, but it does not appear to keep a strong audit trail for actions like login, logout, registration, and trade submission. A user could deny making a sensitive action. | It would be hard for the team to investigate incidents or resolve disputes. | Add audit logging with timestamp, user ID, source IP, user agent, action, and result. | Mitigate |
| R-2 | Repudiation | Trade Route / Market Data Service | Authenticated user | Trade records do not seem to save which quote source or validation context was used at execution time, so a user could later claim the system used the wrong market data. | The team would have trouble proving what happened during the transaction. | Save quote source, quoted price, and validation details with each trade record. | Mitigate |
| I-1 | Information Disclosure | Auth Routes | External attacker | The app returns different error messages for missing accounts, bad passwords, and duplicate usernames or emails. This makes user enumeration easier. | Attackers can learn which users exist and target them more effectively. | Use generic authentication messages and consistent status behavior, plus rate limiting. | Mitigate |
| I-2 | Information Disclosure | Config / Host storage | External attacker or local attacker | Sensitive data in `.env` or the local SQLite database could be exposed if the machine, repo, or backup copies are mishandled. | This could leak API keys, emails, holdings, and transaction history. | Keep secrets out of version control, protect backups, minimize stored sensitive data, and use secret management where possible. | Mitigate |
| D-1 | Denial of Service | `/api/quote` and `/trade` GET | External attacker | An attacker could spam quote and news requests so the app repeatedly calls outside services and uses up CPU, network, or API quotas. | This could make the quote and trade pages slow or unavailable. | Add caching, per-IP/per-user rate limiting, and limits on outgoing requests. | Mitigate |
| D-2 | Denial of Service | External provider boundary | Third-party outage or attacker | If Yahoo Finance, Alpha Vantage, or Google News becomes slow or unavailable, parts of the app could also become slow or fail. | Users may not be able to load market data or complete the normal trading workflow smoothly. | Keep strict timeouts, use cached fallback data, and degrade gracefully when outside services fail. | Mitigate |
| E-1 | Elevation of Privilege | Browser -> State-changing routes | External attacker | We do not see CSRF protection on state-changing requests. A malicious website could trick a logged-in user's browser into submitting a trade or triggering logout. | The attacker would be abusing the victim's authenticated privileges. | Add CSRF tokens, make logout a POST action, and use stricter cookie settings like `SameSite`. | Mitigate |
| E-2 | Elevation of Privilege | Browser DOM / External news flow | External provider or attacker controlling upstream content | News returned from `/api/quote` is inserted into the page using `innerHTML`. If a malicious feed item contains script-like content, it may lead to XSS in an authenticated session. | This could let an attacker run code in the user's browser and act with that user's privileges. | Render untrusted text with `textContent`, sanitize external content, validate URLs, and add a Content Security Policy. | Mitigate |

## Mitigation Notes

### Existing Controls Already Present

- Passwords are hashed with `bcrypt`.
- Authenticated pages require login.
- SQLite queries use parameterized statements instead of string-built SQL.
- Trade validation already checks positive quantity, positive price, enough cash for buys, and enough holdings for sells.
- External HTTP requests already use timeouts and fallback behavior.

### Highest-Priority Fixes

1. Remove the default secret key risk and harden session settings.
2. Add CSRF protection to state-changing routes.
3. Stop trusting the client-submitted trade price.
4. Safely render external news content to prevent XSS.
5. Add rate limiting and generic authentication error messages.

## Test Cases We Should Write

- Verify requests with missing or invalid CSRF tokens are rejected.
- Verify the app does not allow a weak or default `SECRET_KEY` in production.
- Verify `/login` does not reveal whether an account exists.
- Verify `/trade` rejects manipulated client-side prices.
- Verify external quote and news data is escaped before being inserted into the page.
- Verify rate limiting works for `/login` and `/api/quote`.
- Verify security-sensitive actions create audit logs.
