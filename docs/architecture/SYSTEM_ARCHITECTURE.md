# PortFlow — System Architecture

**Project:** PortFlow  
**Document:** System Architecture Specification  
**Version:** 1.0  
**Status:** Proposed  
**Target Demonstration:** 5 January 2027

---

# 1. Architecture Overview

PortFlow is a full-stack, web-based dry-port and freight-terminal management system designed as an academic operational simulation.

The application models the operational journey of imported freight, from arrival and registration through customs processing, inspection, financial settlement, warehousing, security verification, and final gate release.

The system will use a **modular Django monolith** architecture.

A single Django application deployment will contain multiple logically separated applications. Each application will own a specific business domain while sharing the same database and authentication system.

The architecture prioritizes:

- Clear separation of responsibilities.
- Reliable business workflows.
- Secure role-based access control.
- Consistent data and transaction management.
- Maintainable application structure.
- Testable business rules.
- A demonstrable end-to-end operational workflow.

PortFlow is an academic simulation. It does not directly connect to live customs, banking, railway, scanner, or government infrastructure.

# 2. Architecture Style

## 2.1 Selected Architecture

**Modular Monolithic Architecture**

The system will be deployed as one Django application, organized into independent Django apps.

Each app will contain its own models, views, forms, URLs, admin configuration, and related business logic where appropriate.

Cross-module operations will be coordinated through service functions rather than unrestricted direct manipulation of another module's data.

## 2.2 Why a Modular Monolith?

A modular monolith is selected because:

1. Django provides a mature application framework.
2. A single deployment is easier to develop and demonstrate.
3. Shared database transactions simplify operational workflows.
4. Authentication and permissions can be centralized.
5. Modules can remain logically independent.
6. It avoids unnecessary distributed-system complexity.
7. It is appropriate for the project's development timeline.

## 2.3 Architecture Diagram

```mermaid
flowchart TB
    U[System Users] --> B[Browser]
    B --> P[Presentation Layer]

    P --> A[Django Application]

    A --> AUTH[Accounts and RBAC]
    A --> OPS[Operations]
    A --> CUS[Customs]
    A --> FIN[Finance]
    A --> YARD[Yard and Warehouse]
    A --> SEC[Security and Gate]
    A --> REP[Reports and Analytics]
    A --> ML[Risk Assessment]

    AUTH --> S[Business Service Layer]
    OPS --> S
    CUS --> S
    FIN --> S
    YARD --> S
    SEC --> S
    REP --> S
    ML --> S

    S --> ORM[Django ORM]
    ORM --> DB[(PostgreSQL)]

    S --> AUD[Audit Logging]
    S --> DOC[Document Generation]
```

# 3. High-Level System Layers

PortFlow is divided into the following logical layers.

## 3.1 Presentation Layer

Responsible for user interaction.

Technologies:

- Django Templates
- HTML5
- CSS3
- Bootstrap 5
- Vanilla JavaScript
- Chart.js

Responsibilities:

- Display dashboards.
- Render operational tables.
- Present forms and validation errors.
- Display container status and progress.
- Provide role-specific navigation.
- Show notifications and warnings.
- Display reports and analytics.

Templates must not contain critical business rules.

## 3.2 Application Layer

Implemented through Django views, forms, URL configurations, and application-specific components.

Responsibilities:

- Receive HTTP requests.
- Authenticate and authorize users.
- Validate incoming data.
- Call the appropriate business services.
- Handle successful and unsuccessful operations.
- Return rendered templates or appropriate responses.

Views should remain relatively thin.

## 3.3 Business Service Layer

Contains important operational rules and multi-step business operations.

Examples:

- Registering an incoming container.
- Creating a customs declaration.
- Calculating applicable duties.
- Recording inspection results.
- Allocating a warehouse location.
- Creating a payment record.
- Evaluating release eligibility.
- Generating a gate pass.
- Recording container exit.

Services are used to keep business logic reusable, testable, and independent from presentation code.

## 3.4 Data Access Layer

Implemented using Django ORM and model definitions.

Responsibilities:

- Database queries.
- Relationships between entities.
- Database constraints.
- Model validation.
- Query optimization.
- Consistent data persistence.

PostgreSQL is the selected primary database.

## 3.5 Supporting Services

Supporting capabilities include:

- Machine-learning risk assessment.
- PDF document generation.
- Audit logging.
- Report generation.
- Data import and export.
- Dashboard analytics.

# 4. Proposed Django Application Structure

The following structure is the proposed logical organization.

