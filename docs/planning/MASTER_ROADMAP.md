# PortFlow - Master Project Roadmap

## 1. Document Purpose

This document defines the complete execution roadmap for PortFlow, from documentation and project setup through implementation, testing, stabilization and academic demonstration.

It consolidates:
- Project objectives and scope.
- Architecture and technology decisions.
- Development dependencies.
- Application module implementation order.
- Daily sprint schedule.
- Database implementation sequence.
- Security requirements.
- Testing and quality gates.
- Demonstration preparation.
- Risk management.
- Final delivery criteria.

This roadmap is the central execution reference. Detailed requirements remain authoritative in REQUIREMENTS.md.

## 2. Project Overview

PortFlow is a full-stack academic simulation of an inland dry-port and freight terminal management system.

The application models the operational journey of imported freight from transport arrival through container registration, yard handling, customs processing, inspections, financial settlement, warehouse authorization, release verification and gate exit.

The application is designed as an integrated operational platform rather than a collection of unrelated CRUD pages.

## 3. Project Objectives

1. Build a functional Django application.
2. Use PostgreSQL for persistent relational data.
3. Implement a modular and maintainable application structure.
4. Support multiple operational roles.
5. Enforce backend authorization.
6. Model realistic dry-port business processes.
7. Maintain container and cargo traceability.
8. Implement customs and inspection workflows.
9. Implement financial assessment and payment records.
10. Control release through centralized verification.
11. Maintain an audit trail of important operations.
12. Provide a usable and professional interface.
13. Verify important business rules through automated tests.
14. Prepare a repeatable academic demonstration.

## 4. Delivery Deadline

| Milestone | Target |
|---|---|
| Planning completion | 20 December 2026 |
| Environment and foundation | 22 December 2026 |
| Transport and manifest foundation | 25 December 2026 |
| Container and yard management | 27 December 2026 |
| Customs and inspection | 29 December 2026 |
| Finance and warehouse | 31 December 2026 |
| Release and gate workflow | 1 January 2027 |
| Supporting modules | 2 January 2027 |
| Dashboard and reporting | 3 January 2027 |
| Stabilization and rehearsal | 4 January 2027 |
| Academic demonstration | 5 January 2027 |

Dates are targets, not evidence of completion. Actual progress must be recorded in SPRINT_TRACKER.md.

## 5. Project Scope

### 5.1 Included

- User authentication.
- Operational role management.
- Importer and clearing-agent management.
- Transport arrival records.
- Train, wagon, truck and driver records.
- Freight manifests.
- Container registration.
- Cargo and HS code references.
- Weighbridge records.
- Yard and slot management.
- Customs declarations.
- Customs decisions and holds.
- Risk assessment.
- Physical inspection records.
- Simulated X-ray examination records.
- Duty assessment.
- Invoices and payment verification.
- Warehouse allocation and dispatch.
- Centralized release verification.
- Gate-pass issuance.
- Security checks and gate exit.
- Document records.
- Notifications.
- Audit history.
- Dashboards and reports.

### 5.2 Excluded from the initial academic delivery

- Live FBR or WeBOC integration.
- Live Pakistan Single Window integration.
- Real bank payment processing.
- Live railway tracking.
- Physical scanner integration.
- Real customs declarations submitted to government systems.
- Real-time external logistics integrations.
- Production-grade multi-terminal infrastructure.

These exclusions must be communicated honestly during the demonstration.

## 6. Delivery Strategy

The project will use incremental development with an end-to-end vertical slice as the primary objective.

The preferred sequence is:

1. Establish a working application foundation.
2. Implement authentication and authorization.
3. Implement transport and freight records.
4. Implement container registration and yard handling.
5. Implement customs and inspection.
6. Implement financial processing.
7. Implement warehouse authorization.
8. Implement release and gate control.
9. Add audit and supporting functionality.
10. Complete dashboards and reporting.
11. Stabilize and rehearse.

A complete operational workflow is more valuable than many unfinished modules.

## 7. Priority Classification

| Priority | Description | Delivery Expectation |
|---|---|---|
| P0 | Critical functionality | Required for demonstration |
| P1 | Important functionality | Implement after P0 |
| P2 | Enhancement | Implement only if time permits |
| P3 | Future capability | Outside initial delivery |

### P0 examples

