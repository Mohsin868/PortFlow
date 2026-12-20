# PortFlow — Software Requirements Specification (SRS)

**Project:** PortFlow — Smart Dry-Port, Customs & Freight Rail Hub Management System  
**Document:** Software Requirements Specification  
**Version:** 1.0  
**Status:** Planning  
**Target Demonstration:** 5 January 2027  
**Parent Document:** PROJECT_SCOPE.md

---

# 1. Document Purpose

This document defines the functional requirements, non-functional requirements, business rules, operational constraints and acceptance criteria for PortFlow.

It serves as the formal reference for development, testing, verification and project evaluation.

Every requirement has a unique identifier to enable traceability between planning, implementation and testing.

# 2. Requirement Classification

Requirements are classified as follows:

| Priority | Meaning |
|---|---|
| P0 - Critical | Mandatory for a functioning demonstration |
| P1 - High | Important for project completeness |
| P2 - Medium | Valuable enhancement |
| P3 - Low | Optional future improvement |

Implementation status:

- PLANNED: Not yet implemented.
- IN_PROGRESS: Currently being implemented.
- IMPLEMENTED: Code has been written.
- TESTED: Automated or documented verification passed.
- VERIFIED: Acceptance criteria have been independently checked.
- DEFERRED: Deliberately postponed.

No requirement will be marked complete merely because a corresponding page or model exists.

# 3. Functional Requirements

## 3.1 Authentication and Identity Management

### FR-001 — User Login
Priority: P0

The system shall allow registered users to authenticate using their credentials.

Acceptance criteria:
- Valid credentials authenticate successfully.
- Invalid credentials are rejected.
- Passwords are never stored as plaintext.
- Unauthenticated users cannot access protected pages.
- Successful authentication creates a valid session.

### FR-002 — User Logout
Priority: P0

The system shall allow authenticated users to terminate their sessions.

Acceptance criteria:
- Logout invalidates the active session.
- Protected pages require authentication afterward.

### FR-003 — User Registration
Priority: P1

The system shall support controlled user registration.

Acceptance criteria:
- Required registration fields are validated.
- Duplicate email addresses are rejected.
- Password confirmation is validated.
- New accounts receive the permitted default role.
- Users cannot register themselves as administrators.

### FR-004 — Custom User Model
Priority: P0

The system shall use a custom Django user model.

Acceptance criteria:
- Email-based authentication is supported.
- The role field is defined.
- Account activation is supported.
- The model is created before the initial database migrations.

### FR-005 — Password Management
Priority: P1

The system shall provide password change and password recovery functionality.

### FR-006 — User Profile
Priority: P1

Authenticated users shall be able to view and update permitted profile information.

### FR-007 — Account Administration
Priority: P1

Authorized administrators shall be able to activate, deactivate and manage accounts.

### FR-008 — Role Assignment
Priority: P0

Only authorized administrators shall assign or change user roles.

### FR-009 — Session Security
Priority: P0

The system shall use Django's session security mechanisms and appropriate session settings.

## 3.2 Role-Based Access Control

### FR-010 — Role-Specific Permissions
Priority: P0

The system shall enforce permissions based on assigned user roles.

### FR-011 — Administrator Access
Priority: P0

Administrators shall have access to authorized organizational configuration and management functionality.

### FR-012 — Freight Operator Access
Priority: P0

Freight operators shall manage permitted freight arrivals, wagons, trucks and cargo manifests.

### FR-013 — Importer Access
Priority: P0

Importers shall access their own containers, declarations, invoices, payments and clearance information.

### FR-014 — Clearing Agent Access
Priority: P1

Clearing agents shall manage authorized declarations on behalf of associated importers.

### FR-015 — Customs Inspector Access
Priority: P0

Customs inspectors shall review assigned declarations and complete authorized inspection activities.

### FR-016 — Customs Supervisor Access
Priority: P1

Customs supervisors shall review decisions and perform authorized supervisory actions.

### FR-017 — Warehouse Manager Access
Priority: P0

Warehouse managers shall manage storage allocations and dispatch requests.