```text
PortFlow/
│
├── config/
│   ├── settings/
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── apps/
│   ├── accounts/
│   ├── core/
│   ├── customers/
│   ├── transport/
│   ├── cargo/
│   ├── yard/
│   ├── customs/
│   ├── inspections/
│   ├── finance/
│   ├── warehouse/
│   ├── security/
│   ├── documents/
│   ├── risk/
│   ├── notifications/
│   ├── reports/
│   └── audit/
│
├── templates/
├── static/
├── media/
├── fixtures/
├── scripts/
├── tests/
├── docs/
├── manage.py
├── requirements.txt
└── .env.example
```

This is a proposed structure. The final app boundaries will be reviewed against the database design and implementation scope before creating Django apps.

# 5. Application Responsibilities

## 5.1 Accounts

Responsible for:

- Custom user model.
- User authentication.
- User profile information.
- Role assignments.
- Account activation and deactivation.
- Password management.
- Login and logout.
- Access control helpers.

A custom user model must be created before the first database migration.

## 5.2 Core

Responsible for:

- Shared enumerations and constants.
- Common base models.
- Reusable utilities.
- Shared validation helpers.
- Common application configuration.
- Dashboard-independent shared functionality.

## 5.3 Customers

Responsible for:

- Importer records.
- Clearing-agent records.
- Customer contact information.
- Customer business profiles.
- Customer account status.
- Customer-related operational relationships.

## 5.4 Transport

Responsible for:

- Freight trains.
- Train arrivals and departures.
- Railway wagons.
- Truck arrival records.
- Freight manifests.
- Transport assignments.
- Arrival documentation.

## 5.5 Cargo

Responsible for:

- Container registration.
- Container identification.
- Container dimensions and type.
- Declared cargo details.
- Container ownership.
- Container weight information.
- Container lifecycle status.
- Container-to-manifest relationships.

## 5.6 Yard

Responsible for:

- Yard zones.
- Storage locations.
- Container slot allocation.
- Yard movement records.
- Container positioning.
- Yard capacity tracking.

## 5.7 Customs

Responsible for:

- Customs declarations.
- HS tariff code references.
- Declaration review.
- Customs assessment.
- Customs holds.
- Customs approval or rejection.
- Customs supervisor decisions.

The system will simulate customs processes and will not claim to perform live government clearance.

## 5.8 Inspections

Responsible for:

- Physical inspection records.
- Inspection assignments.
- Inspection checklists.
- Inspection findings.
- Simulated X-ray examination records.
- Inspection outcomes.
- Inspection holds and follow-up requirements.

## 5.9 Finance

Responsible for:

- Duty calculations.
- Tax and charge calculations.
- Customer invoices.
- Payment records.
- Payment verification.
- Outstanding balances.
- Financial clearance status.

Financial calculations must use decimal arithmetic rather than floating-point arithmetic.

## 5.10 Warehouse

Responsible for:

- Warehouse locations.
- Storage allocation.
- Inventory custody records.
- Warehouse handling records.
- Dispatch authorization.
- Warehouse release confirmation.

## 5.11 Security

Responsible for:

- Security checks.
- Gate-pass management.
- Vehicle and driver records where required.
- Exit authorization.
- Gate entry and exit records.
- Final release verification.

Security must not independently bypass customs, financial, inspection, or warehouse holds.

## 5.12 Documents

Responsible for:

- Gate passes.
- Cargo receipts.
- Inspection reports.
- Invoices.
- Clearance summaries.
- Printable operational documents.
- PDF generation.

## 5.13 Risk

Responsible for:

- Risk indicators.
- Rule-based risk evaluation.
- Machine-learning risk prediction.
- Risk scores.
- Risk explanations.
- Risk assessment history.

Risk assessment assists human decision-making. It cannot independently approve customs clearance or authorize container release.

## 5.14 Notifications

Responsible for:

- In-application notifications.
- Operational alerts.
- Clearance status notifications.
- Payment reminders.
- Inspection assignment notifications.
- Hold and release notifications.

## 5.15 Reports

Responsible for:

- Operational dashboards.
- Container statistics.
- Customs performance summaries.
- Financial summaries.
- Yard utilization.
- Inspection statistics.
- Historical reports.
- CSV and PDF exports where appropriate.

## 5.16 Audit

Responsible for:

- Recording important user actions.
- Tracking operational state changes.
- Recording relevant before-and-after values.
- Recording timestamps and responsible users.
- Supporting accountability and investigation.

Audit history should not be casually editable or deletable through ordinary application interfaces.

# 6. Request Processing Lifecycle

