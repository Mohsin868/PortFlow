# PortFlow — Test Strategy

**Project:** PortFlow
**Document:** Software Testing and Quality Assurance Strategy
**Version:** 1.0
**Status:** Proposed
**Target Demonstration:** 5 January 2027

---

# 1. Purpose

This document defines the testing strategy for PortFlow.

It establishes how the application will be tested to verify:

- Functional correctness.
- Business rule enforcement.
- Authentication and authorization.
- Data integrity.
- Container lifecycle management.
- Customs and inspection workflows.
- Financial calculations and payment processing.
- Final container release controls.
- Machine learning integration.
- Reporting and document generation.
- Security and operational reliability.

Testing must verify actual backend behavior. A successful page load or a visually correct interface does not prove that a business operation is correct.

# 2. Testing Objectives

PortFlow testing must achieve the following objectives:

1. Verify that implemented functional requirements work as specified.
2. Verify that business rules are enforced consistently.
3. Prevent unauthorized access to protected operations.
4. Protect data ownership and organizational boundaries.
5. Ensure financial calculations are accurate and reproducible.
6. Prevent containers from leaving without required clearances.
7. Verify that holds and exceptions block restricted operations.
8. Confirm that critical operations preserve database integrity.
9. Verify that machine learning predictions do not bypass operational approvals.
10. Detect regressions when new functionality is introduced.

# 3. Testing Principles

The following principles govern the testing process:

- Test business behavior rather than implementation details alone.
- Test successful and unsuccessful scenarios.
- Test permissions independently of interface visibility.
- Use realistic but fictional test data.
- Keep tests repeatable and isolated.
- Avoid dependence on live external services.
- Verify database changes and transaction outcomes.
- Test critical workflows from beginning to end.
- Give security-sensitive and financial operations additional attention.
- Do not treat a passing test suite as proof that every possible defect has been eliminated.

# 4. Proposed Testing Tools

| Tool | Purpose |
|---|---|
| Django TestCase | Django application and database testing |
| Python unittest | Standard Python unit testing |
| pytest | Test discovery and execution |
| pytest-django | pytest integration with Django |
| Django test client | HTTP request and response testing |
| Factory Boy | Optional test object generation |
| Coverage.py | Test coverage measurement |
| Python assertions | Expected-result verification |
| Browser developer tools | Frontend behavior and network inspection |
| Manual test cases | User-facing workflow verification |

The final dependency versions must be checked during environment setup.

# 5. Testing Levels

## 5.1 Unit Testing

Unit tests verify individual functions, methods, calculations, and service operations.

Examples:

- Duty calculation.
- Risk score calculation.
- Container identifier validation.
- Weight difference calculation.
- Invoice total calculation.
- Permission helper behavior.
- Status transition validation.
- Release eligibility evaluation.

Unit tests should avoid unnecessary dependencies on the complete application.

## 5.2 Integration Testing

Integration tests verify that multiple application components work together.

Examples:

- A customs declaration and its declaration items.
- A container linked to a manifest.
- A weighbridge record used by risk assessment.
- An inspection result updating inspection status.
- A duty assessment generating an invoice.
- A verified payment updating financial status.
- A release verification checking multiple departmental clearances.

## 5.3 Functional Testing

Functional tests verify application features against documented requirements.

Examples:

- User registration and login.
- Customer management.
- Train and wagon registration.
- Container registration.
- Manifest management.
- Yard allocation.
- Customs declaration processing.
- Inspection management.
- Payment recording.
- Warehouse dispatch.
- Gate pass issuance.

## 5.4 System Testing

System tests verify the integrated application as a complete system.

The application must be tested using realistic workflows involving multiple departments and user roles.

## 5.5 Regression Testing

Regression tests ensure that previously working features continue to work after changes.

Every significant bug fix should include a test that would detect the same defect if it returned.

## 5.6 Acceptance Testing

Acceptance testing verifies whether the application satisfies its documented requirements and is ready for demonstration.