### FR-018 — Financial Officer Access
Priority: P0

Financial officers shall manage authorized invoices and payment verification.

### FR-019 — Security Officer Access
Priority: P0

Security officers shall verify gate passes and record authorized gate operations.

### FR-020 — Yard Operator Access
Priority: P1

Yard operators shall manage permitted container placement and movement operations.

### FR-021 — Object Ownership
Priority: P0

Users shall only access records belonging to their authorized organizational scope.

### FR-022 — Unauthorized Access Prevention
Priority: P0

The server shall reject unauthorized operations even when users manually construct HTTP requests.

## 3.3 Organizational and Port Management

### FR-023 — Port Registration
Priority: P1

Authorized administrators shall register and manage port records.

### FR-024 — Terminal Management
Priority: P1

The system shall support multiple terminals associated with ports.

### FR-025 — Yard Management
Priority: P0

The system shall support multiple yards within terminals.

### FR-026 — Storage Zone Management
Priority: P1

Yards shall contain configurable storage zones.

### FR-027 — Container Slot Management
Priority: P0

Storage zones shall contain individually identifiable container slots.

### FR-028 — Slot Capacity
Priority: P0

The system shall prevent storage allocations exceeding configured slot capacity.

### FR-029 — Occupancy Monitoring
Priority: P1

The system shall calculate and display storage occupancy.

### FR-030 — Department Management
Priority: P2

Authorized administrators shall manage organizational departments.

### FR-031 — Staff Assignment
Priority: P1

Authorized administrators shall assign personnel to appropriate departments and operational responsibilities.

## 3.4 Freight and Arrival Management

### FR-032 — Freight Train Registration
Priority: P0

Freight operators shall register incoming freight trains.

### FR-033 — Wagon Registration
Priority: P0

The system shall maintain wagon records associated with freight trains.

### FR-034 — Truck Registration
Priority: P1

The system shall maintain truck and vehicle records.

### FR-035 — Arrival Scheduling
Priority: P1

Authorized freight operators shall schedule expected arrivals.

### FR-036 — Freight Arrival Recording
Priority: P0

The system shall record actual freight arrival information.

### FR-037 — Manifest Registration
Priority: P0

Freight operators shall submit cargo manifests associated with freight movements.

### FR-038 — Manifest Validation
Priority: P0

The system shall validate mandatory manifest information.

### FR-039 — Freight History
Priority: P1

The system shall retain historical freight movement information.

### FR-040 — Arrival Status
Priority: P1

The system shall distinguish scheduled, arrived, delayed and completed freight movements.

## 3.5 Container Management

### FR-041 — Container Registration
Priority: P0

Authorized users shall register containers entering the terminal.

### FR-042 — Container Identification
Priority: P0

Each container shall have a unique container identifier.

### FR-043 — Container Classification
Priority: P1

The system shall support configurable container types and sizes.

### FR-044 — Importer Association
Priority: P0

Each imported container shall be associated with an authorized importer or responsible party.

### FR-045 — Freight Association
Priority: P0

Each arriving container shall be associated with an appropriate freight movement.

### FR-046 — Container Weight
Priority: P0

The system shall record declared and measured container weights.

### FR-047 — Weighbridge Records
Priority: P0

Authorized personnel shall record weighbridge measurements.

### FR-048 — Container Status
Priority: P0

The system shall maintain valid container operational states.

### FR-049 — Container Location
Priority: P0

The system shall track the current yard and storage slot of each container.

### FR-050 — Container Movement
Priority: P0

Authorized personnel shall record container movements.

### FR-051 — Movement History
Priority: P1

The system shall preserve container movement history.

### FR-052 — Container Search
Priority: P1

Authorized users shall search containers by identifier, importer and status.

### FR-053 — Container Holds
Priority: P0

Authorized departments shall place and release operational holds within their permissions.

### FR-054 — Container Detail
Priority: P1

The system shall provide a consolidated container detail page.

## 3.6 Importer and Clearing Agent Management

### FR-055 — Importer Registration
Priority: P0

Authorized users shall register importer organizations.

