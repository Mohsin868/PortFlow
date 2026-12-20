# PortFlow — Business Workflows

**Project:** PortFlow  
**Document:** Business Workflow Specification  
**Version:** 1.0  
**Status:** Proposed  
**Target Demonstration:** 5 January 2027

---

# 1. Purpose

This document defines the operational workflows of PortFlow, a simulated dry-port, customs, freight and container management system.

It describes how users, departments and system services coordinate to process freight from arrival through final gate exit.

The workflows establish:

- The order of operational activities.
- Which roles may perform each activity.
- Required records and information.
- Preconditions and validation rules.
- Status changes and approval requirements.
- Exceptions, holds and rejection scenarios.
- Transaction-sensitive operations.
- Audit and accountability requirements.

This document must remain consistent with `PROJECT_SCOPE.md`, `REQUIREMENTS.md`, `SYSTEM_ARCHITECTURE.md`, `DATABASE_DESIGN.md` and `DATA_DICTIONARY.md`.

# 2. Operational Principles

## 2.1 Controlled Processing

A container must progress through defined operational stages. Users must not bypass required stages by directly changing status fields.

## 2.2 Role-Based Responsibilities

Each operation must be performed by an authorized role. A user must not approve their own restricted operation when separation of duties is required.

## 2.3 Traceability

Important operations must generate an audit record containing the responsible user, timestamp, action, affected entity and relevant details.

## 2.4 Hold Enforcement

An applicable active hold must prevent the affected operation from proceeding until the hold is formally resolved by an authorized user.

## 2.5 Financial Integrity

Duty calculations, invoices, payments, adjustments and refunds must be recorded using controlled business services and database transactions.

## 2.6 Release Protection

A container must not receive an authorized gate exit merely because its status was manually changed.

The release process must verify all applicable customs, inspection, financial, warehouse and security requirements.

## 2.7 Simulation Boundary

PortFlow simulates operational processes. It does not directly communicate with live customs systems, banks, railway tracking systems, scanners or government platforms.

# 3. Roles and Workflow Responsibilities

| Role | Primary responsibilities |
|---|---|
| Administrator | User management, configuration, reference data and system oversight |
| Freight Operator | Train, wagon, truck and transport movement records |
| Importer | View owned cargo, declarations, invoices and processing progress |
| Clearing Agent | Prepare and manage authorized customer declarations and documents |
| Customs Inspector | Inspect cargo, record findings and recommend decisions |
| Customs Supervisor | Review customs decisions, resolve authorized holds and approve restricted actions |
| Warehouse Manager | Warehouse allocation, storage and dispatch |
| Financial Officer | Duty assessments, invoices, payment verification and adjustments |
| Security Officer | Security checks, gate-pass verification and exit recording |
| Yard Operator | Yard slot allocation, container positioning and movement records |

# 4. End-to-End Operational Overview

The standard import-container workflow follows this sequence:

1. Transport arrival is registered.
2. Freight manifest is created or received.
3. Manifest items and containers are recorded.
4. Container identity and transport information are validated.
5. Weighbridge information is recorded where applicable.
6. Containers are assigned to yard locations.
7. Importer and clearing-agent relationships are verified.
8. Customs declarations and declaration items are prepared.
9. Risk assessment is generated.
10. Required inspection is performed.
11. Customs decision is recorded.
12. Duties are assessed.
13. Invoice is generated.
14. Payment is recorded and verified.
15. Warehouse processing is completed where applicable.
16. Required release conditions are evaluated.
17. Security checks are completed.
18. A gate pass is issued after successful verification.
19. Container exit is recorded.
20. Operational and audit records are retained.

Not every container requires every optional operation. Mandatory steps depend on its cargo type, operational rules, applicable holds and processing requirements.

# 5. Workflow A — Transport Arrival Registration

## Objective

Register an incoming train or truck movement and establish the operational record for its arrival.

## Responsible role

Freight Operator.

## Preconditions

- The user is authenticated.
- The user has freight-operation permissions.
- The transport record is valid.
- Required train, wagon, truck or driver information is available.

## Process