Acceptance scenarios must be traceable to requirements and business rules.

# 6. Testing Scope

## 6.1 Features Included

Testing must cover:

- Authentication and user profiles.
- Role-based access control.
- Customer and contact management.
- Transport and train operations.
- Wagon assignments.
- Manifest processing.
- Container and cargo registration.
- Weighbridge records.
- Yard and slot allocation.
- Customs declarations.
- HS code classification.
- Risk assessment.
- Physical inspection.
- Simulated X-ray examination.
- Customs decisions and holds.
- Duty assessment.
- Invoice generation.
- Payment verification.
- Financial adjustments.
- Warehouse allocation and dispatch.
- Release verification.
- Gate pass issuance.
- Security checks and gate exit.
- Document upload and revision.
- Notifications.
- Audit history.
- Dashboards and reports.

## 6.2 Features Excluded

The following are outside the testing scope because PortFlow is an academic simulation:

- Live FBR or WeBOC communication.
- Live Pakistan Single Window communication.
- Actual bank payment processing.
- Live railway tracking.
- Physical scanner or X-ray hardware integration.
- Real customs clearance transactions.
- Production government infrastructure.

Tests must not claim that simulated operations are verified against these external systems.

# 7. Authentication Testing

Authentication tests must verify:

1. Valid users can log in.
2. Invalid passwords are rejected.
3. Unknown usernames or email addresses are rejected.
4. Inactive accounts cannot authenticate.
5. Passwords are not stored as plaintext.
6. Logout invalidates the relevant session.
7. Anonymous users cannot access protected pages.
8. Password changes follow the configured security rules.
9. Authentication failures do not expose sensitive account information.
10. Administrative account management is restricted.

# 8. Authorization and Role Testing

Each protected operation must be tested against the appropriate role.

Testing must verify:

- Administrators can perform authorized administrative tasks.
- Freight operators can perform assigned transport operations.
- Importers can access their permitted business records.
- Clearing agents can access only authorized customer records.
- Customs inspectors can perform inspection-related operations.
- Customs supervisors can perform authorized customs decisions.
- Financial officers can manage permitted financial operations.
- Warehouse managers can manage warehouse operations.
- Security officers can perform authorized gate security operations.
- Yard operators can perform authorized yard activities.

Additional checks:

1. Unauthorized roles receive an appropriate denial response.
2. Users cannot gain permissions by changing URLs.
3. Users cannot gain permissions by submitting manipulated form data.
4. Users cannot access administrative functions through direct requests.
5. Users cannot change their own role without authorization.
6. Object-level permissions are enforced.
7. Deactivated accounts lose access.
8. Permission checks are applied to both read and write operations.

# 9. Object Ownership Testing

Ownership tests verify that users cannot access another user's restricted records.

Test scenarios include:

- Importer A cannot view Importer B's restricted declarations.
- A clearing agent cannot access an unrelated customer's records.
- An importer cannot modify another importer's container records.
- Users cannot download documents belonging to unauthorized records.
- Users cannot modify object identifiers to bypass ownership checks.
- Restricted financial records remain protected.
- Administrative access follows the documented permission policy.

Both direct URL access and manipulated request payloads must be tested.

# 10. Database and Model Testing

Model tests must verify:

- Required fields.
- Field lengths.
- Valid choices.
- Default values.
- Unique constraints.
- Foreign-key relationships.
- Protected deletion behavior.
- Nullability rules.
- Model validation.
- Historical record preservation.
- Relevant indexes.
- Relationship consistency.

Invalid records should be rejected through the appropriate validation or database constraint.

Tests must distinguish application-level validation from database-level integrity protection.

# 11. Transport and Manifest Testing

Transport tests must verify:

1. Trains can be registered with valid information.
2. Wagon assignments reference valid wagons.
3. Invalid wagon assignments are rejected.
4. Manifest records can be created and processed.
5. Manifest items reference valid containers or cargo records.
6. Duplicate identifiers are rejected where uniqueness is required.
7. Transport arrival is recorded accurately.
8. Arrival records preserve their relevant history.
9. Unauthorized users cannot alter protected transport records.