### FR-056 — Importer Profiles
Priority: P1

The system shall maintain importer contact and organizational details.

### FR-057 — Clearing Agent Registration
Priority: P1

The system shall maintain clearing agent records.

### FR-058 — Importer-Agent Association
Priority: P1

Importers shall be associated with authorized clearing agents.

### FR-059 — Import History
Priority: P1

Authorized importers shall view their historical import records.

### FR-060 — Importer Record Isolation
Priority: P0

Importers shall not access other importers' confidential records.

## 3.7 Customs and Declaration Management

### FR-061 — HS Code Management
Priority: P0

Authorized customs administrators shall maintain HS tariff classifications.

### FR-062 — Tariff Configuration
Priority: P0

The system shall maintain configurable demonstration tariff rates.

### FR-063 — Customs Declaration Creation
Priority: P0

Importers or authorized clearing agents shall create customs declarations.

### FR-064 — Declaration Submission
Priority: P0

Users shall submit complete declarations for customs review.

### FR-065 — Declaration Validation
Priority: P0

The system shall validate mandatory declaration information before submission.

### FR-066 — Declaration Documents
Priority: P1

Users shall upload permitted supporting documents.

### FR-067 — Document Verification
Priority: P0

Authorized inspectors shall review submitted documents.

### FR-068 — Declaration Review
Priority: P0

Customs inspectors shall review assigned declarations.

### FR-069 — Declaration Approval
Priority: P0

Authorized customs personnel shall approve eligible declarations.

### FR-070 — Declaration Rejection
Priority: P0

Authorized customs personnel shall reject declarations with recorded reasons.

### FR-071 — Declaration Revision
Priority: P1

Users shall be able to correct declarations where revisions are permitted.

### FR-072 — Declaration History
Priority: P1

The system shall preserve declaration status changes and review history.

### FR-073 — HS Code Consistency
Priority: P0

Declaration line items shall reference valid tariff classifications.

### FR-074 — Customs Assignment
Priority: P1

Authorized supervisors shall assign declarations to inspectors.

## 3.8 Customs Risk Assessment

### FR-075 — Risk Assessment Generation
Priority: P0

The system shall evaluate eligible customs declarations using configured risk rules.

### FR-076 — Weight Discrepancy Evaluation
Priority: P0

The system shall calculate discrepancies between declared and measured weights.

### FR-077 — Origin Risk Configuration
Priority: P1

Authorized administrators shall maintain configurable origin-risk indicators.

### FR-078 — HS Code Risk Indicators
Priority: P1

The system shall support configurable HS-code-related risk indicators.

### FR-079 — Historical Risk Indicators
Priority: P1

The system shall use permitted historical inspection and declaration information.

### FR-080 — Risk Score
Priority: P0

The system shall generate a risk score using a documented scoring methodology.

### FR-081 — Risk Channels
Priority: P0

The system shall support Green, Yellow and Red processing channels.

### FR-082 — Risk Explanation
Priority: P0

The system shall explain the factors contributing to each risk assessment.

### FR-083 — Risk History
Priority: P1

The system shall preserve historical risk assessment records.

### FR-084 — Machine Learning Assessment
Priority: P1

The system shall support a trained machine learning component for anomaly or risk estimation.

### FR-085 — Model Metadata
Priority: P1

The system shall record model version, training information and relevant evaluation metrics.

### FR-086 — Model Failure Handling
Priority: P0

The system shall handle unavailable or invalid model predictions safely.

### FR-087 — Human Review
Priority: P0

Final inspection and clearance decisions shall remain under authorized human control.

## 3.9 Inspection Management

### FR-088 — Inspection Creation
Priority: P0

Authorized customs personnel shall create inspection orders.

### FR-089 — Inspector Assignment
Priority: P0

Authorized supervisors shall assign inspections to personnel.

### FR-090 — Document Inspection
Priority: P0

Inspectors shall record document verification findings.

### FR-091 — Physical Inspection
Priority: P0

Inspectors shall record physical inspection findings.

### FR-092 — X-Ray Examination
Priority: P1