1. Freight Operator opens the transport-arrival module.
2. The operator selects the movement type.
3. The operator selects or creates the relevant train or truck record.
4. Required identification information is entered.
5. Expected arrival information is recorded where available.
6. Actual arrival is recorded when the transport reaches the facility.
7. The system validates required fields and duplicate references.
8. The movement is saved.
9. The system records the responsible operator and timestamp.
10. The movement becomes available for manifest processing.

## Validation

- Transport identifiers must be valid.
- Duplicate active movement references must be rejected where prohibited.
- Arrival timestamps must be valid.
- A completed movement must not be silently reopened.
- A transport movement must reference the appropriate transport type.

## Outputs

- Transport movement record.
- Arrival timestamp.
- Responsible operator.
- Audit event.

## Exceptions

- Missing transport information: reject submission with validation errors.
- Duplicate movement reference: prevent duplicate registration.
- Unauthorized user: deny access and record the security event where appropriate.

# 6. Workflow B — Freight Manifest Processing

## Objective

Create and validate the freight manifest associated with an incoming movement.

## Responsible role

Freight Operator.

## Preconditions

- A valid transport movement exists.
- The operator has manifest-management permission.
- Required freight information is available.

## Process

1. Operator creates a manifest.
2. The manifest reference is entered.
3. The associated train or transport movement is selected.
4. Expected arrival and relevant shipment information are recorded.
5. Manifest items are added.
6. Each item is associated with its relevant container and cargo information.
7. Container identifiers are validated.
8. Required quantities and descriptions are checked.
9. The system checks for prohibited duplicate associations.
10. The manifest is saved in its initial status.
11. The manifest is submitted or marked received through an authorized transition.
12. The system records the submission event.

## Validation

- Manifest reference must satisfy uniqueness rules.
- Required transport relationships must exist.
- Manifest items must contain valid container references.
- A container must not be attached to conflicting active manifest records.
- Invalid or incomplete manifests must not progress to completed processing.

## Outputs

- Manifest.
- Manifest items.
- Container associations.
- Manifest audit history.

## Exceptions

- Duplicate manifest reference: reject.
- Invalid container association: reject the affected item.
- Manifest correction after submission: require an authorized correction process and retain the original audit history.

# 7. Workflow C — Container Registration and Identification

## Objective

Maintain an accurate record of each container handled by PortFlow.

## Responsible roles

Freight Operator and authorized Yard Operator.

## Process

1. A container is identified from the manifest.
2. The system checks whether the container already exists.
3. If it exists, the existing record is retrieved.
4. If it does not exist, a new container record is created.
5. Container number and required characteristics are recorded.
6. Cargo association is established.
7. Ownership and importer relationships are verified.
8. The container is associated with the relevant manifest.
9. Initial operational status is assigned through an approved transition.
10. The event is recorded in the audit history.

## Validation

- Container identifiers must be unique.
- Required container information must be present.
- Invalid container references must be rejected.
- Existing container history must not be overwritten.
- Ownership changes must be controlled and traceable.

## Outputs

- Container record.
- Cargo association.
- Manifest association.
- Container history.

# 8. Workflow D — Weighbridge Recording

## Objective

Record measured container or cargo weight for operational and risk-assessment purposes.

## Responsible role

Authorized weighing or Freight Operator personnel.

## Process

1. Operator selects the relevant container or movement.
2. The container identity is confirmed.
3. Measured weight is entered.
4. Unit of measurement is validated.
5. Weighbridge reference and timestamp are recorded.
6. Operator identity is attached to the record.
7. The record is saved.
8. The system makes the measurement available to authorized risk and customs processes.

## Validation

- Weight must be a positive valid decimal.
- Unit of measurement must be supported.
- A measurement must reference a valid container or permitted operational subject.
- Corrections must preserve historical traceability.
- The system must distinguish declared weight from measured weight.

## Outputs

- Weighbridge record.
- Declared-versus-measured weight information.
- Audit event.

# 9. Workflow E — Yard Allocation and Container Movement

## Objective

Assign a container to a suitable yard location and track its physical movements within the simulated terminal.

## Responsible role

Yard Operator.

## Preconditions