# 12. Container Lifecycle Testing

Container lifecycle testing is a critical test area.

Tests must verify:

- Valid initial states.
- Permitted status transitions.
- Rejection of invalid transitions.
- Status history preservation.
- Hold activation.
- Hold release authorization.
- Exception handling.
- Cancellation rules.
- Concurrent update protection.
- Consistency between departmental statuses and overall release eligibility.

A container must not transition to an operationally approved state merely because a user submits a status value.

The backend must validate the transition against current records and business rules.

# 13. Yard Management Testing

Yard tests must verify:

1. Valid yards can be registered.
2. Yard zones belong to valid yards.
3. Slots belong to valid zones.
4. Occupied slots cannot be allocated to another container.
5. Capacity restrictions are enforced.
6. Invalid container allocations are rejected.
7. Container movements preserve movement history.
8. Unauthorized users cannot move restricted containers.
9. Allocation changes remain consistent after transaction failure.

# 14. Customs Testing

Customs tests must verify:

- Declaration creation.
- Declaration ownership.
- Declaration item validation.
- HS code assignment.
- Required declaration information.
- Customs review.
- Customs decision recording.
- Customs hold creation.
- Hold release authorization.
- Customs clearance conditions.
- Preservation of decision history.

Tests must include both approved and rejected declarations.

# 15. Risk Assessment and Machine Learning Testing

The machine learning component must be tested separately from customs authorization.

## 15.1 Input Validation

Test:

- Missing input values.
- Invalid numeric values.
- Negative weights where prohibited.
- Invalid HS code references.
- Unsupported origin values.
- Unexpected input types.
- Values outside configured operational ranges.

## 15.2 Risk Assessment Logic

Verify:

- Risk indicators are evaluated correctly.
- Weight discrepancies are calculated correctly.
- Applicable risk rules contribute to the assessment.
- Risk scores remain within the defined range.
- Risk categories match configured thresholds.
- Assessment records preserve their inputs and results.

## 15.3 Machine Learning Model

Verify:

- Model artifacts load successfully.
- Required features are supplied.
- Invalid input is rejected.
- Predictions use the expected feature order.
- Predictions return valid output labels.
- Confidence values are within valid limits.
- Missing model artifacts produce controlled errors.
- Prediction results are recorded where required.
- Model output does not independently approve customs clearance.
- Model output does not independently authorize container release.

## 15.4 Reproducibility

The training dataset, feature definitions, model version, and evaluation results should be documented.

Tests must not depend on an internet connection or a live external prediction service.

# 16. Inspection Testing

Inspection tests must verify:

- Inspection creation.
- Inspector assignment.
- Inspection status changes.
- Inspection findings.
- Checklist completion.
- Simulated X-ray examination records.
- Required inspection completion.
- Inspection failure handling.
- Inspection hold behavior.
- Inspection history preservation.

A required inspection must be completed before the relevant clearance can proceed.

# 17. Financial Testing

Financial functionality requires precise validation.

## 17.1 Duty Assessment

Verify:

- Taxable or assessable values.
- Applicable rates.
- Duty calculation.
- Additional charges.
- Rounding behavior.
- Invalid rates.
- Negative or invalid monetary amounts.
- Calculation reproducibility.

## 17.2 Invoice Testing

Verify:

- Invoice generation.
- Invoice numbering.
- Invoice item totals.
- Subtotals.
- Taxes and additional charges.
- Total payable amount.
- Duplicate invoice prevention where required.
- Invoice status transitions.

## 17.3 Payment Testing

Verify:

- Valid payment recording.
- Payment reference validation.
- Payment amount validation.
- Duplicate payment prevention.
- Payment verification permissions.
- Incorrect payment rejection.
- Partial payment behavior if supported.
- Payment history preservation.

## 17.4 Financial Integrity

Financial operations must be tested for:

- Decimal precision.
- Transaction rollback.
- Concurrent payment submissions.
- Duplicate processing.
- Unauthorized adjustments.
- Consistent invoice and payment balances.

Use decimal-based monetary calculations rather than binary floating-point arithmetic.

# 18. Warehouse Testing

Warehouse tests must verify:

- Warehouse registration.
- Location management.
- Capacity validation.
- Container allocation.
- Dispatch authorization.
- Dispatch completion.
- Duplicate dispatch prevention.
- Warehouse hold enforcement.
- Movement history preservation.

Warehouse clearance must not be assumed merely because a container has been allocated to a warehouse.

# 19. Critical Release and Gate Testing

This is the highest-priority business-rule testing area.

A container must not receive final release approval unless all applicable conditions are satisfied.

Tests must verify:

1. Customs clearance is present.
2. Required inspections are completed.
3. Required financial obligations are satisfied.
4. Warehouse authorization is present where required.
5. Required security checks are completed.
6. No applicable active hold exists.
7. The container is in an eligible lifecycle state.
8. The user has the necessary permission.
9. Current records are revalidated before approval.
10. Gate pass issuance is prevented when any required condition fails.
11. Gate exit is prevented without a valid gate pass.
12. A used, expired, cancelled, or invalid gate pass cannot authorize another exit.
13. Release verification and gate-pass creation preserve transaction integrity.
14. Concurrent release requests cannot create duplicate valid passes.

## 19.1 Negative Release Scenarios

The test suite must explicitly attempt release when:

- Customs clearance is missing.
- Inspection is incomplete.
- A customs hold is active.
- Financial obligations remain unpaid.
- Warehouse authorization is missing.
- Security verification is incomplete.
- The container is in an invalid state.
- The user lacks permission.
- The gate pass has already been used.

Every applicable negative scenario must be rejected.

## 19.2 Positive Release Scenario

A valid release scenario must demonstrate:

1. All required departmental operations are completed.
2. All applicable holds are resolved.
3. Release eligibility is recalculated.
4. An authorized user approves release.
5. A valid gate pass is generated.
6. Security verifies the pass.
7. Gate exit is recorded.
8. Audit history preserves the complete sequence.

# 20. Document and File Upload Testing

File tests must verify:

- Allowed file extensions.
- File size restrictions.
- Content validation where supported.
- Invalid file rejection.
- Secure storage paths.
- File ownership.
- Authorized downloads.
- Revision history.
- Duplicate handling.
- Protection against path traversal.
- Safe error messages.
- Unauthorized file replacement prevention.

File extension checks alone must not be treated as sufficient content validation.

# 21. Audit and Notification Testing

Audit tests must verify:

- Important operations create audit records.
- Actor identity is preserved.
- Event timestamps are recorded.
- Relevant object references are recorded.
- Failed or rejected critical actions are handled according to the audit policy.
- Unauthorized users cannot modify protected audit history.
- Sensitive credentials are not recorded in audit entries.

Notification tests must verify:

- Notifications are generated for configured events.
- Intended recipients are selected correctly.
- Read and unread states work.
- Duplicate notifications are controlled.
- Notification failures do not corrupt the primary business operation.

# 22. Dashboard and Reporting Testing

Dashboard tests must verify:

- Counts reflect actual records.
- Status summaries use correct filters.
- Role-specific dashboards expose permitted information.
- Financial summaries use correct calculations.
- Date filters behave correctly.
- Empty datasets produce valid results.
- Unauthorized users cannot access restricted reports.
- Exported reports match the underlying authorized data.

# 23. User Interface Testing

Frontend and browser testing must verify:

- Navigation links.
- Forms and validation messages.
- Table filtering and pagination.
- Search behavior.
- Status indicators.
- Responsive layouts.
- Empty states.
- Error messages.
- Confirmation before sensitive actions.
- Unauthorized actions are not presented as available.
- Backend authorization remains effective even if the interface is manipulated.

# 24. Security Testing

Security testing must include:

- Authentication bypass attempts.
- Role escalation attempts.
- Object-level authorization failures.
- CSRF protection.
- XSS input handling.
- SQL injection resistance.
- Unsafe file upload attempts.
- Sensitive information exposure.
- Session security.
- Password storage.
- Direct URL access.
- Unauthorized administrative operations.
- Security-sensitive audit protection.

Security tests must validate actual server-side enforcement.

# 25. Transaction and Concurrency Testing

Critical business operations must be tested under transaction failure and concurrent requests.

Test cases include:

1. Failed financial processing rolls back incomplete changes.
2. Failed release approval does not leave a partial gate pass.
3. Duplicate submissions are controlled.
4. Concurrent yard allocation does not overbook a slot.
5. Concurrent payment processing does not duplicate a payment.
6. Concurrent release requests do not produce conflicting approvals.
7. Database constraints preserve relationships.
8. Critical operations use appropriate transaction boundaries.

# 26. Test Data and Fixtures

All test data must be fictional and repeatable.

Recommended test fixtures include:

- One administrator.
- One user for each operational role.
- Two separate importer accounts.
- Two clearing agents.
- Multiple customers.
- Multiple trains and wagons.
- Multiple containers.
- Valid and invalid manifests.
- Available and occupied yard slots.
- Valid and invalid HS codes.
- Approved and rejected customs declarations.
- Completed and incomplete inspections.
- Paid and unpaid invoices.
- Valid and invalid gate passes.
- Active and resolved holds.

Tests must not rely on personal or production customer data.

# 27. Test Environment

The testing environment should be separate from any demonstration or production environment.

Requirements:

- Isolated test database.
- Dedicated test settings where needed.
- Repeatable fixture generation.
- No real payment processing.
- No real government integration.
- No production secrets.
- Controlled file storage.
- Predictable machine learning artifacts.
- Clean test database state.

PostgreSQL should be used for database integration tests where practical, particularly for behavior that differs from SQLite.

# 28. Test Execution Strategy

Testing should be performed in layers:

## Stage 1 — During Development

Run relevant unit tests whenever a service, model, calculation, or business rule changes.

## Stage 2 — During Feature Completion

Run model, integration, permission, and feature tests for the completed application module.

## Stage 3 — During Workflow Integration

Test complete cross-department workflows, including successful and rejected operations.

## Stage 4 — Before Demonstration

Run the full test suite, review failures, verify demonstration data, and manually execute the primary demonstration workflow.

## Stage 5 — After Changes

Repeat relevant regression tests and the full test suite before finalizing a significant release.

# 29. Test Priorities

| Priority | Test Area | Importance |
|---|---|---|
| P0 | Authentication and authorization | Critical |
| P0 | Container release restrictions | Critical |
| P0 | Customs, inspection and hold enforcement | Critical |
| P0 | Financial integrity | Critical |
| P0 | Database transaction integrity | Critical |
| P1 | Container lifecycle | High |
| P1 | Manifest and transport processing | High |
| P1 | Yard management | High |
| P1 | Warehouse operations | High |
| P1 | Document security | High |
| P1 | Audit history | High |
| P2 | Dashboard and reporting | Medium |
| P2 | Notifications | Medium |
| P2 | Interface refinements | Medium |
| P2 | Optional analytics | Medium |

P0 requirements must be completed before optional visual or analytical enhancements.

# 30. Coverage and Quality Targets

The following are project quality targets, not claims of achieved coverage:

- Aim for at least 80% overall backend statement coverage.
- Aim for at least 90% coverage of critical business services.
- Exercise every critical release rejection condition.
- Exercise every defined role against protected operations.
- Test all major financial calculations.
- Test important model constraints.
- Include regression tests for resolved defects.
- Ensure the full test suite passes before demonstration.

Coverage percentages alone do not prove correctness. Test quality and meaningful scenario coverage remain essential.

# 31. Defect Classification