The system shall maintain simulated X-ray inspection records.

### FR-093 — Inspection Evidence
Priority: P1

Inspectors shall attach permitted inspection evidence.

### FR-094 — Inspection Findings
Priority: P0

Inspectors shall record findings, remarks and outcomes.

### FR-095 — Inspection Completion
Priority: P0

Only authorized inspectors shall complete assigned inspections.

### FR-096 — Inspection Restrictions
Priority: P0

Unresolved inspection restrictions shall prevent clearance.

### FR-097 — Inspection Escalation
Priority: P1

Inspectors shall escalate suspicious or unresolved cases.

### FR-098 — Inspection History
Priority: P1

The system shall preserve inspection history.

### FR-099 — Automatic Inspection Task
Priority: P1

Configured risk events shall trigger appropriate secondary inspection-task creation through reliable application events or Django signals.

## 3.10 Financial Management

### FR-100 — Duty Calculation
Priority: P0

The system shall calculate simulated duties using configured tariff and valuation rules.

### FR-101 — Duty Components
Priority: P1

The system shall support separately configurable duty and tax components.

### FR-102 — Invoice Generation
Priority: P0

The system shall generate invoices for applicable charges.

### FR-103 — Invoice Line Items
Priority: P1

Invoices shall contain identifiable charge descriptions and amounts.

### FR-104 — Payment Recording
Priority: P0

Authorized financial personnel shall record payments.

### FR-105 — Payment Verification
Priority: P0

Authorized financial personnel shall verify payment records.

### FR-106 — Payment Receipts
Priority: P1

The system shall generate payment receipts.

### FR-107 — Outstanding Balances
Priority: P0

The system shall calculate outstanding invoice balances.

### FR-108 — Duplicate Payment Prevention
Priority: P0

The system shall prevent duplicate payment recording for the same transaction reference.

### FR-109 — Financial History
Priority: P1

The system shall maintain historical invoice and payment records.

### FR-110 — Financial Authorization
Priority: P0

Only authorized financial personnel shall verify payment records.

## 3.11 Clearance and Gate Operations

### FR-111 — Clearance Evaluation
Priority: P0

The system shall evaluate all applicable clearance requirements.

### FR-112 — Customs Clearance
Priority: P0

The system shall verify customs approval before release eligibility.

### FR-113 — Inspection Clearance
Priority: P0

The system shall verify that required inspections have been completed and restrictions resolved.

### FR-114 — Financial Clearance
Priority: P0

The system shall verify that applicable financial obligations have been settled.

### FR-115 — Security Clearance
Priority: P0

The system shall require authorized security verification.

### FR-116 — Warehouse Dispatch Authorization
Priority: P0

The system shall verify applicable warehouse dispatch authorization.

### FR-117 — Active Hold Verification
Priority: P0

The system shall reject release requests while applicable holds remain active.

### FR-118 — Gate Pass Generation
Priority: P0

The system shall generate a gate pass only after successful clearance evaluation.

### FR-119 — Gate Pass Uniqueness
Priority: P0

Every generated gate pass shall have a unique reference.

### FR-120 — Gate Pass Verification
Priority: P0

Security personnel shall verify gate-pass authenticity and status.

### FR-121 — Gate Pass Expiry
Priority: P1

Gate passes shall support configured validity periods.

### FR-122 — Container Exit
Priority: P0

Authorized security personnel shall record the actual container exit.

### FR-123 — Duplicate Exit Prevention
Priority: P0

The system shall prevent repeated exit recording for the same container movement.

### FR-124 — Clearance Audit
Priority: P0

The system shall preserve clearance decisions and the identities of responsible users.

## 3.12 Warehouse Management

### FR-125 — Warehouse Registration
Priority: P1

Authorized administrators shall maintain warehouse records.

### FR-126 — Storage Allocation
Priority: P1

Warehouse managers shall allocate eligible containers to permitted storage locations.

### FR-127 — Dispatch Request
Priority: P0

Authorized users shall create warehouse dispatch requests.

### FR-128 — Dispatch Approval
Priority: P0