- Application startup.
- Database connectivity.
- Authentication.
- Role-based access.
- Container registration.
- Transport and manifest relationships.
- Yard allocation.
- Customs decision and hold handling.
- Required inspection verification.
- Financial clearance.
- Warehouse authorization.
- Release verification.
- Gate-pass control.
- Exit recording.
- Critical audit records.

### P1 examples

- Advanced dashboards.
- Extended reports.
- PDF generation.
- Document revisions.
- Notification center.
- Advanced filters.
- Advisory ML risk assessment.

### P2 examples

- Additional analytics.
- Extended visualizations.
- Dashboard customization.
- Additional export formats.
- Optional interface refinements.

## 8. Architecture Baseline

The approved architecture is a modular Django monolith.

The application will use:
- Python 3.14.11.
- Django 5.2 LTS.
- PostgreSQL 18.
- Psycopg 3.
- Django ORM.
- Django Templates.
- Bootstrap 5.
- HTML5 and CSS3.
- Vanilla JavaScript.
- Chart.js.
- Pandas and NumPy.
- Scikit-learn.
- Joblib.
- Django testing tools and pytest-django.
- ReportLab where PDF generation is implemented.

Exact installed package versions must be recorded in the dependency files.

## 9. Architecture Principles

1. Keep business logic outside presentation templates.
2. Use Django models for data structure and database constraints.
3. Use forms for input validation.
4. Use views for request handling and orchestration.
5. Use service functions for important business operations.
6. Use Django permissions and object-level checks.
7. Use atomic transactions for critical operations.
8. Keep financial calculations in dedicated services.
9. Centralize container release verification.
10. Record important operational actions.
11. Keep machine learning advisory.
12. Avoid unnecessary external dependencies.
13. Prefer explicit and testable business rules.
14. Keep departmental statuses independently meaningful.

## 10. Proposed Application Structure

The exact application names and boundaries will be confirmed before implementation.

| Application Area | Responsibility |
|---|---|
| accounts | Users, profiles, authentication and roles |
| customers | Importers, clearing agents and contacts |
| transport | Trains, wagons, trucks, drivers and movements |
| manifests | Freight manifests and cargo declarations |
| containers | Container registration and cargo relationships |
| yard | Yard locations, allocation and movement |
| customs | Declarations, HS codes, decisions and holds |
| inspections | Inspection records, findings and examination |
| risk | Risk indicators and advisory assessment |
| finance | Duties, invoices, payments and adjustments |
| warehouse | Warehouse allocation and dispatch |
| gate | Release verification, gate passes and exits |
| documents | Document records and revisions |
| notifications | Operational notifications |
| audit | Audit events and history |
| dashboard | Role-specific operational summaries |
| reports | Reporting and exports |

The final structure may combine closely related applications where doing so improves maintainability.

## 11. Development Dependency Order

The following dependencies must be respected.

1. Project configuration must exist before application development.
2. The custom user model must be defined before the first migration.
3. Authentication must exist before protected operational modules.
4. Customer records must exist before assigning relevant ownership.
5. Transport records must exist before linking manifests.
6. Manifest and cargo structures must exist before container processing.
7. Container records must exist before yard allocation.
8. HS code references must exist before declaration classification.
9. Customs and inspection records must exist before final clearance.
10. Financial records must exist before financial release verification.
11. Warehouse authorization must exist before final release verification where applicable.
12. Release verification must exist before gate-pass issuance.
13. Gate authorization must exist before exit recording.
14. Audit functionality must capture critical operational actions.
15. Dashboards must consume verified application data.

## 12. Database Implementation Strategy

### 12.1 Initial database foundation

- Configure PostgreSQL.
- Configure environment-based connection settings.
- Establish the custom user model.
- Configure application migrations.
- Verify database constraints.
- Verify database backups and recovery approach.

### 12.2 Operational data groups

| Group | Main Data |
|---|---|
| Identity | Users, profiles and permissions |
| Customers | Importers, agents and contacts |
| Transport | Trains, wagons, trucks, drivers and movements |
| Freight | Manifests, manifest items and cargo |
| Containers | Container identifiers and associated records |
| Yard | Yards, zones, slots and allocations |
| Customs | HS codes, declarations, decisions and holds |
| Inspection | Inspections, findings and examinations |
| Risk | Risk assessments and indicators |
| Finance | Duties, invoices, payments and adjustments |
| Warehouse | Locations, allocations and dispatches |
| Gate | Release verification, gate passes and events |
| Supporting | Documents, notifications and audit records |