- Container record exists.
- Yard and zone records are active.
- Target slot exists.
- Target slot has sufficient capacity.
- Container is eligible for yard placement.

## Process

1. Operator opens the yard management module.
2. Operator selects the container.
3. Available yards and zones are displayed.
4. Operator selects a suitable slot.
5. The system checks slot capacity and availability.
6. Existing active allocation conflicts are checked.
7. Allocation is saved.
8. Container location and allocation history are updated.
9. A yard movement record is generated when a physical relocation is recorded.
10. The system records the responsible operator.

## Validation

- An occupied slot cannot accept another allocation beyond its capacity.
- A container must not have conflicting active allocations.
- Inactive or unavailable locations cannot be selected.
- Movement history must be retained.
- Relocation must update the active location consistently.

## Outputs

- Yard allocation.
- Current container location.
- Yard movement history.

## Exceptions

- Slot unavailable: require another location.
- Conflicting allocation: reject the operation.
- Container under an operational restriction: enforce the relevant movement policy.

# 10. Workflow F — Importer and Clearing-Agent Authorization

## Objective

Ensure that declarations and cargo-related operations are performed by authorized parties.

## Responsible roles

Administrator, Importer and Clearing Agent.

## Process

1. Importer account and business information are registered.
2. Clearing-agent information is registered.
3. Relevant customer relationships are established.
4. The system records authorization or representation information.
5. Clearing Agent accesses an eligible importer record.
6. The system checks the relationship before allowing restricted operations.
7. Unauthorized access is rejected.
8. Changes to authorization are audited.

## Validation

- Customer relationships must be valid.
- A clearing agent must not access unrelated importer records.
- Disabled or revoked authorization must block future restricted actions.
- Historical declarations must retain their original ownership and authorization context.

## Outputs

- Importer record.
- Clearing-agent record.
- Customer authorization relationship.
- Audit history.

# 11. Workflow G — Customs Declaration Preparation

## Objective

Prepare an import declaration containing cargo, importer, classification and shipment information.

## Responsible role

Clearing Agent or another explicitly authorized user.

## Preconditions

- Container and cargo records exist.
- Importer relationship is valid.
- User is authorized to act for the importer.
- Required shipment information is available.

## Process

1. User opens the customs declaration module.
2. User selects the importer.
3. User selects the relevant container or shipment.
4. Declaration reference and relevant dates are entered.
5. HS code is selected for each applicable declaration item.
6. Declared quantities and values are entered.
7. Country-of-origin information is recorded where required.
8. Declared weight and cargo information are checked.
9. Required supporting documents are attached.
10. System validates the declaration.
11. User saves the draft.
12. User submits the declaration through an authorized action.
13. System records the submission event.

## Validation

- Declaration reference must satisfy uniqueness rules.
- Importer must be valid.
- Declaration items must contain valid HS codes.
- Quantities and declared values must be valid.
- Required supporting information must be present.
- Submitted declarations must not be silently edited.
- Corrections must use controlled amendment procedures.

## Outputs

- Customs declaration.
- Declaration items.
- HS code associations.
- Document associations.
- Submission history.

# 12. Workflow H — HS Code Classification

## Objective

Associate cargo with an appropriate tariff classification from the system's maintained reference data.

## Responsible roles

Clearing Agent and authorized Customs personnel.

## Process

1. User searches the HS code reference catalogue.
2. Relevant code and description are displayed.
3. User selects the proposed classification.
4. System checks whether the code is active.
5. The selected code is associated with the declaration item.
6. Classification information is retained for duty calculation and review.
7. Authorized customs personnel may review or challenge the classification.

## Validation

- Inactive codes cannot be selected for new declarations.
- A declaration item must reference a valid classification.
- The application must not invent official tariff classifications.
- Any demonstration tariff rates must be clearly identified as sample or simulated values.

## Outputs

- HS code association.
- Classification information.
- Review history where applicable.

# 13. Workflow I — Risk Assessment

## Objective

Identify declarations that require additional attention using defined business indicators and an optional machine-learning model.

## Responsible role

System service, with review by authorized Customs personnel.

## Inputs