Warehouse managers shall approve or reject permitted dispatch requests.

### FR-129 — Warehouse History
Priority: P1

The system shall maintain warehouse allocation and dispatch history.

## 3.13 Security Operations

### FR-130 — Gate Entry
Priority: P1

Authorized personnel shall record incoming vehicle and freight gate entries.

### FR-131 — Gate Exit Verification
Priority: P0

Security personnel shall verify required clearance before recording exit.

### FR-132 — Security Incidents
Priority: P1

Security personnel shall record relevant operational incidents.

### FR-133 — Gate Activity History
Priority: P1

The system shall maintain gate activity records.

## 3.14 Dashboards and Reporting

### FR-134 — Administrator Dashboard
Priority: P0

Administrators shall view operational summaries and system activity.

### FR-135 — Freight Dashboard
Priority: P0

Freight operators shall view freight and container arrival information.

### FR-136 — Importer Dashboard
Priority: P0

Importers shall view their declarations, containers, invoices and clearance statuses.

### FR-137 — Customs Dashboard
Priority: P0

Customs personnel shall view assigned declarations, risk assessments and inspections.

### FR-138 — Warehouse Dashboard
Priority: P1

Warehouse managers shall view occupancy and dispatch activities.

### FR-139 — Financial Dashboard
Priority: P1

Financial personnel shall view invoices, payments and outstanding balances.

### FR-140 — Security Dashboard
Priority: P1

Security personnel shall view gate operations and eligible release records.

### FR-141 — Operational Charts
Priority: P1

The system shall display relevant operational statistics.

### FR-142 — Search and Filtering
Priority: P1

Authorized users shall filter records using relevant criteria.

### FR-143 — Pagination
Priority: P1

Large result sets shall support pagination.

### FR-144 — CSV Export
Priority: P1

Authorized users shall export permitted operational data to CSV.

### FR-145 — PDF Reports
Priority: P1

The system shall generate printable PDF reports.

### FR-146 — Invoice Printing
Priority: P1

Authorized users shall print invoices and receipts.

## 3.15 Notifications and Audit Logging

### FR-147 — In-App Notifications
Priority: P1

The system shall provide relevant notifications to users.

### FR-148 — Status Notifications
Priority: P1

Users shall receive notifications for important status changes.

### FR-149 — Inspection Notifications
Priority: P1

Assigned inspectors shall receive inspection task notifications.

### FR-150 — Payment Notifications
Priority: P1

Importers shall receive relevant payment status notifications.

### FR-151 — Clearance Notifications
Priority: P1

Relevant users shall be notified of clearance decisions.

### FR-152 — Activity Logging
Priority: P0

The system shall record important user activities.

### FR-153 — Financial Audit Logging
Priority: P0

Important financial changes shall be traceable.

### FR-154 — Approval Audit Logging
Priority: P0

Approval and rejection decisions shall be traceable.

### FR-155 — Audit Access
Priority: P0

Audit records shall only be accessible to authorized personnel.

# 4. Non-Functional Requirements

## 4.1 Security

### NFR-001 — Password Security
Passwords shall use Django's supported secure password hashing mechanisms.

### NFR-002 — Authorization
All protected operations shall enforce server-side permissions.

### NFR-003 — CSRF Protection
State-changing browser requests shall use CSRF protection.

### NFR-004 — SQL Injection Protection
Database access shall use safe ORM operations or properly parameterized queries.

### NFR-005 — XSS Protection
User-controlled content shall be safely rendered and validated.

### NFR-006 — Secret Management
Credentials and secret keys shall be stored outside committed source code.

### NFR-007 — File Upload Security
Uploaded files shall be subject to type, size and access restrictions.

### NFR-008 — Session Security
Production-oriented session settings shall be documented.

### NFR-009 — Privilege Restriction
Users shall not gain elevated privileges by modifying request parameters.

### NFR-010 — Financial Integrity
Financial records shall not be modified through unauthorized operations.

## 4.2 Performance

### NFR-011 — Dashboard Performance
Common dashboard requests should complete within three seconds under the demonstration workload.

