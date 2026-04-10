# Sprint 5 Status Report

## Project Information

- Project: `PortfolioLab`
- Sprint: `Sprint 5`
- Focus this week: `Stock analysis, portfolio analytics, admin reporting, and deployment readiness`
- Weekly meeting time: `Wednesday at 6:00 PM`

## Sprint Goal

The primary goal of Sprint 5 was to carry out the Week 3 objectives from the development plan (shared and discussed with the TA). This sprint focused on the analysis and reporting layer of PortfolioLab, including the stock analysis experience, portfolio-level dashboard analytics, and admin or report views that make the application feel more like a connected trading product instead of a collection of separate screens.

In parallel, the team continued improving deployment readiness and backend support for these newer features. Although the development plan originally assumed a PostgreSQL stack, the current repository still reflects a SQLite-based implementation, so database migration remained an opened issue while the team prioritized visible Week 3 functionality and overall product continuity.

## GitLab Issues

This sprint focused on translating the Week 3 analysis and reporting requirements into working product features while also tracking one remaining infrastructure issue.

### Issues Opened

- `Migrate database system to PostgreSQL`
- `Build Stock Analysis Page`
- `Implement portfolio analytics dashboard`
- `Add admin cross-account analysis and user management views`
- `Set up reports export and deployment-ready infrastructure`
- `Integrate glossary tooltips and risk guidance across analysis screens`

### Issues Closed

- `Build Stock Analysis Page`
- `Implement portfolio analytics dashboard`
- `Add admin cross-account analysis and user management views`

## Work Division

Sprint 5 work was divided to support the Week 3 goals while still following the team’s broader screen ownership structure and screen-based responsibilities.

- `Chenhan Gao (cg402)`: Add admin cross-account analysis and user management views, and support their integration with the broader product flow
- `Michael Shen (mrs177)`: Build Stock Analysis Page and support the presentation of trading risk metrics for informed decisions
- `Chendi Zhao (cz240)`: Implement portfolio analytics dashboard and connect dashboard views to portfolio-level metrics
- `Janson Xu (zx159)`: Set up reports export and deployment-ready infrastructure so reporting and demo workflows are easier to support
- `Zehuan Zhong (zz417)`: Integrate glossary tooltips and risk guidance across analysis screens so the platform's educational features stay visible within the Week 3 workflow

## Updated Project Artifacts

This sprint produced updates to both the implementation layer and the supporting deployment or reporting materials.

### Updated or Added Artifacts

- `portfoliolab/services/analysis_service.py`
- `portfoliolab/services/trade_context_service.py`
- `portfoliolab/services/portfolio_analytics_service.py`
- `portfoliolab/services/reports_service.py`
- `portfoliolab/services/admin_service.py`
- `templates/trade.html`
- `templates/dashboard.html`
- `templates/reports.html`
- `templates/admin/analysis.html`
- `deploy/VCM.md`

These artifacts are important because they show clear progress on the core Week 3 deliverables: stock analysis, portfolio analytics, reporting, admin insight, and deployment preparation that make the application more complete and easier to demonstrate.

## Weekly Meeting

The team held its regular weekly meeting on Wednesday at 6:00 PM. During the meeting, members reviewed how much of the Week 3 plan had already been translated into the current repository, discussed how the stock analysis page and portfolio analytics dashboard should present risk metrics clearly, and aligned on how reports and admin views fit into the overall product flow. The team also discussed deployment readiness and the longer-term need to migrate from the current SQLite implementation to PostgreSQL so that later infrastructure work remains consistent with the original development plan.

## Sprint Review

During Sprint 5, the team made more visible progress on the Week 3 feature set of PortfolioLab. This sprint was centered on analytical and reporting functionality rather than only technical preparation, which made the product feel substantially closer to the intended educational trading experience described in the project plan.

One important result this week was the development of the stock analysis experience, which combines ticker lookup, market context, and risk-oriented metrics into a screen that better supports informed decisions. The team also extended the dashboard into portfolio analysis, adding a more meaningful view of performance and comparative insight instead of limiting the dashboard to basic account information.

Another important result was the addition of reports and admin-oriented functionality that improves both product realism and demo readiness. Compared with the previous sprint, this week produced more user-facing progress and stronger alignment with the Week 3 plan, though the database migration target from the original stack still remains open for future work.

## Sprint Retrospective

One success this sprint was that the team delivered more of PortfolioLab's analytical identity, especially through the stock analysis page and the portfolio analytics additions on the dashboard. Another success was expanding reports and admin functionality in a way that made the product feel more like a coherent trading platform rather than only a sequence of screens.

One challenge this sprint was balancing visible Week 3 feature delivery with the infrastructure expectations in the original plan, particularly the unresolved migration to PostgreSQL. Another challenge was coordinating analytics, reporting, and deployment work across multiple contributors while keeping the interface, backend logic, and documentation consistent.

## Sprint Planning

For the next sprint, the team plans to shift from major Week 3 feature development toward testing, stabilization, and submission readiness. The main priorities are:

- expand automated tests across registration, login, dashboard, trading, and reports flows
- add better coverage for edge cases such as invalid tickers, overspending, overselling, and double-submit behavior
- wire CI/CD so the test suite runs automatically on each commit
- verify security and admin checks, including disabled-account handling and protection on all admin routes
- complete final bug fixes, document TA review progress, and prepare the project for final submission

## Additional Comments

At this stage, PortfolioLab has moved well beyond prototype-driven work and now includes many of the Week 3 capabilities that define its educational value. The main concern going forward is not lack of visible functionality, but making sure the implementation is tested, stable, and documented clearly enough for evaluation. In particular, the team will need to manage the gap between the original PostgreSQL-oriented plan and the repository's current SQLite-based implementation while still presenting a polished final product.