- Declared cargo information.
- Declared and measured weight.
- Country-of-origin information.
- HS code information.
- Configured risk indicators.
- Relevant historical records where permitted.

## Process

1. Declaration reaches the risk-assessment stage.
2. System collects the permitted input features.
3. Rule-based risk indicators are evaluated.
4. The ML model may generate a supplementary risk prediction.
5. Results are combined according to the configured risk policy.
6. A risk score or category is recorded.
7. The reasons or indicators contributing to the assessment are stored.
8. Authorized Customs personnel review the result.
9. Inspection requirements are assigned according to applicable rules.

## Validation and safeguards

- Missing model features must be handled safely.
- Model failure must not disable essential customs processing.
- Predictions must not be treated as proof of wrongdoing.
- Risk scores must not independently authorize release.
- Model outputs and rule-based indicators must remain distinguishable.
- Risk decisions must be reviewable by authorized users.

## Outputs

- Risk assessment.
- Risk indicators.
- Model prediction information where available.
- Inspection recommendation or requirement.

# 14. Workflow J — Physical Inspection

## Objective

Record the outcome of a physical cargo or container inspection.

## Responsible role

Customs Inspector.

## Preconditions

- A valid declaration or inspection subject exists.
- Inspector has inspection permission.
- Inspection requirement or authorized inspection request exists.

## Process

1. Inspector opens the inspection queue.
2. Inspector selects the relevant container or declaration.
3. Inspection record is created.
4. Inspection type and checklist are selected.
5. Relevant examination activities are recorded.
6. Findings are entered.
7. Supporting evidence or permitted documents are attached.
8. Inspector records the outcome.
9. Inspection is submitted for completion or review.
10. System updates the inspection status through an approved transition.
11. Audit event is generated.

## Validation

- Findings must be linked to the relevant inspection.
- Completed inspections must retain their history.
- Required checklist items must be addressed.
- Restricted findings must be reviewed according to customs policy.
- Inspectors must not alter another inspector's completed record without an authorized correction process.

## Outputs

- Inspection record.
- Inspection findings.
- Checklist results.
- Inspection outcome.

# 15. Workflow K — Simulated X-Ray Examination

## Objective

Maintain a record of a simulated X-ray examination without claiming live scanner integration.

## Responsible role

Customs Inspector or specifically authorized examination personnel.

## Process

1. Authorized user creates an X-ray examination record.
2. Container and inspection references are selected.
3. Examination date and operator are recorded.
4. Simulated result is selected or entered.
5. Relevant observations are documented.
6. Supporting demonstration evidence may be attached.
7. Examination result is saved.
8. Authorized customs personnel review any flagged result.

## Validation

- Examination must reference a valid subject.
- Results must be clearly marked as simulated where appropriate.
- A simulated result must not be represented as a live scanner reading.
- Flagged findings must follow the applicable inspection or hold procedure.

## Outputs

- X-ray examination record.
- Examination result.
- Associated inspection history.

# 16. Workflow L — Customs Decision and Hold Management

## Objective

Record authorized customs decisions and enforce restrictions arising from unresolved issues.

## Responsible roles

Customs Inspector and Customs Supervisor.

## Process

1. Customs personnel review the declaration.
2. Relevant risk and inspection information is examined.
3. Supporting documents are reviewed.
4. Customs decision is recorded.
5. Where an issue exists, a customs hold is created.
6. Hold reason and applicable scope are recorded.
7. Responsible parties are notified.
8. Required corrective action is performed.
9. Authorized personnel review the correction.
10. Hold is released or maintained through a controlled action.
11. Final customs decision is recorded.

## Hold rules

- An active applicable hold blocks affected release operations.
- Only authorized personnel may resolve restricted holds.
- Hold creation and release must be audited.
- A user must not remove a hold merely by editing a status field.
- The reason, creator, resolution and timestamps must be retained.

## Outputs

- Customs decision.
- Customs hold.
- Hold-resolution history.
- Customs status history.

# 17. Workflow M — Duty Assessment

## Objective

Calculate the simulated duties and charges associated with a customs declaration.

## Responsible role

Financial Officer, with authorized customs reference data.