### 12.3 Database quality rules

- Use appropriate field types.
- Use decimal fields for monetary values.
- Use appropriate uniqueness constraints.
- Use foreign keys and deletion policies deliberately.
- Add indexes for common lookup operations.
- Avoid uncontrolled cascading deletion.
- Preserve historical operational records.
- Use transactions for multi-record critical operations.
- Review migrations before applying them.
- Avoid changing the custom user model after initial migrations.

## 13. Container Lifecycle Strategy

Container status and departmental clearance status must not be confused.

A container has an operational lifecycle, while customs, inspection, finance, warehouse and security have their own departmental states.

The application must not assume that every department follows one identical linear sequence.

Important design rules:
- Departmental records are authoritative for their own decisions.
- Container status provides an operational summary.
- Applicable holds block release.
- Required inspections must be completed.
- Required financial obligations must be cleared.
- Required warehouse authorization must be satisfied.
- Security checks must be satisfied before exit.
- Release eligibility must be checked against current records.
- A previous verification snapshot must not replace current validation.

## 14. Release Control Strategy

Release verification is a central P0 capability.

The release service must evaluate the current operational state rather than trusting a manually assigned container status.

Expected checks include:
1. Container exists and is eligible for processing.
2. Required customs decision is complete.
3. No applicable active customs hold exists.
4. Required inspections are complete.
5. No unresolved blocking inspection outcome exists.
6. Required financial obligations are cleared.
7. Required warehouse authorization is satisfied.
8. Applicable security conditions are satisfied.
9. No blocking exception exists.
10. All required records are internally consistent.

The exact checks must follow the approved business requirements.

A failed check must produce a clear rejection reason.

The ML component must never override these conditions.

## 15. Security Strategy

- Use Django authentication.
- Use secure password hashing.
- Enforce backend permissions.
- Validate object ownership.
- Protect state-changing requests with CSRF protection.
- Escape untrusted output.
- Use Django ORM safely.
- Validate uploaded files.
- Restrict sensitive document access.
- Keep secrets in environment variables.
- Protect administrative operations.
- Record important actions.
- Avoid exposing internal errors to end users.
- Test unauthorized access.
- Test attempts to bypass release restrictions.

## 16. Testing Strategy

Testing must progress alongside implementation.

### Unit tests

Test individual functions, calculations, validation and model behavior.

### Integration tests

Test interactions between related models, services and applications.

### Authorization tests

Test role permissions, ownership restrictions and denied operations.

### Workflow tests

Test complete business processes across multiple applications.

### Negative tests

Test invalid, incomplete, unauthorized and blocked operations.

### Regression tests

Verify that previously working functionality continues to work after changes.

### Acceptance tests

Verify complete user-facing scenarios against REQUIREMENTS.md.

## 17. Git and Change Management

- Use the main branch for the stable project baseline.
- Make focused commits.
- Use descriptive commit messages.
- Review changes before committing.
- Never commit `.env` or database secrets.
- Keep dependency files synchronized.
- Preserve migration files.
- Avoid deleting working functionality without review.
- Commit stable milestones.
- Review Git status before the demonstration.
- Maintain a recoverable project state.

## 18. Documentation Maintenance

The following documents must remain consistent:

| Document | Responsibility |
|---|---|
| PROJECT_SCOPE.md | Scope and boundaries |
| REQUIREMENTS.md | Functional and quality requirements |
| TECH_STACK.md | Technology selection |
| SYSTEM_ARCHITECTURE.md | System structure |
| DATABASE_DESIGN.md | Entity and relationship design |
| DATA_DICTIONARY.md | Model and field definitions |
| BUSINESS_WORKFLOWS.md | Operational processes |
| CONTAINER_LIFECYCLE.md | Container and departmental states |
| SECURITY_PLAN.md | Security requirements |
| TEST_STRATEGY.md | Verification strategy |
| UI_UX_PLAN.md | Interface design |
| ARCHITECTURE_DECISIONS.md | Recorded architectural decisions |
| DEMO_AND_VIVA_PLAN.md | Presentation preparation |
| SPRINT_TRACKER.md | Daily progress |
| COMPLETION_MATRIX.md | Requirement traceability |
| MASTER_ROADMAP.md | Overall execution plan |

Changes to architecture, scope or business rules must be reflected in relevant documents.

## 19. Daily Execution Method

