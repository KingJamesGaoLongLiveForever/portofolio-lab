# Review Questions

## 4. Did We Do a Good Job?

### What Are We Working On?

**Can we see where all the data goes and who uses it?**  
Yes. Our DFD shows the browser, Flask routes, portfolio service, repository layer, SQLite database, and external quote/news providers. It also shows who is interacting with the system and where the data is being sent.

**Do we see the processes that move data from one data store to another?**  
Yes. We showed the main trading flow from the browser to the Flask routes, then to the portfolio service and repository, and finally into the SQLite database where balances, holdings, and transactions are stored.

**Does the diagram show all the trust boundaries, such as where different accounts interact?**  
Yes. We marked the boundaries between the browser and the app, the app and session state, the app and database, and the app and external providers.

**Can we look at the diagram and see exactly where the software will make a security decision?**  
Yes. The diagram makes it clear where login happens, where authenticated routes are enforced, where trades are validated, and where external data is trusted by the system.

**Does the diagram reflect the current or planned reality of the software?**  
Yes. It matches the current codebase: one Flask app, one SQLite database, Flask-Login sessions, and external integrations for quote and news data.

### What Can Go Wrong?

**Have we looked at each element of the diagram?**  
Yes. We reviewed the browser, auth routes, main routes, market data service, repository layer, SQLite database, and external services.

**Have we looked for each of the STRIDE threats?**  
Yes. Our table includes at least one threat for each STRIDE category: Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, and Elevation of Privilege.

**For each threat, can we describe the actor, the attack, and the impact?**  
Yes. For every threat we wrote down who the actor is, what the attack would look like, and why it matters.

### What Are We Going To Do About It?

**Is there a proposed/planned/implemented mitigation to address each threat?**  
Yes. Every threat in our list includes at least one mitigation. We did not leave any threat without a response.

**Are there test cases we should write?**  
Yes. Some of the most useful tests would be:

- CSRF rejection tests for state-changing routes
- Tests for stronger secret-key/session configuration
- Authentication tests that prevent user enumeration
- Trade validation tests for manipulated prices
- XSS-safe rendering tests for external news content
- Rate-limiting tests for `/login` and `/api/quote`
- Audit-log tests for security-sensitive actions

## Overall Assessment

We think this threat model does a good job because it is based on the actual `big-bucks` architecture instead of a generic web-app checklist. The biggest remaining gap is that some of the mitigations are still proposed rather than already implemented. The highest-priority fixes are CSRF protection, better session hardening, safer rendering of external news, and server-side validation of trade prices.