## Process

1. Financial Officer selects an eligible declaration.
2. System retrieves declaration items.
3. System retrieves configured HS code rates and applicable sample charges.
4. Assessable values and quantities are validated.
5. Applicable duty components are calculated.
6. Line-level totals are calculated.
7. Overall assessment is generated.
8. Calculation inputs and rates are retained.
9. Authorized user reviews the assessment.
10. Assessment is finalized through an approved transition.

## Validation

- Monetary values must use decimal precision.
- Negative or invalid quantities must be rejected.
- Configured rates must be valid.
- Calculations must use a consistent rounding policy.
- Historical assessments must retain the rates and inputs used at calculation time.
- A finalized assessment must not be silently overwritten.

## Outputs

- Duty assessment.
- Duty calculation breakdown.
- Assessment timestamp.
- Financial audit record.

## Important limitation

Duty values and tariff rates used in the academic demonstration must be identified as simulated data unless verified against an appropriate authoritative source.

# 18. Workflow N — Invoice Generation

## Objective

Generate an invoice from an approved duty assessment and other permitted charges.

## Responsible role

Financial Officer.

## Preconditions

- A valid duty assessment exists.
- Assessment is eligible for invoicing.
- Relevant financial records are available.

## Process

1. Financial Officer selects the assessment.
2. System retrieves applicable charge components.
3. Invoice items are created.
4. Subtotals and totals are calculated.
5. Invoice reference is generated.
6. Invoice is saved.
7. Invoice status is assigned.
8. Authorized user reviews or issues the invoice.
9. Invoice becomes visible to the relevant importer or authorized clearing agent.

## Validation

- Invoice references must be unique.
- Invoice items must contain valid monetary values.
- Total must equal the sum of invoice items according to the rounding policy.
- Issued invoices must not be silently edited.
- Adjustments must be represented by controlled financial records.

## Outputs

- Invoice.
- Invoice items.
- Amount payable.
- Invoice history.

# 19. Workflow O — Payment Recording and Verification

## Objective

Record and verify simulated payments against an issued invoice.

## Responsible role

Financial Officer.

## Process

1. Financial Officer opens an issued invoice.
2. Payment reference and amount are entered.
3. Payment method is selected from supported demonstration options.
4. Payment date is recorded.
5. System validates amount and invoice association.
6. Payment record is saved.
7. Financial Officer verifies the payment.
8. System calculates the remaining balance.
9. Invoice status is updated through an authorized transition.
10. Audit event is generated.

## Validation

- Payment amount must be positive.
- Payment must reference a valid invoice.
- Duplicate payment references must be rejected where applicable.
- Payment totals must not exceed permitted invoice balance unless an authorized overpayment workflow exists.
- An unverified payment must not satisfy the release financial requirement.
- Reversal and adjustment operations must preserve the original payment history.

## Outputs

- Payment record.
- Verification status.
- Remaining invoice balance.
- Updated invoice status.

## Simulation boundary

Payment verification is performed within PortFlow's demonstration environment. No real bank transaction or payment gateway confirmation is implied.

# 20. Workflow P — Financial Adjustment

## Objective

Correct an eligible financial record without destroying the original transaction history.

## Responsible role

Financial Officer or authorized supervisor.

## Process

1. User identifies the financial record requiring correction.
2. User selects an authorized adjustment operation.
3. Reason is entered.
4. Adjustment amount and type are validated.
5. System checks the original transaction.
6. Adjustment is saved as a separate record.
7. Relevant invoice or balance information is recalculated.
8. Adjustment is audited.
9. Restricted adjustments are reviewed by an authorized supervisor.

## Validation

- Adjustment must reference a valid financial record.
- Reason is mandatory.
- Original transaction must remain traceable.
- Unauthorized users cannot create restricted adjustments.
- Adjustment must not create an invalid negative balance.

# 21. Workflow Q — Warehouse Allocation and Dispatch

## Objective

Manage warehouse storage and dispatch where cargo requires warehouse handling.

## Responsible role

Warehouse Manager.

## Process