Every development session should follow this sequence:

1. Review the current sprint.
2. Identify the highest-priority unfinished task.
3. Confirm its dependencies.
4. Implement a small, coherent feature.
5. Run relevant tests.
6. Review the result.
7. Fix defects before expanding scope.
8. Record implementation references.
9. Update the completion matrix.
10. Update the sprint tracker.
11. Review Git changes.
12. Commit stable work when appropriate.

## 20. Daily Sprint Execution Plan

The following schedule is the working baseline. Actual completion must be recorded separately.

### 19 December 2026 - Planning completion

**Objective:** Complete and review project documentation

- [ ] Verify project folder structure and Git initialization
- [ ] Review project scope and system boundaries
- [ ] Review functional and non-functional requirements
- [ ] Review business rules and acceptance scenarios
- [ ] Review technology and architecture decisions
- [ ] Review database design and data dictionary
- [ ] Review operational workflows and lifecycle
- [ ] Review security and testing plans
- [ ] Complete demonstration and viva preparation
- [ ] Populate and verify the sprint tracker

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 20 December 2026 - Planning sign-off

**Objective:** Complete traceability and implementation planning

- [ ] Create the requirements completion matrix
- [ ] Create and review the master roadmap
- [ ] Reconcile requirement identifiers and counts
- [ ] Identify unresolved schema relationships
- [ ] Review container and departmental state design
- [ ] Confirm P0, P1 and P2 implementation scope
- [ ] Confirm application boundaries and dependencies
- [ ] Review environment and configuration requirements
- [ ] Review Git and documentation conventions
- [ ] Freeze initial implementation scope

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 21 December 2026 - Environment setup

**Objective:** Create a working Python, Django and PostgreSQL environment

- [ ] Verify Python 3.14 installation
- [ ] Create and activate the virtual environment
- [ ] Upgrade pip and install foundational packages
- [ ] Install and configure PostgreSQL
- [ ] Create the development database and database user
- [ ] Install and verify Psycopg
- [ ] Create the Django project
- [ ] Configure environment variables and secrets
- [ ] Configure database and static-file settings
- [ ] Run Django checks and verify application startup

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 22 December 2026 - Django foundation

**Objective:** Establish the custom user model and application foundation

- [ ] Create the initial Django applications
- [ ] Implement the custom user model
- [ ] Configure AUTH_USER_MODEL before initial migrations
- [ ] Implement initial user profile structure
- [ ] Configure authentication and password settings
- [ ] Create and apply initial migrations
- [ ] Configure Django admin
- [ ] Create shared base templates and navigation
- [ ] Implement login and logout pages
- [ ] Write foundation tests and create a stable Git commit

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 23 December 2026 - Authorization and customers

**Objective:** Implement roles, permissions and customer records

- [ ] Define the approved operational roles
- [ ] Configure Django groups and permissions
- [ ] Implement role assignment and management
- [ ] Implement backend permission checks
- [ ] Implement object-level access restrictions
- [ ] Create importer records and forms
- [ ] Create clearing-agent records and forms
- [ ] Implement customer contact relationships
- [ ] Add list, detail and management interfaces
- [ ] Test role restrictions and record ownership

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 24 December 2026 - Transport management

**Objective:** Implement train, wagon, truck and driver records

- [ ] Implement train data model
- [ ] Implement wagon data model
- [ ] Implement train-wagon assignment
- [ ] Implement truck records
- [ ] Implement driver records
- [ ] Implement transport movement model
- [ ] Add transport validation and relationship rules
- [ ] Implement transport list and detail views
- [ ] Add transport forms and templates
- [ ] Test valid and invalid transport relationships

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 25 December 2026 - Manifest management

**Objective:** Implement freight manifests and cargo relationships

- [ ] Implement manifest model
- [ ] Implement manifest item model
- [ ] Connect manifests to appropriate transport records
- [ ] Define cargo identification and description fields
- [ ] Implement manifest creation and editing
- [ ] Implement manifest validation
- [ ] Create manifest list and detail interfaces
- [ ] Connect manifest items to container planning
- [ ] Add manifest search and filtering
- [ ] Test manifest and transport relationships

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 26 December 2026 - Container management

**Objective:** Implement container registration and traceable cargo records