### NFR-012 — Database Efficiency
Queries should avoid unnecessary repeated database access.

### NFR-013 — Pagination
Large data collections shall use pagination.

### NFR-014 — Database Indexing
Frequently searched fields shall be evaluated for appropriate indexing.

### NFR-015 — Query Optimization
Important ORM queries shall be reviewed for efficiency.

## 4.3 Reliability and Data Integrity

### NFR-016 — Transaction Safety
Critical financial and clearance operations shall use appropriate database transactions.

### NFR-017 — Referential Integrity
Related records shall enforce appropriate database constraints.

### NFR-018 — State Consistency
Invalid operational state transitions shall be rejected.

### NFR-019 — Error Handling
Errors shall be handled without exposing sensitive implementation details.

### NFR-020 — Duplicate Prevention
Important business records shall have appropriate uniqueness constraints.

### NFR-021 — Auditability
Critical decisions shall retain historical evidence.

## 4.4 Usability

### NFR-022 — Responsive Interface
The interface shall support desktop, tablet and mobile screen sizes.

### NFR-023 — Consistent Design
Navigation, forms, tables and dashboards shall follow consistent design conventions.

### NFR-024 — Clear Feedback
The application shall communicate success, validation errors and failures clearly.

### NFR-025 — Accessible Forms
Forms shall use appropriate labels, error messages and input controls.

### NFR-026 — Role-Specific Navigation
Users shall see navigation appropriate to their authorized responsibilities.

## 4.5 Maintainability

### NFR-027 — Modular Structure
The Django project shall use clearly separated application modules.

### NFR-028 — Reusable Services
Repeated business logic shall be placed in reusable service functions.

### NFR-029 — Naming Conventions
Models, fields, views and functions shall use consistent naming conventions.

### NFR-030 — Documentation
Important models, services, workflows and configuration decisions shall be documented.

### NFR-031 — Configuration Management
Environment-specific settings shall be separated from application logic.

### NFR-032 — Dependency Management
Python dependencies shall be recorded with reproducible versions.

## 4.6 Compatibility

### NFR-033 — Browser Support
The application shall support modern desktop browsers.

### NFR-034 — Python Compatibility
The chosen Python version shall be compatible with the selected Django release and dependencies.

### NFR-035 — Database Compatibility
The intended database engine shall support the application's required constraints and operations.

## 4.7 Testing and Quality

### NFR-036 — Automated Tests
Critical application functionality shall have automated tests.

### NFR-037 — Permission Tests
Each major role shall have appropriate authorization tests.

### NFR-038 — Workflow Tests
The complete container lifecycle shall be tested.

### NFR-039 — Regression Testing
Changes shall not silently break previously verified functionality.

### NFR-040 — Test Reproducibility
Tests shall use controlled data and reproducible setup procedures.

# 5. Business Rules

## 5.1 Identity and Authorization Rules

### BR-001
Every authenticated user shall have a valid assigned role.

### BR-002
Only authorized administrators may change privileged roles.

### BR-003
An importer shall only access records within their permitted ownership scope.

### BR-004
A clearing agent shall only operate on importers for whom valid authorization exists.

### BR-005
Deactivated accounts shall not authenticate successfully.

## 5.2 Freight and Container Rules

### BR-006
Every container identifier shall be unique.

### BR-007
Every registered container shall have an identifiable responsible importer or authorized owner.

### BR-008
Every arriving container shall be associated with a valid freight record.

### BR-009
A container cannot occupy multiple exclusive storage slots simultaneously.

### BR-010
A storage slot cannot exceed its configured capacity.

### BR-011
A container movement must preserve its previous and new location.

### BR-012
A container under an active operational hold cannot proceed through restricted operations.

### BR-013
Weight measurements shall retain their source and recording history.

## 5.3 Customs Rules

### BR-014
A customs declaration must contain the required information before submission.

### BR-015
Every declaration line shall reference a valid HS classification.

### BR-016
Tariff calculations shall use identifiable configuration records.

### BR-017
Submitted declarations shall not be silently overwritten.