1. Warehouse Manager reviews eligible cargo.
2. Cargo is selected for warehouse processing.
3. Suitable warehouse location is selected.
4. Capacity and availability are checked.
5. Warehouse allocation is created.
6. Storage and movement information is recorded.
7. Dispatch request is created when cargo is ready.
8. Dispatch details are validated.
9. Warehouse Manager authorizes dispatch.
10. Dispatch record is saved.
11. Related operational status and history are updated.

## Validation

- Warehouse location must be active.
- Allocation must respect capacity.
- Conflicting active allocations must be prevented.
- Dispatch must reference a valid allocation or permitted cargo record.
- Dispatch must not bypass applicable customs or financial restrictions.
- Warehouse records must retain their history.

## Outputs

- Warehouse allocation.
- Warehouse location.
- Dispatch record.
- Warehouse history.

# 22. Workflow R — Final Release Verification

## Objective

Evaluate whether a container satisfies every applicable condition for release.

## Responsible roles

System release-verification service and authorized Customs, Finance, Warehouse and Security personnel.

## Preconditions

- Container exists.
- Relevant declaration and operational records are available.
- Required processing stages have been completed.

## Verification checklist

The system must evaluate:

1. Container identity and ownership association are valid.
2. Required customs declaration is in an eligible state.
3. Customs decision permits release.
4. No applicable active customs hold exists.
5. Required inspection is completed.
6. Inspection findings do not contain unresolved release blockers.
7. Required duties and charges have been assessed.
8. Required payments are verified.
9. No applicable financial hold exists.
10. Required warehouse authorization or dispatch is completed.
11. Security checks are completed.
12. No other applicable operational restriction exists.

## Process

1. Authorized user requests release verification.
2. System retrieves the current container state.
3. System evaluates each applicable release condition.
4. System identifies failed or incomplete conditions.
5. A verification result is created.
6. If any mandatory condition fails, release is blocked.
7. If all applicable conditions pass, the container becomes eligible for gate-pass issuance.
8. Verification outcome and reasons are retained.
9. Any later material change must trigger a fresh verification before gate exit.

## Critical rules

- Verification must be performed using current records.
- Old successful verification must not override a newly created hold.
- The system must not rely only on frontend validation.
- The verification service must be executed server-side.
- Release must fail safely if required data cannot be evaluated.
- Verification does not itself prove that the container has physically exited.

## Outputs

- Release verification record.
- Passed and failed checks.
- Blocking reasons.
- Verification timestamp and responsible actor.

# 23. Workflow S — Gate Pass Issuance

## Objective

Issue a controlled gate-pass record for a container that has passed release verification.

## Responsible roles

Authorized Security Officer and release-verification service.

## Preconditions

- Current release verification is successful.
- No new applicable hold exists.
- Container is eligible for exit.
- User has gate-pass issuance permission.

## Process

1. Security Officer opens the eligible release queue.
2. Container and release verification are selected.
3. System rechecks relevant release conditions.
4. Gate-pass reference is generated.
5. Gate-pass record is created.
6. Relevant identity, container and authorization information is recorded.
7. Gate pass becomes available for authorized verification.
8. Issuance is recorded in the audit history.

## Validation

- Gate pass must have a unique reference.
- Gate pass must reference a valid container.
- Gate pass must be based on a successful current verification.
- A blocked container must not receive an active gate pass.
- Duplicate active gate passes must be prevented unless an explicitly authorized replacement workflow exists.

# 24. Workflow T — Security Check and Gate Exit

## Objective

Verify the authorized gate pass and record the physical exit event.

## Responsible role

Security Officer.

## Process

1. Security Officer retrieves the gate-pass record.
2. Container identity is confirmed.
3. Gate-pass validity is checked.
4. Gate-pass status is checked.
5. Current release conditions are revalidated.
6. Any applicable hold or restriction is checked again.
7. Security inspection is recorded.
8. If checks pass, the exit is authorized.
9. Actual exit date and time are recorded.
10. Gate event is saved.
11. Gate pass is marked used or completed.
12. Container lifecycle status is updated through the approved service.
13. Audit history is generated.

## Validation