- [ ] Implement container model
- [ ] Implement container identification and uniqueness
- [ ] Connect containers with relevant freight records
- [ ] Implement cargo item relationships
- [ ] Implement HS code reference data
- [ ] Implement container weight information
- [ ] Create container list and detail pages
- [ ] Implement container search
- [ ] Add container validation and error handling
- [ ] Test container registration and relationships

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 27 December 2026 - Yard operations

**Objective:** Implement yard locations, allocations and movement history

- [ ] Implement yard model
- [ ] Implement yard zone model
- [ ] Implement yard slot model
- [ ] Implement slot availability checks
- [ ] Implement yard allocation service
- [ ] Prevent conflicting allocations
- [ ] Implement container movement records
- [ ] Create yard management interfaces
- [ ] Add allocation and movement tests
- [ ] Verify current location and historical movement

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 28 December 2026 - Customs processing

**Objective:** Implement declarations, decisions and holds

- [ ] Implement customs declaration model
- [ ] Implement customs declaration item model
- [ ] Connect declaration items with HS codes
- [ ] Implement declaration preparation
- [ ] Implement declaration review and submission states
- [ ] Implement customs decision records
- [ ] Implement customs hold records
- [ ] Create customs processing interfaces
- [ ] Enforce customs role permissions
- [ ] Test decisions, holds and invalid transitions

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 29 December 2026 - Risk and inspection

**Objective:** Implement inspection workflows and advisory risk assessment

- [ ] Define and implement risk indicators
- [ ] Implement deterministic risk assessment rules
- [ ] Implement weight discrepancy checks
- [ ] Implement inspection records and assignments
- [ ] Implement inspection checklist items
- [ ] Implement inspection findings
- [ ] Implement simulated X-ray examination records
- [ ] Implement inspection completion and review
- [ ] Integrate advisory ML only if the core workflow is stable
- [ ] Test inspection requirements and release-blocking outcomes

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 30 December 2026 - Financial operations

**Objective:** Implement duty assessment, invoices and payment verification

- [ ] Implement duty assessment model
- [ ] Implement configurable duty calculation service
- [ ] Use decimal arithmetic for monetary calculations
- [ ] Implement invoice and invoice item models
- [ ] Implement invoice generation
- [ ] Implement payment recording
- [ ] Implement payment verification
- [ ] Implement required financial adjustments
- [ ] Protect critical financial operations with transactions
- [ ] Test calculations, payment states and financial consistency

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 31 December 2026 - Warehouse operations

**Objective:** Implement warehouse allocation and dispatch

- [ ] Implement warehouse model
- [ ] Implement warehouse location model
- [ ] Implement warehouse allocation
- [ ] Implement dispatch records
- [ ] Implement warehouse authorization rules
- [ ] Create warehouse management interfaces
- [ ] Add role-specific warehouse permissions
- [ ] Connect warehouse records with containers
- [ ] Test allocation and dispatch workflows
- [ ] Verify warehouse clearance conditions

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 1 January 2027 - Release and gate control

**Objective:** Implement the centralized release verification workflow

- [ ] Define centralized release eligibility service
- [ ] Check current customs clearance state
- [ ] Check applicable active holds
- [ ] Check required inspection completion
- [ ] Check required financial clearance
- [ ] Check required warehouse authorization
- [ ] Check applicable security conditions
- [ ] Implement gate-pass issuance after verification
- [ ] Implement security checks and exit recording
- [ ] Add positive, negative and transaction-integrity tests

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 2 January 2027 - Supporting functionality

**Objective:** Implement document, notification and audit functionality

- [ ] Implement document record model
- [ ] Implement document revision handling where required
- [ ] Validate uploaded file type and size
- [ ] Restrict access to sensitive documents
- [ ] Implement operational notifications
- [ ] Implement audit event recording
- [ ] Capture critical business actions
- [ ] Add document and audit permissions
- [ ] Test notification and audit behavior
- [ ] Review security settings and file handling

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 3 January 2027 - Dashboards and reporting

**Objective:** Complete the essential user interface and operational reports

- [ ] Complete shared navigation and layout
- [ ] Complete role-specific dashboards
- [ ] Add operational summary cards
- [ ] Implement essential reporting pages
- [ ] Add Chart.js visualizations where useful
- [ ] Implement search, filters and pagination
- [ ] Implement PDF generation if feasible
- [ ] Review responsive layout and accessibility
- [ ] Review validation messages and empty states
- [ ] Test dashboard permissions and report consistency

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 4 January 2027 - Stabilization and rehearsal