A typical request follows this sequence:

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant View
    participant Form
    participant Service
    participant Database

    User->>Browser: Submit operation
    Browser->>View: HTTP request
    View->>View: Authenticate and authorize
    View->>Form: Validate submitted data
    Form-->>View: Validated data
    View->>Service: Execute business operation
    Service->>Database: Read and validate records
    Service->>Database: Save changes
    Database-->>Service: Confirmation
    Service-->>View: Operation result
    View-->>Browser: Response
    Browser-->>User: Updated interface
```

The expected processing sequence is:

1. Receive request.
2. Authenticate the user.
3. Verify role and object-level permissions.
4. Validate submitted data.
5. Execute business rules.
6. Apply database changes.
7. Record important audit events.
8. Return a clear result.

# 7. Business Logic and Service Boundaries

Critical operations must be implemented through dedicated services.

Proposed service modules include:

```text
services/
    container_service.py
    manifest_service.py
    yard_service.py
    customs_service.py
    inspection_service.py
    duty_calculation_service.py
    payment_service.py
    warehouse_service.py
    risk_assessment_service.py
    clearance_service.py
    gate_pass_service.py
    notification_service.py
    reporting_service.py
```

These are logical service boundaries. Their final location may be within individual Django apps.

## 7.1 Service Design Principles

- Keep views thin.
- Keep business rules centralized.
- Avoid duplicate calculations.
- Validate permissions at the service boundary where appropriate.
- Use database transactions for multi-record operations.
- Return clear success or failure results.
- Raise meaningful exceptions for invalid operations.
- Test services independently.

# 8. Container Lifecycle Coordination

The container lifecycle is the central workflow of PortFlow.

A simplified lifecycle is:

```mermaid
flowchart TD
    A[Expected Arrival] --> B[Transport Arrival]
    B --> C[Container Registration]
    C --> D[Yard Allocation]
    D --> E[Customs Declaration]
    E --> F[Risk Assessment]
    F --> G[Inspection Decision]
    G --> H[Inspection if Required]
    H --> I[Duty Assessment]
    I --> J[Payment Verification]
    J --> K[Warehouse Authorization]
    K --> L[Security Verification]
    L --> M{All Release Conditions Met?}
    M -->|No| N[Remain on Hold]
    N --> M
    M -->|Yes| O[Gate Pass Issued]
    O --> P[Exit Recorded]
    P --> Q[Completed]
```

The lifecycle is illustrative. Actual transitions must be controlled by explicit business rules and verified against the container state machine.

# 9. Critical Release Control

## 9.1 Non-Negotiable Release Rule

A container must not leave the terminal unless every applicable release requirement has been satisfied.

The release decision must verify:

- Container identity and operational status.
- Customs approval.
- Required inspection completion.
- No active customs or security hold.
- Financial obligations settled and verified.
- Warehouse authorization.
- Required documentation.
- Final security approval.

## 9.2 Centralized Release Service

A centralized release service will evaluate all release conditions.

Conceptual interface:

```python
def evaluate_release_eligibility(container):
    """
    Evaluate all mandatory release conditions.

    This function does not automatically release
    the container. It returns an eligibility result.
    """
