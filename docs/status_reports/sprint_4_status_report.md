# Sprint 4 Status Report

## Project Information

- Project: `PortfolioLab`
- Sprint: `Sprint 4`
- Focus this week: `Core trading preparation, database structure updates, and backend integration support`
- Weekly meeting time: `Wednesday at 6:00 PM`

## Sprint Goal

The primary goal of Sprint 4 was to begin work on our Week 2 objectives from the development plan (shared and discussed with the TA). This included preparing the database structure needed for trading-related functionality, supporting the backend foundations for later buy and sell logic, and continuing progress toward a more connected product experience. The sprint was also intended to help the team move beyond isolated screen work by improving how the implemented pages connect to application logic and stored data.

In addition, the team addressed an issue from the previous sprint involving the connection between Screens 1-3 and the backend. Resolving that issue improved the continuity of the landing, registration, and login flow and gave the team a more stable base for later work.

## GitLab Issues

This sprint focused on early backend preparation and on making the existing interface work more coherently with the application structure.

### Issues Opened

- `Create new DB tables and migrate to SQLAlchemy`
- `Refactor and reorganize backend logic`
- `Configure VCM deployment`
- `Prepare dashboard data structure for later portfolio metrics`
- `Design prototypes for screen 7`

### Issues Closed

- `Create new DB tables and migrate to SQLAlchemy`
- `Design prototypes for screen 7`

## Work Division

Sprint 4 work was divided to support the Week 2 development goals while still following the team’s broader screen ownership structure.

- `Chenhan Gao (cg402)`: Refactor and reorganize backend logic, and support cleaner integration across implemented pages
- `Michael Shen (mrs177)`: Create new database tables and migrate application models to SQLAlchemy
- `Chendi Zhao (cz240)`: Prepare dashboard-related structure for later portfolio analysis work
- `Janson Xu (zx159)`: Configure VCM deployment and support environment setup
- `Zehuan Zhong (zz417)`: Design prototypes for Screen 7 and support continuity across the authenticated product flow

## Updated Project Artifacts

This sprint produced updates to both the implementation layer and the supporting submission materials.

### Updated or Added Artifacts

- `app.py`
- `static/css/base.css`
- `static/css/home.css`
- `static/js/home.js`
- `models.py`

These artifacts are important because they reflect continued progress toward a more structured application, with clearer backend organization, improved styling support, and stronger preparation for database-backed functionality.

## Weekly Meeting

The team held its regular weekly meeting on Wednesday at 6:00 PM. During the meeting, members reviewed the current state of implementation, discussed how the Week 2 backend requirements should be approached without disrupting the work already completed on earlier screens, and talked through the need to keep the application consistent across contributions from different team members. The team also discussed the issue with connecting Screens 1-3 to the backend properly and agreed on the fixes needed to make that early user flow behave more reliably.

## Sprint Review

During Sprint 4, the team made limited but important progress on the technical foundation of PortfolioLab. This sprint was less focused on major new user-facing features and more focused on preparing the backend and data structure needed for later development.

One important result this week was progress on the database layer needed for future trading functionality. The team also continued reorganizing parts of the backend so later features can be added more cleanly. In addition, the issue affecting the backend connection for Screens 1-3 was resolved, which improved the continuity of the early user flow.

Compared with the previous sprint, this week involved more foundational work and less visible interface progress. Even so, that work was still useful because it supports later implementation of trading, dashboard, and transaction history features.

## Sprint Retrospective

One success this sprint was making progress on technical setup work that is necessary for later functionality, even if it is not highly visible in the interface. Another success was resolving the backend integration issue for Screens 1-3, since that problem affected the realism of the application flow.

One challenge this sprint was that the team did not complete a large amount of visible product work. Much of the effort went toward setup, organization, and resolving integration issues rather than producing major new screens or interactions. Another challenge was making sure backend changes remained aligned with the original screen plans and division of responsibilities across the team.

## Sprint Planning

For the next sprint, the team plans to continue building on this technical foundation and connect more of the product to live data and application logic. The main priorities are:

- continue implementing backend support for buy and sell workflows
- connect dashboard elements to portfolio and account data
- prepare transaction history functionality for smoother integration
- keep the application structure organized as later screens are developed
- continue improving deployment and overall product continuity

## Additional Comments

At this stage, PortfolioLab is still in the process of transitioning from prototype-driven work to a more fully connected application. Sprint 4 did not produce as much visible progress as some earlier work, but it did help address technical issues that would otherwise block later development. The main concern going forward is making sure the remaining implementation work builds steadily on this foundation while still producing enough visible functionality for the final deliverables.