**Objective:** Verify the complete application and prepare demonstration

- [ ] Run the full automated test suite
- [ ] Fix P0 defects and assess P1 defects
- [ ] Run Django system checks
- [ ] Verify database migrations and connectivity
- [ ] Review environment and secret configuration
- [ ] Review Git status and stable commits
- [ ] Prepare and validate demonstration data
- [ ] Verify demonstration user accounts and roles
- [ ] Rehearse the complete container workflow
- [ ] Rehearse release blocking, permissions and recovery

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

### 5 January 2027 - Academic demonstration

**Objective:** Present PortFlow and explain its implementation

- [ ] Verify the application and database start successfully
- [ ] Verify prepared demonstration accounts
- [ ] Verify demonstration records
- [ ] Introduce the project problem and objectives
- [ ] Explain the technology stack and architecture
- [ ] Demonstrate transport, manifest and container handling
- [ ] Demonstrate yard, customs and inspection workflows
- [ ] Demonstrate finance and warehouse processing
- [ ] Demonstrate release verification and gate exit
- [ ] Explain security, testing, limitations and future work

**Completion evidence:** Record changed files, relevant tests, test results, blockers and the corresponding completion-matrix updates.

## 21. Cross-Module Integration Milestones

### Milestone A - Identity and access

Expected result:
- Users can authenticate.
- Roles can be assigned.
- Protected views enforce permissions.
- Restricted records cannot be accessed by unauthorized users.

### Milestone B - Freight intake

Expected result:
- Transport arrival is recorded.
- Manifest information is available.
- Cargo and container records are associated correctly.
- Important identifiers are validated.

### Milestone C - Yard handling

Expected result:
- Container location can be determined.
- Yard allocations are valid.
- Conflicting slot allocations are prevented.
- Movement history is traceable.

### Milestone D - Customs and inspection

Expected result:
- Declarations can be reviewed.
- Customs decisions are recorded.
- Holds can be created and resolved.
- Required inspections are tracked.
- Inspection outcomes influence release eligibility.

### Milestone E - Financial settlement

Expected result:
- Duties can be assessed.
- Invoices can be generated.
- Payments can be recorded and verified.
- Financial clearance is represented accurately.

### Milestone F - Warehouse authorization

Expected result:
- Warehouse allocation is traceable.
- Dispatch actions are recorded.
- Required warehouse authorization is available for release verification.

### Milestone G - Controlled release

Expected result:
- Current release conditions are evaluated centrally.
- Blocking conditions are identified.
- Unauthorized release is rejected.
- Gate-pass issuance follows successful verification.
- Security checks and exit events are recorded.

## 22. End-to-End Demonstration Scenario

The primary demonstration should use one coherent container journey.

1. Create or select a transport arrival.
2. Create or select its freight manifest.
3. Register the container and associated cargo.
4. Record the required weight information.
5. Allocate a valid yard location.
6. Prepare the customs declaration.
7. Record the risk assessment.
8. Complete required inspection activities.
9. Record the customs decision.
10. Resolve any applicable hold.
11. Assess duties and generate an invoice.
12. Record and verify payment.
13. Complete required warehouse authorization.
14. Run centralized release verification.
15. Issue a gate pass.
16. Complete the security check.
17. Record the gate exit.
18. Review the audit history.

The exact sequence may vary where approved workflows permit independent departmental processing.

## 23. Required Negative Demonstrations

At least one meaningful blocked scenario must be demonstrated.

Recommended example:
- Select a container with an applicable active hold.
- Attempt release verification.
- Show that the verification fails.
- Show the reason for rejection.
- Resolve the hold through the authorized workflow.
- Run verification again.
- Demonstrate that release eligibility is based on current records.

Other useful scenarios:
- Attempt an unauthorized operation.
- Attempt allocation to an occupied slot.
- Attempt release with incomplete inspection.
- Attempt release with outstanding required duties.
- Attempt gate exit without valid authorization.

## 24. Definition of Done

A feature is complete when:

- Its requirement is understood.
- Its data model and relationships are correct.
- Its backend business logic is implemented.
- Its authorization requirements are enforced.
- Its user interface is usable where applicable.
- Valid input is accepted.
- Invalid input is rejected safely.
- Relevant tests pass.
- Related documentation is updated.
- The completion matrix records evidence.

A page that only displays data is not necessarily a completed business workflow.

## 25. Quality Gates

### Foundation gate