```

The final implementation must:

1. Retrieve the current container and related records.
2. Evaluate every applicable release requirement.
3. Identify outstanding blockers.
4. Return a clear eligibility decision.
5. Prevent gate-pass issuance if any blocker remains.

The gate-pass issuance operation must recheck eligibility rather than relying on an old dashboard status.

## 9.3 No Manual Bypass

Ordinary users must not be able to bypass mandatory release requirements by editing a status field.

Any exceptional administrative correction must be explicitly authorized, validated, and audited. It must not silently override a mandatory legal or operational hold.

# 10. Authentication and Authorization Architecture

PortFlow will use Django authentication with a custom user model.

Role-based access control will determine which functions a user can access.

Proposed roles:

| Role | Primary responsibility |
|---|---|
| Administrator | System configuration and user management |
| Freight Operator | Transport and arrival operations |
| Importer | Own cargo and declaration visibility |
| Clearing Agent | Assigned customer declarations |
| Customs Inspector | Inspection and customs review |
| Customs Supervisor | Customs oversight and decisions |
| Warehouse Manager | Storage and dispatch authorization |
| Financial Officer | Duties, invoices and payments |
| Security Officer | Security checks and gate operations |
| Yard Operator | Yard allocation and movement |

## 10.1 Authorization Principles

- Deny access by default.
- Check permissions on every protected operation.
- Enforce object ownership.
- Restrict access to assigned records.
- Separate read permissions from write permissions.
- Restrict administrative actions.
- Validate role permissions on the server.
- Do not trust hidden buttons or frontend-only restrictions.

## 10.2 Permission Layers

Authorization will be applied through:

1. Authentication checks.
2. Django permissions and groups.
3. Role-specific access helpers.
4. Object-level ownership and assignment checks.
5. Service-level validation for critical operations.

# 11. Database Architecture

PostgreSQL is the primary relational database.

Django ORM will manage database interactions.

The database design will prioritize:

- Referential integrity.
- Appropriate foreign keys.
- Unique constraints.
- Check constraints.
- Useful indexes.
- Consistent timestamps.
- Decimal monetary fields.
- Explicit status choices.
- Transaction safety.

## 11.1 Transaction Management

Use `transaction.atomic()` for operations involving multiple related records.

Examples:

- Container registration with related records.
- Payment recording and invoice balance updates.
- Customs decision and associated hold changes.
- Warehouse allocation.
- Gate-pass issuance.
- Final exit recording.

An operation must not leave partially updated business records if a required database operation fails.

## 11.2 Concurrency Considerations

Where concurrent operations could create inconsistent results, use appropriate database locking and transaction strategies.

Examples include:

- Allocating the same yard slot to multiple containers.
- Recording duplicate payments.
- Issuing multiple active gate passes.
- Releasing a container while a new hold is being recorded.

Use database constraints as an additional safeguard rather than relying exclusively on application checks.

# 12. State Management

Important operational entities will use controlled status values.

Examples:

- Container status.
- Manifest status.
- Customs declaration status.
- Inspection status.
- Invoice status.
- Payment status.
- Warehouse status.
- Gate-pass status.

Status transitions must be explicit.

The application must not allow arbitrary status changes that bypass the required workflow.

Where useful, status changes will be recorded in dedicated history records.

# 13. Audit and Accountability

Important actions must be traceable.

Examples:

- User login and relevant security events.
- Container registration.
- Manifest changes.
- Customs decisions.
- Inspection outcomes.
- Duty calculations.
- Payment verification.
- Hold placement and removal.
- Warehouse authorization.
- Gate-pass issuance.
- Container exit.

An audit record should capture relevant information such as:

- Actor.
- Action.
- Entity type.
- Entity identifier.
- Timestamp.
- Relevant change summary.
- Additional context where appropriate.

Audit logging must avoid storing passwords, authentication secrets, or unnecessary sensitive information.

# 14. Machine Learning Integration

The risk module may use a trained machine-learning model to estimate operational risk.

The model will be integrated as a supporting application service.

Proposed processing:

```mermaid
flowchart LR
    A[Container and Declaration Data] --> B[Feature Preparation]
    B --> C[Risk Model]
    C --> D[Risk Score]
    D --> E[Risk Category]
    E --> F[Human Review]
    F --> G[Operational Decision]