### BR-018
Declaration approval and rejection shall record the responsible user.

### BR-019
Rejected declarations shall include a reason.

### BR-020
Declaration revisions shall follow permitted workflow rules.

## 5.4 Risk and Inspection Rules

### BR-021
Every applicable risk assessment shall record its methodology and result.

### BR-022
Risk indicators shall be configurable and documented.

### BR-023
A Red-channel declaration shall require physical inspection before release.

### BR-024
A Yellow-channel declaration shall require the configured document verification process.

### BR-025
A Green-channel declaration shall still satisfy all other applicable clearance requirements.

### BR-026
An unresolved inspection restriction shall block clearance.

### BR-027
Risk predictions shall not independently authorize release.

### BR-028
Inspection findings shall be attributable to authorized personnel.

### BR-029
Inspection completion shall not automatically erase unrelated holds.

## 5.5 Financial Rules

### BR-030
Duty calculations shall use configured demonstration rates and valuation rules.

### BR-031
An invoice shall retain its original calculated line items.

### BR-032
Only authorized financial personnel may verify payment.

### BR-033
A pending payment shall not count as a verified payment.

### BR-034
A partially paid invoice shall retain its outstanding balance.

### BR-035
Duplicate payment references shall be rejected where uniqueness is required.

### BR-036
Financial corrections shall be auditable.

## 5.6 Clearance Rules

### BR-037
A container shall not receive a gate pass without successful clearance evaluation.

### BR-038
Customs approval is mandatory where customs clearance applies.

### BR-039
Required inspections must be completed.

### BR-040
Applicable financial obligations must be settled.

### BR-041
Security authorization is mandatory before exit.

### BR-042
Required warehouse dispatch authorization must be present.

### BR-043
Active blocking holds shall prevent release.

### BR-044
A gate pass shall belong to one identifiable container and authorized movement.

### BR-045
An expired, cancelled or already-used gate pass shall not authorize another exit.

### BR-046
A container exit shall be recorded only after successful gate-pass verification.

### BR-047
A container cannot be recorded as exited more than once for the same release operation.

### BR-048
Clearance decisions shall preserve their evaluation history.

## 5.7 Audit Rules

### BR-049
Important operational actions shall record the responsible user.

### BR-050
Financial and clearance history shall not be silently erased.

### BR-051
Audit records shall have restricted modification permissions.

### BR-052
Critical status transitions shall preserve timestamps.

# 6. Critical Acceptance Scenarios

## AC-001 — Successful Container Registration

Given an authorized freight operator,

When a valid arriving container is registered,

Then the system shall create its record and associate it with the appropriate freight movement.

## AC-002 — Duplicate Container Prevention

Given an existing container identifier,

When another user attempts to register the same identifier,

Then the system shall reject the duplicate.

## AC-003 — Unauthorized Importer Access

Given an importer authenticated under their account,

When they request another importer's private declaration,

Then the system shall deny access.

## AC-004 — Valid Customs Declaration

Given a complete and valid declaration,

When the importer submits it,

Then the system shall record its submission and make it available for customs review.

## AC-005 — Incomplete Declaration

Given a declaration missing mandatory information,

When submission is attempted,

Then the system shall reject submission and explain the validation errors.

## AC-006 — High-Risk Container

Given a declaration that satisfies configured high-risk criteria,

When the risk engine evaluates it,

Then the system shall produce an explainable high-risk result and initiate the applicable inspection workflow.

## AC-007 — Physical Inspection Restriction

Given a container requiring physical examination,

When clearance is requested before inspection completion,

Then the system shall reject the clearance request.

## AC-008 — Successful Inspection

Given an assigned inspector,

When the inspector completes the required examination,

Then the system shall record the inspection result and update the relevant workflow status.

## AC-009 — Duty Calculation

Given a valid declaration and configured tariff records,

When duty calculation is requested,

Then the system shall generate a reproducible breakdown of applicable charges.

## AC-010 — Pending Payment

Given an invoice with an unverified payment,

When financial clearance is evaluated,

Then the system shall not treat that payment as settled.