| Severity | Description | Example |
|---|---|---|
| Critical | Security, financial integrity or release-control failure | Unauthorized container release |
| High | Major business workflow cannot operate | Customs clearance cannot be completed |
| Medium | Feature works incorrectly with a workaround | Incorrect report filter |
| Low | Minor interface or presentation issue | Misaligned table heading |

Critical and high-severity defects must be resolved before demonstration.

# 32. Acceptance Test Scenarios

The following scenarios must be demonstrated or automated.

## AC-001 — Successful Authentication

A registered and active user logs in successfully and receives access according to their assigned role.

## AC-002 — Invalid Authentication

An invalid login attempt is rejected without exposing sensitive information.

## AC-003 — Role Restriction

A user cannot perform an operation outside their assigned permissions.

## AC-004 — Ownership Restriction

An importer cannot access another importer's restricted records.

## AC-005 — Container Registration

An authorized freight operator registers a valid arriving container.

## AC-006 — Manifest Processing

An authorized user creates and processes a valid freight manifest.

## AC-007 — Yard Allocation

An available yard slot is allocated successfully, while an occupied slot is rejected.

## AC-008 — Customs Declaration

An authorized clearing agent prepares a declaration for an authorized customer.

## AC-009 — Risk Assessment

The application evaluates configured risk indicators and records an assessment.

## AC-010 — Inspection

An authorized inspector records inspection findings and completion status.

## AC-011 — Customs Hold

An active customs hold prevents the affected container from proceeding to release.

## AC-012 — Duty and Invoice

The application calculates applicable charges and generates a consistent invoice.

## AC-013 — Payment Verification

An authorized financial officer verifies a valid payment and updates the relevant financial state.

## AC-014 — Warehouse Authorization

The warehouse workflow records allocation and required dispatch authorization.

## AC-015 — Release Rejection

The application rejects release when any required clearance is missing.

## AC-016 — Successful Release

A fully eligible container receives release approval and a valid gate pass.

## AC-017 — Gate Exit

Security records exit only after validating an eligible gate pass.

## AC-018 — Audit Verification

The application preserves an auditable history of the important operations performed during the workflow.

# 33. Testing Completion Checklist

The project testing process is complete only when the following checks have been addressed.

- [ ] Authentication tests pass.
- [ ] Role and permission tests pass.
- [ ] Object ownership tests pass.
- [ ] Model validation tests pass.
- [ ] Transport and manifest tests pass.
- [ ] Container lifecycle tests pass.
- [ ] Yard allocation tests pass.
- [ ] Customs workflow tests pass.
- [ ] Risk assessment tests pass.
- [ ] Machine learning tests pass.
- [ ] Inspection tests pass.
- [ ] Financial calculation tests pass.
- [ ] Payment verification tests pass.
- [ ] Warehouse tests pass.
- [ ] Critical release rejection tests pass.
- [ ] Successful release tests pass.
- [ ] Gate exit tests pass.
- [ ] Document security tests pass.
- [ ] Audit tests pass.
- [ ] Dashboard and report tests pass.
- [ ] Transaction and concurrency tests are addressed.
- [ ] Regression suite passes.
- [ ] Manual demonstration workflow is verified.

# 34. Testing Acceptance Criteria

Testing is considered satisfactory when:

1. Critical functional requirements have corresponding verification.
2. P0 business rules are enforced and tested.
3. Unauthorized operations are rejected.
4. Data ownership boundaries are respected.
5. Financial calculations are reproducible.
6. Container release controls cannot be bypassed through ordinary application requests.
7. Failed critical operations preserve database integrity.
8. Machine learning predictions cannot independently authorize release.
9. Audit records preserve important operational history.
10. The full automated test suite passes.
11. Major acceptance scenarios have been demonstrated.
12. No unresolved critical or high-severity defect remains.

# 35. Final Testing Rule

PortFlow is not considered operationally correct merely because its individual modules work.

The complete system must preserve the integrity of the entire dry-port workflow.

**The most important testing objective is to prove that a container cannot leave the facility without every applicable authorization, clearance, verification, and security condition being satisfied.**
