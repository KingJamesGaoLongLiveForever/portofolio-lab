# Sprint 6 Status Report

## Project Information

- Project: `PortfolioLab`
- Sprint: `Sprint 6`
- Focus this week: `Testing, CI reliability, security logging, and final stabilization`
- Weekly meeting time: `Wednesday at 6:00 PM`

## Sprint Goal

The primary goal of Sprint 6 was to shift PortfolioLab from feature expansion into final hardening work. After the major analysis, reporting, and admin features from Sprint 5 were added, this sprint focused on making the application more reliable for evaluation and demonstration. The team prioritized improving automated test coverage, removing CI failures caused by external dependencies, and adding security-oriented logging so important user and admin actions are recorded more clearly.

This sprint was also intended to reduce the gap between a project that works mainly on a developer machine and a project that can run more predictably in the course environment. Rather than introducing many new screens, the team focused on stability, reproducibility, and security-minded cleanup.

## GitLab Issues

This sprint focused on final-quality improvements, especially around tests, CI compatibility, and logging.

### Issues Opened

- `Add OWASP-aligned security logging for important auth and admin events`
- `Create security logging design documentation`
- `Stub market-data dependencies in tests so CI does not rely on live APIs`
- `Fix GitLab CI environment issues for yfinance and curl_cffi on slim runners`
- `Pin numerical dependencies for Duke runners without x86-64-v2 support`
- `Stabilize app tests for registration, login, trading, reports, and admin flows`

### Issues Closed

- `Create security logging design documentation`
- `Add OWASP-aligned security logging for important auth and admin events`
- `Stub market-data dependencies in tests so CI does not rely on live APIs`
- `Fix GitLab CI environment issues for yfinance and curl_cffi on slim runners`
- `Pin numerical dependencies for Duke runners without x86-64-v2 support`

## Work Division

Sprint 6 work was divided around release-readiness tasks rather than new screen ownership.

- `Chenhan Gao (cg402)`: Implement security logging, improve test isolation, and fix CI compatibility problems on Duke runners
- `Michael Shen (mrs177)`: Propose the OWASP log design and help define what events should be captured for review
- `Chendi Zhao (cz240)`: Support validation of dashboard and analytics behavior after test and CI changes
- `Janson Xu (zx159)`: Support deployment and environment-readiness checks so the project remains demo-friendly
- `Zehuan Zhong (zz417)`: Help review end-to-end product continuity and ensure the final user flow remains aligned with the educational purpose of the app

## Updated Project Artifacts

This sprint produced updates to the security, testing, and CI layers of the repository.

### Updated or Added Artifacts

- `docs/log_design.md`
- `portfoliolab/security_logging.py`
- `portfoliolab/auth/routes.py`
- `portfoliolab/routes/main.py`
- `portfoliolab/routes/admin.py`
- `.gitlab-ci.yml`
- `requirements.txt`
- `tests/test_app.py`
- `tests/test_security_logging.py`

These artifacts are important because they improve the reliability and reviewability of the project. The repository now has clearer logging expectations, better automated coverage for important flows, and CI behavior that is less dependent on live external services or machine-specific CPU support.

## Weekly Meeting

The team held its regular weekly meeting on Wednesday at 6:00 PM. During the meeting, members discussed the fact that the project had already reached a strong level of user-facing functionality, so the highest-priority work should now focus on stability and final submission quality. The team reviewed failing or fragile areas in testing, talked about how to avoid dependence on live Yahoo Finance responses in CI, and aligned on the need for security logging that better reflects OWASP-style audit expectations for authentication, trading, and admin actions.

## Sprint Review

During Sprint 6, the team made important progress on hardening PortfolioLab for evaluation. One major result was the addition of an OWASP-aligned security logging design and implementation. The repository now includes a dedicated logging module and route-level integration so important actions, especially around authentication and admin behavior, can be recorded in a more structured way.

Another major result was the improvement of automated testing and CI reliability. The team updated the app tests so they no longer depend on live market-data calls during CI runs. Instead, key yfinance and Yahoo-related behaviors are stubbed in tests, which makes the pipeline more deterministic and reduces failures caused by external API access or network variability.

The team also improved GitLab CI compatibility in the Duke environment. This included adding the system packages needed for yfinance and curl-related dependencies on slim images and pinning `numpy` and `pandas` versions to avoid CPU feature issues on course runners. Compared with Sprint 5, this sprint delivered fewer new product features, but it substantially improved the project's stability, security posture, and readiness for final review.

## Sprint Retrospective

One success this sprint was that the team focused on the right type of work for the current stage of the project. Adding more features would have provided less value than making the current system easier to test, run, and explain. Another success was reducing external dependency risk in the test suite, since fragile CI behavior could have made the project appear less complete than it actually is.

One challenge this sprint was that much of the work was infrastructural and therefore less visible in the interface. Security logging, dependency pinning, and CI fixes do not change the look of the product, but they still require careful reasoning and verification. Another challenge was balancing course-environment constraints with the technologies already used in the repository, especially where third-party data libraries behaved differently across machines.

## Sprint Planning

For the next sprint, the team plans to focus on final submission readiness and bug fixing. The main priorities are:

- run full end-to-end checks on registration, login, dashboard, trading, reports, and admin flows
- address any remaining edge cases found during TA review or final testing
- confirm deployment and demo instructions are accurate and easy to follow
- keep documentation aligned with the final repository behavior
- prepare the project for final presentation and submission packaging

## Additional Comments

Sprint 6 was primarily a stabilization sprint. While it added less visible user-facing functionality than the previous sprint, it played an important role in making PortfolioLab easier to evaluate, more predictable in CI, and more defensible from a security and software-quality perspective. At this stage, the main risk is not missing major features, but making sure the finished system is consistent, well-tested, and clearly documented for graders and reviewers.