## AC-011 — Successful Payment Verification

Given a valid payment record,

When an authorized financial officer verifies it,

Then the invoice balance shall be recalculated and the verification shall be audited.

## AC-012 — Unauthorized Gate Pass

Given a container with unresolved customs, inspection or financial restrictions,

When a user requests a gate pass,

Then the system shall refuse generation.

## AC-013 — Successful Gate Pass

Given a container satisfying all applicable release requirements,

When an authorized user initiates gate-pass generation,

Then the system shall generate a unique gate pass.

## AC-014 — Invalid Gate Pass

Given an expired, cancelled or already-used gate pass,

When security attempts verification,

Then the system shall reject it.

## AC-015 — Successful Container Exit

Given a valid unused gate pass and verified security authorization,

When security records the container exit,

Then the system shall record the exit and update the container's operational status.

## AC-016 — Duplicate Exit Prevention

Given a container already recorded as exited,

When another exit request is submitted for the same release operation,

Then the system shall reject the duplicate operation.

## AC-017 — Role Enforcement

Given a user without customs permissions,

When the user attempts a customs approval operation,

Then the system shall deny the request regardless of the interface used.

## AC-018 — Audit Verification

Given a critical operational decision,

When an authorized administrator views its audit history,

Then the responsible user, action and timestamp shall be available.

# 7. Data and Validation Requirements

The following validation requirements apply throughout the application:

- Mandatory fields shall not accept blank values.
- Monetary values shall use appropriate decimal precision.
- Weights shall use consistent documented units.
- Dates and timestamps shall use consistent timezone handling.
- Foreign-key relationships shall reference valid records.
- Uniqueness requirements shall be enforced at database level where appropriate.
- Invalid status transitions shall be rejected.
- Uploaded documents shall be validated.
- User-controlled values shall not be trusted merely because they originated from a browser form.
- Critical calculations shall be reproducible.

# 8. Requirement Traceability

Every functional and non-functional requirement shall eventually be associated with:

1. A responsible Django application.
2. Relevant database models.
3. A view, service or background operation.
4. Required permissions.
5. One or more tests.
6. Acceptance evidence.
7. A completion status.

The requirements traceability matrix will be maintained separately as development progresses.

# 9. Demonstration Release Requirements

The 5 January demonstration shall prioritize:

- Successful authentication.
- Multiple role-specific portals.
- Freight arrival registration.
- Container registration and yard allocation.
- Customs declaration submission.
- Declaration review.
- Risk assessment.
- Inspection management.
- Duty invoice generation.
- Payment recording and verification.
- Clearance evaluation.
- Gate-pass generation and verification.
- Container exit recording.
- Operational dashboards.
- Meaningful reports.
- Automated critical workflow tests.

All critical acceptance scenarios must pass before the final demonstration.

# 10. Deferred Requirements

Features may be deferred only through an explicit documented decision.

Potential deferred features include:

- Real government customs integration.
- Live banking integration.
- Hardware scanner integration.
- Advanced machine learning models requiring genuine historical datasets.
- Live railway tracking.
- Native mobile applications.
- Large-scale distributed infrastructure.

Deferred features shall not be presented as completed functionality.

# 11. Change Management

Any proposed change to requirements must be evaluated for:

- Business value.
- Implementation complexity.
- Database impact.
- Security implications.
- Testing requirements.
- Deadline impact.
- Documentation impact.

Approved changes shall be reflected in the scope, roadmap and completion matrix.

# 12. Final Requirements Approval

Before application implementation begins, the following must be reviewed:

- [ ] Project scope approved.
- [ ] Functional requirements reviewed.
- [ ] Non-functional requirements reviewed.
- [ ] Business rules reviewed.
- [ ] Critical acceptance scenarios reviewed.
- [ ] Role definitions reviewed.
- [ ] Demonstration scope approved.
- [ ] Deferred features documented.
- [ ] Requirement identifiers frozen for initial implementation.

**Document status:** Planning specification.

**Target:** A fully traceable, testable and demonstrable Django application by 5 January 2027.