```

Design principles:

- Validate model inputs.
- Handle missing or invalid features.
- Record the model version where applicable.
- Store assessment results and explanations.
- Avoid presenting predictions as guaranteed outcomes.
- Allow authorized staff to review the assessment.
- Never let an ML prediction independently authorize release.

# 15. Reporting Architecture

Reporting will use database queries and aggregation.

Examples:

- Total registered containers.
- Containers awaiting clearance.
- Containers currently on hold.
- Customs processing statistics.
- Inspection outcomes.
- Outstanding financial balances.
- Daily arrivals and exits.
- Yard utilization.
- Average processing duration.

Reporting queries should be optimized to avoid unnecessary database access.

Use appropriate aggregation, filtering, pagination, and query optimization.

# 16. Document Generation

ReportLab will be used for PDF generation where required.

Potential generated documents:

- Container registration receipt.
- Freight arrival summary.
- Customs assessment summary.
- Inspection report.
- Invoice.
- Payment receipt.
- Warehouse dispatch authorization.
- Gate pass.
- Final clearance summary.

Generated documents must use information from verified database records.

# 17. Security Architecture

Security responsibilities include:

- Secure password hashing through Django.
- CSRF protection.
- Server-side validation.
- Authentication and authorization.
- Object-level access checks.
- Secure session configuration.
- Environment-based secrets.
- Safe file upload validation.
- Protection against common web vulnerabilities.
- Restricted administrative operations.
- Auditable critical actions.

Secrets must never be committed to Git.

Production security settings will be reviewed separately before any deployment.

# 18. Error Handling

The system should handle errors consistently.

Examples:

- Invalid form submissions.
- Unauthorized operations.
- Missing records.
- Duplicate records.
- Invalid state transitions.
- Database integrity violations.
- Failed document generation.
- Invalid ML inputs.
- Concurrent update conflicts.

Users should receive understandable messages.

Technical details, stack traces, secrets, and internal database information must not be exposed to ordinary users.

Errors should be logged appropriately for investigation.

# 19. Notifications and Secondary Actions

Notifications may be created after significant business events.

Examples:

- New container registered.
- Inspection assigned.
- Customs declaration approved.
- Payment verified.
- Hold placed.
- Warehouse authorization completed.
- Gate pass issued.

Critical business operations must not depend on a notification successfully being delivered.

Where secondary actions are triggered after database commits, use appropriate transaction commit hooks.

Django signals may be used for genuinely secondary and loosely coupled actions, but not as the primary location for critical business workflows.

# 20. External Integration Boundaries

The academic version will simulate external operational dependencies.

| External system | Academic implementation |
|---|---|
| Government customs system | Simulated customs workflow |
| WeBOC | No live integration |
| Pakistan Single Window | No live integration |
| Bank payment gateway | Simulated payment verification |
| Railway tracking | Internal transport records |
| Physical X-ray scanner | Recorded simulated inspection |
| Live weighbridge | Manually recorded sample readings |
| GPS tracking | Not required for initial scope |

The application must clearly distinguish simulated data from real external verification.

# 21. Performance and Scalability

The application will initially target a local academic demonstration.

Performance practices include:

- Database indexing.
- Query optimization.
- Pagination.
- Efficient ORM relationships.
- Avoiding unnecessary repeated queries.
- Appropriate aggregation.
- Restricting large file uploads.
- Keeping expensive model operations outside ordinary page rendering where practical.

The modular monolith can be extended later if real operational scale requires it.

# 22. Testing Architecture

Testing will cover multiple layers.

## 22.1 Model Tests

- Field validation.
- Relationships.
- Constraints.
- Default values.
- Status choices.

## 22.2 Service Tests

- Business rules.
- State transitions.
- Financial calculations.
- Release eligibility.
- Transaction behavior.

## 22.3 View and Permission Tests

- Authentication.
- Role restrictions.
- Object ownership.
- Invalid requests.
- Expected responses.

## 22.4 Integration Tests

- Complete container lifecycle.
- Customs and inspection coordination.
- Payment and financial clearance.
- Warehouse and security coordination.
- Gate-pass issuance and exit.

## 22.5 Regression Tests

Critical business rules must remain protected by automated tests as the project evolves.

# 23. Deployment Architecture

Initial development and demonstration will use a local development environment.

The application will run through Django's development server during development.

PostgreSQL will provide persistent relational storage.

Environment variables will hold configuration and secrets.

The project will include documented setup instructions.

Django's development server is not intended for production deployment.

# 24. Architecture Constraints

The following constraints apply throughout implementation:

1. Use one Django project with modular Django apps.
2. Create the custom user model before the first migration.
3. Use PostgreSQL as the primary database.
4. Keep critical business rules in service functions.
5. Use database transactions for multi-record operations.
6. Enforce authorization on the server.
7. Enforce ownership and assignment restrictions.
8. Prevent arbitrary operational status changes.
9. Centralize container release eligibility.
10. Never allow machine learning to authorize release.
11. Record important operational actions.
12. Keep external government and banking integrations simulated.
13. Test critical workflows.
14. Keep secrets outside version control.
15. Maintain documentation as implementation decisions evolve.

# 25. Architecture Acceptance Criteria

The architecture will be considered ready for implementation when:

- [ ] The modular application boundaries are reviewed.
- [ ] Every proposed Django app has a defined responsibility.
- [ ] The custom user model strategy is documented.
- [ ] The database design is consistent with the application boundaries.
- [ ] The container lifecycle has defined states and transitions.
- [ ] Release blockers are explicitly defined.
- [ ] Critical service boundaries are identified.
- [ ] Role-based and object-level authorization are planned.
- [ ] Audit requirements are documented.
- [ ] Transaction-sensitive operations are identified.
- [ ] Testing responsibilities are defined.
- [ ] External integration limitations are clear.

---

# 26. Final Architecture Decision

PortFlow will use a modular Django monolith with PostgreSQL, Django ORM, Django Templates, Bootstrap, and dedicated business service functions.

This architecture provides a practical balance between maintainability, data consistency, security, testability, and development speed.

The most important architectural principle is that **operational decisions must be enforced by backend business rules, not merely by frontend controls or editable status fields.**

The container release process will be centralized, auditable, and protected by all applicable clearance requirements.