- Django starts.
- Database connects.
- Initial migrations apply.
- Custom user model works.
- Authentication works.

### Authorization gate

- Role permissions are enforced.
- Object-level restrictions work.
- Unauthorized requests are rejected.

### Operational gate

- Transport, manifest and container relationships work.
- Yard allocations are valid.
- Departmental records can be processed.

### Financial gate

- Calculations use appropriate decimal values.
- Payments are verified.
- Critical financial updates are consistent.

### Release gate

- Release verification checks current conditions.
- Holds and incomplete requirements block release.
- Gate-pass issuance is protected.
- Exit recording follows valid authorization.

### Delivery gate

- Automated tests pass.
- Critical defects are resolved.
- Demonstration data is available.
- The application can be started reliably.
- The demonstration has been rehearsed.

## 26. Risk Management

| Risk | Severity | Response |
|---|---|---|
| Scope expansion | High | Protect P0 scope |
| Late database changes | High | Review design before migrations |
| Custom user model error | Critical | Establish it before initial migration |
| PostgreSQL configuration failure | High | Verify during foundation phase |
| Authorization omissions | Critical | Add permission tests to every protected module |
| Incorrect state transitions | High | Use explicit services and transition tests |
| Release bypass | Critical | Centralize verification and add negative tests |
| Financial inconsistency | Critical | Use Decimal and atomic transactions |
| ML integration delays | Medium | Keep ML advisory and optional |
| UI work consumes development time | High | Prioritize functional backend workflows |
| Incomplete test coverage | High | Test each module as it is implemented |
| Missing demo data | High | Prepare and rehearse data on 4 January |
| Late regressions | High | Freeze non-essential features before delivery |

## 27. Contingency Strategy

If the project falls behind schedule:

1. Protect authentication and authorization.
2. Protect transport, manifest and container records.
3. Protect the core yard workflow.
4. Protect customs and hold processing.
5. Protect financial clearance.
6. Protect centralized release verification.
7. Protect gate-pass and exit restrictions.
8. Reduce optional dashboard complexity.
9. Defer advanced reporting.
10. Defer optional ML integration if necessary.
11. Defer non-essential interface animations.
12. Preserve automated tests for critical behavior.

Do not simplify the project by removing release controls or authorization checks.

## 28. Final Delivery Checklist

### Project foundation
- [ ] Django project starts.
- [ ] PostgreSQL is configured.
- [ ] Environment variables are configured.
- [ ] Custom user model is established.
- [ ] Migrations apply successfully.

### Business functionality
- [ ] Authentication works.
- [ ] Roles and permissions work.
- [ ] Customer records work.
- [ ] Transport and manifests work.
- [ ] Containers can be registered and tracked.
- [ ] Yard allocation works.
- [ ] Customs decisions and holds work.
- [ ] Required inspections are enforced.
- [ ] Financial processing works.
- [ ] Warehouse authorization works.
- [ ] Release verification works.
- [ ] Gate-pass issuance is controlled.
- [ ] Security and exit records work.

### Quality
- [ ] Critical automated tests pass.
- [ ] Negative release tests pass.
- [ ] Unauthorized access tests pass.
- [ ] Database relationships are consistent.
- [ ] Critical actions are audited.
- [ ] Known limitations are documented.

### Presentation
- [ ] Demonstration data is prepared.
- [ ] Demonstration accounts are verified.
- [ ] The end-to-end workflow is rehearsed.
- [ ] A blocked release scenario is rehearsed.
- [ ] Architecture explanation is prepared.
- [ ] Database explanation is prepared.
- [ ] Security explanation is prepared.
- [ ] Testing evidence is available.
- [ ] Recovery procedure is prepared.

## 29. Project Completion Measurement

Progress must be measured using actual evidence.

Use:
- SPRINT_TRACKER.md for daily work.
- COMPLETION_MATRIX.md for requirement verification.
- TEST_STRATEGY.md for testing expectations.
- Git history for implementation milestones.
- DEMO_AND_VIVA_PLAN.md for presentation preparation.

Do not calculate completion from the number of files or lines of code.

## 30. Final Roadmap Principle

The primary goal is to deliver a stable, understandable and verifiable PortFlow application.

A coherent operational workflow, strong authorization, correct release controls, consistent database relationships and meaningful automated tests take precedence over optional features.

The final demonstration must accurately represent the functionality that has actually been implemented.