- Invalid or expired gate pass must be rejected.
- Used gate pass must not authorize another exit.
- Container identity must match the gate pass.
- Current holds must block exit.
- Exit must not be recorded before successful security verification.
- Repeated exit submissions must not create duplicate exit events.

## Outputs

- Security check.
- Gate event.
- Exit timestamp.
- Final container status.
- Audit event.

# 25. Workflow U — Document Upload and Revision

## Objective

Manage supporting operational documents while preserving document history and access control.

## Responsible roles

Users with permission to upload or manage the relevant document category.

## Process

1. User selects the relevant business record.
2. User chooses a document category.
3. User uploads a file.
4. System validates file type, size and permitted extension.
5. System generates a safe storage name.
6. Document metadata is saved.
7. File access is restricted according to role and ownership.
8. A new revision is created when an authorized replacement occurs.
9. Historical revision metadata is retained.
10. Access and important document actions are audited.

## Security requirements

- Never trust the original filename.
- Validate uploaded content, not just the extension.
- Enforce upload size limits.
- Prevent path traversal.
- Restrict access to authorized users.
- Avoid exposing private files through unrestricted public media URLs.
- Do not execute uploaded files.
- Retain revision and ownership information.

# 26. Workflow V — Notification Processing

## Objective

Inform relevant users about important operational events.

## Trigger examples

- Manifest submitted.
- Declaration submitted.
- Inspection scheduled or completed.
- Customs hold created or released.
- Invoice issued.
- Payment verified.
- Warehouse dispatch authorized.
- Release verification blocked or approved.
- Gate pass issued.
- Container exit recorded.

## Process

1. A business operation completes.
2. The responsible service identifies the notification event.
3. Relevant recipients are determined.
4. Notification record is created.
5. User can view the notification.
6. Read status is updated when opened.
7. Notification history is retained according to the system policy.

## Rules

- Notifications must not be the authoritative source of business status.
- Failure to create a secondary notification must not reverse an already committed primary operation.
- Notifications must not expose information to unauthorized recipients.

# 27. Workflow W — Audit and Accountability

## Objective

Maintain a traceable history of important business and security operations.

## Audited actions include

- User creation and role changes.
- Login and relevant authentication events.
- Manifest creation and submission.
- Container registration and movement.
- Declaration submission and amendment.
- Inspection completion.
- Customs decisions and hold changes.
- Duty assessments and invoice issuance.
- Payment verification and reversal.
- Warehouse allocation and dispatch.
- Release verification.
- Gate-pass issuance.
- Security checks and gate exits.
- Document upload and revision.
- Administrative configuration changes.

## Audit record information

Where applicable, an audit record should include:

- Acting user.
- Action name.
- Entity type.
- Entity identifier.
- Timestamp.
- Relevant before-and-after values.
- Reason or remarks.
- Request or correlation reference where available.

## Rules

- Audit history must not be editable by ordinary users.
- Important business operations must not depend on users manually creating audit entries.
- Sensitive values such as passwords, session tokens and secret keys must never be logged.
- Audit access must be restricted.
- Audit records must be retained according to the project's retention policy.

# 28. Workflow X — Exception and Hold Handling

## Objective

Provide predictable behavior when an operational stage cannot proceed.

## Common exception categories

| Exception | Expected system behavior |
|---|---|
| Invalid manifest | Reject submission and display validation errors |
| Duplicate container association | Prevent conflicting association |
| Missing declaration information | Block declaration submission |
| Inactive HS code | Reject classification selection |
| High-risk assessment | Route for authorized review |
| Failed inspection | Record findings and enforce applicable restriction |
| Active customs hold | Block affected release operation |
| Unverified payment | Block financial clearance |
| Insufficient warehouse capacity | Reject allocation |
| Invalid gate pass | Reject exit authorization |
| New hold after verification | Invalidate eligibility and require re-verification |
| Unauthorized operation | Deny action and preserve appropriate security history |
| Database failure during critical operation | Roll back the transaction |
| Notification failure | Preserve committed primary business operation |

## General exception-handling rules

1. Never silently discard failed operations.
2. Return clear validation messages.
3. Preserve existing valid records.
4. Roll back partially completed critical transactions.
5. Record important failures where appropriate.
6. Do not reveal sensitive internal error details to ordinary users.
7. Require authorized corrective action.
8. Re-evaluate dependent conditions after corrections.

# 29. Workflow Y — Administrative Configuration

## Objective

Allow authorized administrators to manage system configuration and reference data.

## Responsible role

Administrator.

## Supported activities

- User account administration.
- Role assignment.
- Account activation and deactivation.
- HS code reference management.
- Sample tariff configuration.
- Yard and warehouse setup.
- Risk-indicator configuration.
- Operational reference data management.
- System-level monitoring.

## Rules

- Administrative operations must be permission-checked server-side.
- Role changes must be audited.
- Critical configuration changes must be validated.
- Historical transactions must not be silently rewritten when reference data changes.
- The system must prevent unauthorized self-escalation of privileges.

# 30. Transaction and Consistency Requirements

The following operations require particular attention to database transaction boundaries:

| Operation | Consistency requirement |
|---|---|
| Container allocation | Prevent concurrent conflicting active allocations |
| Yard movement | Update current location and movement history consistently |
| Declaration submission | Validate and transition as one controlled operation |
| Customs hold creation | Ensure hold and relevant status changes remain consistent |
| Duty finalization | Preserve calculation inputs and finalized assessment |
| Invoice generation | Create invoice and invoice items consistently |
| Payment verification | Update payment and invoice balance consistently |
| Financial adjustment | Preserve original and adjustment records |
| Warehouse allocation | Prevent concurrent capacity over-allocation |
| Release verification | Evaluate current authoritative records |
| Gate-pass issuance | Recheck eligibility and prevent duplicate active issuance |
| Gate exit | Prevent duplicate exit and consume the gate pass consistently |

Use Django `transaction.atomic()` for critical multi-record operations.

Use database constraints and appropriate locking where necessary. Application-level checks alone are not sufficient for concurrent operations.

# 31. Workflow Authorization Matrix

The following matrix describes the expected primary responsibilities. Additional permissions may be granted only through explicitly defined authorization rules.

| Operation | Primary role |
|---|---|
| Manage users and roles | Administrator |
| Register transport movement | Freight Operator |
| Create and submit manifest | Freight Operator |
| Register containers | Freight Operator |
| Record weighbridge measurement | Authorized Freight Operator |
| Allocate yard slot | Yard Operator |
| Prepare customs declaration | Clearing Agent |
| Review risk assessment | Customs Inspector / Supervisor |
| Record inspection | Customs Inspector |
| Approve restricted customs decision | Customs Supervisor |
| Manage customs holds | Customs Supervisor |
| Finalize duty assessment | Financial Officer |
| Issue invoice | Financial Officer |
| Verify payment | Financial Officer |
| Manage financial adjustment | Financial Officer / authorized supervisor |
| Allocate warehouse space | Warehouse Manager |
| Authorize warehouse dispatch | Warehouse Manager |
| Perform security check | Security Officer |
| Issue gate pass | Authorized Security Officer |
| Record gate exit | Security Officer |
| View own cargo and financial information | Importer |
| View permitted operational reports | Authorized role |

# 32. Workflow Completion Criteria

The workflow specification is considered implementation-ready when:

- Every critical operation has an identified responsible role.
- Every workflow defines preconditions and validation rules.
- Container processing has a consistent lifecycle.
- Customs decisions and holds are enforceable.
- Financial operations preserve monetary consistency.
- Yard and warehouse capacity restrictions are enforced.
- Release verification checks current authoritative records.
- Gate-pass issuance cannot bypass release requirements.
- Gate exit cannot occur with an invalid or blocked gate pass.
- Important operations create audit history.
- Failure handling prevents partial critical transactions.
- Tests cover both successful and rejected workflow paths.

# 33. Final Business Rule

**A container may leave PortFlow's simulated dry-port facility only after all applicable customs, inspection, financial, warehouse and security requirements have been satisfied.**

No individual status field, user-interface action, ML prediction, notification or previously successful verification may independently override this rule.

The backend must enforce this rule through controlled services, authorization checks, current database records, transaction management and automated tests.
