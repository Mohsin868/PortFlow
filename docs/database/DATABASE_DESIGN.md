# PortFlow — Database Design Specification

**Project:** PortFlow  
**Document:** Database Design  
**Version:** 1.0  
**Status:** Proposed  
**Database:** PostgreSQL 18  
**ORM:** Django ORM  
**Target Demonstration:** 5 January 2027

---

# 1. Purpose

This document defines the proposed relational database architecture for PortFlow.

It establishes:

- Main database entities.
- Entity responsibilities.
- Relationships and cardinality.
- Primary and foreign key strategy.
- Unique and check constraints.
- Indexing strategy.
- Data integrity rules.
- Status and history management.
- Financial data handling.
- Audit and accountability requirements.
- Database implementation considerations.

This document is the foundation for the later Django model implementation.

The final database schema must be reviewed against the functional requirements and business workflows before the first migration.

# 2. Database Design Principles

The database must follow these principles:

1. Maintain relational integrity.
2. Avoid unnecessary duplication.
3. Use meaningful foreign-key relationships.
4. Use explicit status values.
5. Enforce important rules at the database level wherever practical.
6. Use decimal fields for monetary values.
7. Store timestamps consistently.
8. Record important operational history.
9. Protect financial and clearance records from accidental deletion.
10. Use indexes for frequently queried fields.
11. Avoid storing information that can be reliably derived.
12. Use transactions for multi-record business operations.
13. Apply ownership and assignment restrictions at the application layer.
14. Keep historical records for important decisions.
15. Do not use database status fields as a substitute for validating business workflows.

# 3. Database Technology

## 3.1 Primary Database

PostgreSQL 18.

## 3.2 ORM

Django ORM.

## 3.3 Primary Key Strategy

Use Django's `BigAutoField` as the default primary key unless a particular entity requires another identifier.

Internal database IDs will be separate from human-readable business identifiers.

Examples:

- Container number.
- Manifest number.
- Declaration reference.
- Invoice number.
- Payment reference.
- Gate-pass number.

Business identifiers should have appropriate uniqueness constraints.

## 3.4 Timestamp Strategy

Use timezone-aware Django datetime fields.

Common fields:

- `created_at`
- `updated_at`

Use `created_at` for creation time and `updated_at` for the most recent modification.

Operational events should have their own event timestamps rather than relying only on a record's last modification time.

## 3.5 Monetary Data

Use `DecimalField`, never Python floating-point arithmetic, for monetary values.

Examples:

- Customs duty.
- Taxes.
- Handling charges.
- Storage charges.
- Invoice totals.
- Payments.
- Outstanding balances.

The application should use an explicitly documented currency, initially PKR.

## 3.6 Deletion Strategy

Deletion behavior must reflect the importance of the record.

Recommended approach:

- Historical financial records: protected from deletion.
- Customs decisions: protected from deletion.
- Inspection records: protected from deletion.
- Audit records: protected from ordinary deletion.
- Operational master data: deactivate instead of deleting when referenced.
- Temporary or unreferenced draft records: deletion may be permitted where appropriate.

Use `PROTECT`, `SET_NULL`, or `CASCADE` deliberately.

Do not apply `CASCADE` indiscriminately to operational history.

# 4. Application and Database Boundaries

The database will be organized around the following Django applications:

| Application | Database responsibility |
|---|---|
| accounts | Users and authentication extensions |
| core | Shared reference data and base utilities |
| customers | Importers and clearing agents |
| transport | Trains, wagons, trucks and manifests |
| cargo | Containers and cargo declarations |
| yard | Yard zones, slots and movements |
| customs | Tariff codes, declarations and decisions |
| inspections | Inspection assignments and findings |
| finance | Assessments, invoices and payments |
| warehouse | Storage and dispatch |
| security | Security checks, gate passes and exits |
| documents | Document metadata and generated files |
| risk | Risk assessments and model history |
| notifications | User notifications |
| reports | Reporting queries and exports |
| audit | Operational audit events |

The final model placement may be adjusted if a clearer ownership boundary is identified.

# 5. Entity Relationship Overview

The following diagram shows the principal relationships.

```mermaid
erDiagram
    USER ||--o{ MANIFEST : creates
    USER ||--o{ CUSTOMS_DECLARATION : submits

    IMPORTER ||--o{ CONTAINER : owns
    CLEARING_AGENT ||--o{ CUSTOMS_DECLARATION : handles

    TRAIN ||--o{ TRAIN_WAGON_ASSIGNMENT : has
    WAGON ||--o{ TRAIN_WAGON_ASSIGNMENT : assigned_to
    TRAIN ||--o{ TRANSPORT_MOVEMENT : operates
    TRUCK ||--o{ TRANSPORT_MOVEMENT : operates
    TRANSPORT_MOVEMENT ||--o{ MANIFEST : carries
    MANIFEST ||--o{ MANIFEST_ITEM : contains
    CONTAINER ||--o{ MANIFEST_ITEM : listed_in

    CONTAINER ||--o{ CUSTOMS_DECLARATION : has
    CUSTOMS_DECLARATION ||--o{ CUSTOMS_DECLARATION_ITEM : contains
    HS_CODE ||--o{ CUSTOMS_DECLARATION_ITEM : classifies
    CUSTOMS_DECLARATION ||--o{ CUSTOMS_DECISION : receives

    CONTAINER ||--o{ INSPECTION : undergoes
    CONTAINER ||--o{ RISK_ASSESSMENT : assessed
    CONTAINER ||--o{ YARD_MOVEMENT : moves

    CUSTOMS_DECLARATION ||--o{ DUTY_ASSESSMENT : assessed
    DUTY_ASSESSMENT ||--o{ INVOICE : generates
    INVOICE ||--o{ PAYMENT : receives

    CONTAINER ||--o{ WAREHOUSE_ALLOCATION : allocated
    CONTAINER ||--o{ SECURITY_CHECK : checked
    CONTAINER ||--o{ GATE_PASS : released_by

    USER ||--o{ AUDIT_EVENT : performs
```

Note: the diagram is a conceptual overview. Detailed entities and actual foreign keys are defined in the following sections.

# 6. Accounts and Authentication Entities

## 6.1 User

**Django model:** `User`  
**Application:** accounts  
**Base class:** `AbstractUser`

Purpose:

Stores user authentication and account information.

Proposed fields:

| Field | Type | Description |
|---|---|---|
| id | BigAutoField | Primary key |
| username | UsernameField | Unique login username |
| email | EmailField | User email |
| first_name | CharField | First name |
| last_name | CharField | Last name |
| password | PasswordField | Django password hash |
| is_active | BooleanField | Account enabled status |
| is_staff | BooleanField | Django admin access flag |
| is_superuser | BooleanField | Superuser flag |
| employee_id | CharField, nullable | Internal employee identifier |
| phone_number | CharField, nullable | Contact number |
| created_at | DateTimeField | Account creation |
| updated_at | DateTimeField | Last update |

Additional inherited fields will follow Django's `AbstractUser`.

Important decisions:

- Set `AUTH_USER_MODEL = "accounts.User"` before the first migration.
- Use Django Groups and Permissions for role-based authorization.
- Do not create a second competing role-permission system.
- A user may belong to more than one group if the authorization design requires it.
- Keep staff and superuser flags separate from operational job roles.
- Do not store plaintext passwords.

## 6.2 User Profile

**Model:** `UserProfile`  
**Application:** accounts

Purpose:

Stores optional profile and operational information.

Proposed fields:

- id
- user — OneToOneField to User
- profile_photo — optional image
- department — optional text
- designation — optional text
- address — optional text
- created_at
- updated_at

A profile is optional. Authentication must not depend on its existence.

# 7. Customer Entities

## 7.1 Importer

**Application:** customers

Purpose:

Represents the business or individual importing cargo.

Proposed fields:

- id
- importer_code — unique business reference
- business_name
- registration_number
- tax_registration_number — optional
- contact_person
- email
- phone_number
- address
- city
- country
- status
- created_at
- updated_at

Constraints:

- importer_code must be unique.
- Required business identification fields must be validated.
- Deactivation must not delete historical cargo records.

## 7.2 Clearing Agent

**Application:** customers

Purpose:

Represents an authorized clearing agency or agent.

Proposed fields:

- id
- agent_code — unique
- agency_name
- license_number
- contact_person
- email
- phone_number
- address
- status
- created_at
- updated_at

Constraints:

- Agent code must be unique.
- License information should be validated where required.
- Inactive agents must not receive new assignments.

## 7.3 Customer Contact

**Application:** customers

Purpose:

Supports additional contacts for importers or agencies.

Proposed fields:

- id
- importer — nullable foreign key
- clearing_agent — nullable foreign key
- contact_name
- designation
- email
- phone_number
- is_primary
- created_at

Business rule:

A contact must belong to an importer or clearing agent, not neither and not both.

This should be enforced through an appropriate database check constraint.

# 8. Transport Entities

## 8.1 Train

**Application:** transport

Purpose:

Represents a freight train movement.

Proposed fields:

- id
- train_number — unique
- train_name — optional
- origin_station
- destination_station
- scheduled_arrival
- actual_arrival — nullable
- scheduled_departure — nullable
- actual_departure — nullable
- status
- created_at
- updated_at

## 8.2 Wagon

**Application:** transport

Purpose:

Represents an individual freight wagon.

Proposed fields:

- id
- wagon_number — unique
- wagon_type
- capacity_kg
- status
- created_at
- updated_at

Capacity must be greater than zero.

## 8.3 Train Wagon Assignment

**Application:** transport

Purpose:

Records which wagons belong to a particular train movement.

Proposed fields:

- id
- train — foreign key
- wagon — foreign key
- sequence_number
- assigned_at

Constraints:

- A wagon must not appear twice in the same train assignment.
- Sequence numbers should be unique within a train.

This entity also preserves historical train composition.

## 8.4 Truck

**Application:** transport

Purpose:

Stores truck information for road transport operations.

Proposed fields:

- id
- registration_number — unique
- vehicle_type
- capacity_kg
- owner_name
- status
- created_at
- updated_at

## 8.5 Driver

**Application:** transport

Purpose:

Stores driver information associated with transport movements.

Proposed fields:

- id
- full_name
- identification_reference
- license_number
- phone_number
- license_expiry — optional
- status
- created_at
- updated_at

Sensitive identity information must be limited to what the academic workflow genuinely requires.

## 8.6 Transport Movement

**Application:** transport

Purpose:

Records a road or rail movement associated with a freight operation.

Proposed fields:

- id
- movement_reference — unique
- movement_type
- train — nullable foreign key for rail movements
- truck — nullable foreign key for road movements
- driver — nullable foreign key
- origin
- destination
- planned_arrival
- actual_arrival
- planned_departure
- actual_departure
- status
- created_at
- updated_at

A movement must reference exactly one appropriate transport asset: a train for a rail movement or a truck for a road movement. The other asset reference must be null. Enforce this rule with a database check constraint and service-layer validation.

# 9. Cargo and Container Entities

## 9.1 Container

**Application:** cargo

Purpose:

Represents the main cargo-handling unit and central operational entity.

Proposed fields:

- id
- container_number — unique
- container_type
- size
- importer — foreign key
- gross_weight_kg
- tare_weight_kg
- declared_weight_kg
- seal_number — optional
- origin_country
- destination
- arrival_date
- current_status
- created_at
- updated_at

Constraints:

- Container number must be unique.
- Weights cannot be negative.
- Gross weight must not be less than tare weight.
- Size and type must use controlled choices.
- Status changes must follow approved transitions.

ManifestItem is the authoritative record of a container's membership in a manifest. A container may appear in multiple manifests over time, and historical manifest-item records must be retained. Do not duplicate this relationship with a current_manifest foreign key on Container.

## 9.2 Cargo Item

**Application:** cargo

Purpose:

Stores declared goods associated with a container.

Proposed fields:

- id
- container — foreign key
- description
- hs_code — foreign key
- quantity
- unit_of_measure
- declared_unit_value
- declared_total_value
- country_of_origin
- created_at
- updated_at

Constraints:

- Quantity must be positive.
- Monetary values cannot be negative.
- Total value must be calculated or validated consistently.
- HS code must reference a valid tariff record.

## 9.3 Weighbridge Record

**Application:** cargo

Purpose:

Stores actual or simulated weight readings.

Proposed fields:

- id
- container — foreign key
- recorded_weight_kg
- reading_type
- weighbridge_reference
- recorded_by — foreign key to User
- recorded_at
- remarks

A container can have multiple readings.

Weight discrepancies may be used by the risk assessment service.

# 10. Manifest Entities

## 10.1 Manifest

**Application:** transport

Purpose:

Represents a freight manifest.

Proposed fields:

- id
- manifest_number — unique
- transport_movement — nullable foreign key until operational submission
- origin
- destination
- declared_container_count
- status
- prepared_by — foreign key to User
- submitted_at — nullable
- received_at — nullable
- created_at
- updated_at

A manifest may remain unlinked to a transport movement while in draft. It must reference a valid TransportMovement before submission or operational receipt.

## 10.2 Manifest Item

**Application:** transport

Purpose:

Links containers to manifests.

Proposed fields:

- id
- manifest — foreign key
- container — foreign key
- wagon — nullable foreign key
- sequence_number
- declared_weight_kg
- remarks

Constraints:

- A container must not be duplicated within the same manifest.
- A wagon assignment must be valid for the relevant train when supplied.
- Declared weight must be non-negative.

# 11. Yard Management Entities

## 11.1 Yard

**Application:** yard

Purpose:

Represents a terminal yard.

Proposed fields:

- id
- yard_code — unique
- yard_name
- description
- location
- status
- created_at
- updated_at

## 11.2 Yard Zone

**Application:** yard

Purpose:

Divides a yard into operational zones.

Proposed fields:

- id
- yard — foreign key
- zone_code
- zone_name
- zone_type
- capacity
- status

Constraints:

- Zone code must be unique within a yard.
- Capacity must be positive.

## 11.3 Yard Slot

**Application:** yard

Purpose:

Represents an individual container storage position.

Proposed fields:

- id
- zone — foreign key
- slot_code
- slot_type
- maximum_weight_kg
- status
- created_at
- updated_at

Constraints:

- Slot code must be unique within its zone.
- Weight capacity must be positive.
- Occupancy must be validated before allocation.

## 11.4 Yard Allocation

**Application:** yard

Purpose:

Records a container's allocation to a yard slot.

Proposed fields:

- id
- container — foreign key
- yard_slot — foreign key
- allocated_by — foreign key to User
- allocated_at
- released_at — nullable
- status
- remarks

Important rule:

A container must not have multiple simultaneous active yard allocations unless the business model explicitly supports it.

A slot must not be assigned to multiple active containers.

Use transaction-safe allocation and appropriate database constraints.

## 11.5 Yard Movement

**Application:** yard

Purpose:

Records movement between yard locations.

Proposed fields:

- id
- container — foreign key
- from_slot — nullable foreign key
- to_slot — nullable foreign key
- moved_by — foreign key to User
- movement_reason
- moved_at
- remarks

Movement records must preserve the historical location trail.

# 12. Customs Entities

## 12.1 HS Code

**Application:** customs

Purpose:

Stores reference information for Harmonized System tariff classifications.

Proposed fields:

- id
- code — unique
- description
- chapter
- heading
- subheading
- duty_rate
- tax_rate
- effective_from
- effective_to — nullable
- is_active
- created_at
- updated_at

Important:

Tariff values in the academic project are sample reference data and must not be represented as verified current government rates.

Rates should be stored as decimal percentages.

## 12.2 Customs Declaration

**Application:** customs

Purpose:

Represents an import declaration for a container.

Proposed fields:

- id
- declaration_number — unique
- container — foreign key
- importer — foreign key
- clearing_agent — foreign key
- submitted_by — foreign key to User
- declaration_date
- declared_value
- currency
- country_of_origin
- status
- submitted_at
- reviewed_at — nullable
- created_at
- updated_at

Constraints:

- Declared value must not be negative.
- A declaration must reference valid customer and cargo records.
- Only authorized users may submit or modify declarations.
- A declaration cannot be approved without required checks.

## 12.3 Customs Declaration Item

**Application:** customs

Purpose:

Supports multiple classified goods lines within a declaration.

Proposed fields:

- id
- declaration — foreign key
- cargo_item — nullable foreign key
- hs_code — foreign key
- goods_description
- quantity
- unit_of_measure
- unit_value
- total_value
- country_of_origin
- created_at
- updated_at

Each declaration item must have a valid HS code.

The declaration's total declared value must reconcile with its item values according to the selected business rules.

## 12.4 Customs Decision

**Application:** customs

Purpose:

Records formal operational review decisions.

Proposed fields:

- id
- declaration — foreign key
- decision_type
- decision_status
- decision_reason
- decided_by — foreign key to User
- decided_at
- remarks

Decisions must be retained as history.

A later decision should not silently overwrite an earlier decision.

## 12.5 Customs Hold

**Application:** customs

Purpose:

Records a customs restriction affecting a container or declaration.

Proposed fields:

- id
- container — nullable foreign key
- declaration — nullable foreign key
- hold_reason
- hold_status
- placed_by — foreign key to User
- placed_at
- released_by — nullable foreign key to User
- released_at — nullable
- release_reason — nullable

A hold must reference an applicable container or declaration.

An active hold must block release.

# 13. Inspection Entities

## 13.1 Inspection

**Application:** inspections

Purpose:

Represents an inspection requirement or completed inspection.

Proposed fields:

- id
- inspection_reference — unique
- container — foreign key
- declaration — nullable foreign key
- inspection_type
- priority
- status
- assigned_to — nullable foreign key to User
- assigned_by — nullable foreign key to User
- scheduled_at — nullable
- started_at — nullable
- completed_at — nullable
- outcome
- remarks
- created_at
- updated_at

Inspection records must preserve their history.

## 13.2 Inspection Finding

**Application:** inspections

Purpose:

Stores findings identified during an inspection.

Proposed fields:

- id
- inspection — foreign key
- finding_category
- description
- severity
- requires_follow_up
- created_at

## 13.3 Inspection Checklist Item

**Application:** inspections

Purpose:

Stores checklist results for individual inspection criteria.

Proposed fields:

- id
- inspection — foreign key
- checklist_label
- result
- remarks
- checked_by — foreign key to User
- checked_at

## 13.4 X-Ray Examination

**Application:** inspections

Purpose:

Stores simulated scanner examination records.

Proposed fields:

- id
- inspection — foreign key
- examination_reference
- result
- anomaly_detected
- reviewed_by — nullable foreign key to User
- examined_at
- reviewed_at — nullable
- remarks

This is a simulated record. It does not represent a connection to an actual scanner.

# 14. Risk Assessment Entities

## 14.1 Risk Assessment

**Application:** risk

Purpose:

Stores rule-based or machine-learning risk assessment results.

Proposed fields:

- id
- container — foreign key
- declaration — nullable foreign key
- assessment_type
- risk_score
- risk_category
- model_name — nullable
- model_version — nullable
- explanation
- assessment_status
- assessed_by — nullable foreign key to User
- assessed_at

Constraints:

- Risk score must remain within the defined scoring range.
- Risk results must not independently authorize release.
- Assessment history must be retained.

## 14.2 Risk Indicator

**Application:** risk

Purpose:

Stores individual factors contributing to a risk assessment.

Proposed fields:

- id
- assessment — foreign key
- indicator_code
- indicator_name
- indicator_value
- contribution
- explanation

This allows the system to explain why a container received a particular risk classification.

# 15. Finance Entities

## 15.1 Duty Assessment

**Application:** finance

Purpose:

Records calculated duties and taxes for a declaration.

Proposed fields:

- id
- declaration — foreign key
- assessment_reference — unique
- assessable_value
- customs_duty
- sales_tax
- additional_tax
- regulatory_duty
- other_charges
- total_amount
- currency
- calculation_version
- assessed_by — foreign key to User
- assessed_at
- status

All financial amounts must use decimal precision.

The exact duty components are configurable sample calculations for the academic simulation.

## 15.2 Invoice

**Application:** finance

Purpose:

Represents an amount payable by an importer.

Proposed fields:

- id
- invoice_number — unique
- importer — foreign key
- declaration — foreign key
- duty_assessment — nullable foreign key
- issue_date
- due_date — nullable
- subtotal
- tax_amount
- total_amount
- currency
- status
- created_at
- updated_at

Constraints:

- Invoice number must be unique.
- Amounts cannot be negative.
- Invoice total must reconcile with its components.
- Issued financial records should not be casually deleted.

## 15.3 Invoice Item

**Application:** finance

Purpose:

Stores individual charges on an invoice.

Proposed fields:

- id
- invoice — foreign key
- description
- charge_type
- quantity
- unit_amount
- total_amount

Each line must have a valid non-negative monetary amount.

## 15.4 Payment

**Application:** finance

Purpose:

Stores payment records against invoices.

Proposed fields:

- id
- payment_reference — unique
- invoice — foreign key
- amount
- payment_method
- transaction_reference — nullable
- payment_status
- recorded_by — foreign key to User
- verified_by — nullable foreign key to User
- paid_at — nullable
- verified_at — nullable
- created_at
- updated_at

Rules:

- Amount must be greater than zero.
- Only verified payments count toward financial clearance.
- Duplicate transaction references must be handled appropriately.
- Payment verification must be authorized.
- Payment history must be retained.

## 15.5 Financial Adjustment

**Application:** finance

Purpose:

Records authorized financial corrections.

Proposed fields:

- id
- invoice — foreign key
- adjustment_type
- amount
- reason
- reference
- created_by — foreign key to User
- approved_by — nullable foreign key to User
- created_at

Adjustments must be traceable and authorized.

# 16. Warehouse Entities

## 16.1 Warehouse

**Application:** warehouse

Purpose:

Represents a warehouse or storage facility.

Proposed fields:

- id
- warehouse_code — unique
- warehouse_name
- location
- capacity
- status
- created_at
- updated_at

## 16.2 Warehouse Location

**Application:** warehouse

Purpose:

Represents an individual warehouse storage location.

Proposed fields:

- id
- warehouse — foreign key
- location_code
- location_type
- capacity_kg
- status

Constraints:

- Location code must be unique within its warehouse.
- Capacity must be positive.

## 16.3 Warehouse Allocation

**Application:** warehouse

Purpose:

Records storage allocation for a container.

Proposed fields:

- id
- container — foreign key
- warehouse_location — foreign key
- allocated_by — foreign key to User
- allocated_at
- released_at — nullable
- status
- remarks

A container must not have multiple active warehouse allocations unless explicitly permitted.

A warehouse location must not exceed its capacity.

## 16.4 Warehouse Dispatch

**Application:** warehouse

Purpose:

Records warehouse authorization and dispatch operations.

Proposed fields:

- id
- dispatch_reference — unique
- container — foreign key
- allocation — nullable foreign key
- requested_by — foreign key to User
- authorized_by — nullable foreign key to User
- dispatch_status
- requested_at
- authorized_at — nullable
- dispatched_at — nullable
- remarks

Dispatch authorization does not replace final security and customs clearance.

# 17. Security and Gate Entities

## 17.1 Security Check

**Application:** security

Purpose:

Records a security verification operation.

Proposed fields:

- id
- container — foreign key
- check_reference
- check_type
- result
- checked_by — foreign key to User
- checked_at
- remarks

A failed or unresolved mandatory security check must block release.

## 17.2 Gate Pass

**Application:** security

Purpose:

Represents authorization for a container to leave the terminal.

Proposed fields:

- id
- pass_number — unique
- container — foreign key
- issued_to
- vehicle_registration — optional
- driver_name — optional
- issued_by — foreign key to User
- issued_at
- expiry_at — nullable
- status
- verification_reference — unique

A gate pass may only be issued after the centralized release service confirms eligibility.

A gate pass must not be treated as proof that the container has already exited.

## 17.3 Gate Event

**Application:** security

Purpose:

Records entry and exit events.

Proposed fields:

- id
- container — foreign key
- gate_pass — nullable foreign key
- event_type
- vehicle_registration
- recorded_by — foreign key to User
- event_time
- remarks

A container must not be marked as exited merely because a gate pass was issued.

## 17.4 Release Verification

**Application:** security

Purpose:

Stores the outcome of a final release eligibility evaluation.

Proposed fields:

- id
- container — foreign key
- verification_reference — unique
- customs_clear
- inspection_clear
- finance_clear
- warehouse_clear
- security_clear
- documentation_clear
- overall_eligible
- evaluated_by — foreign key to User
- evaluated_at
- blocker_summary

A release verification is a historical evaluation, not a permanent guarantee.

Eligibility must be checked again at the point of gate-pass issuance.

# 18. Document Entities

## 18.1 Document Record

**Application:** documents

Purpose:

Stores metadata about generated or uploaded operational documents.

Proposed fields:

- id
- document_reference — unique
- document_type
- title
- file
- related_container — nullable foreign key
- related_declaration — nullable foreign key
- uploaded_by — foreign key to User
- uploaded_at
- verification_status
- remarks

File access must be permission-controlled.

Uploaded files must be validated and safely stored.

## 18.2 Document Revision

**Application:** documents

Purpose:

Preserves revision metadata for important generated documents.

Proposed fields:

- id
- document — foreign key
- revision_number
- file
- generated_by — foreign key to User
- generated_at
- revision_reason

Revision numbers must be unique within a document.

# 19. Notifications

## 19.1 Notification

**Application:** notifications

Purpose:

Stores in-application notifications.

Proposed fields:

- id
- recipient — foreign key to User
- title
- message
- notification_type
- related_object_type — optional
- related_object_id — optional
- is_read
- created_at
- read_at — nullable

Notifications are secondary records and must not determine whether a critical business operation succeeds.

# 20. Audit Entities

## 20.1 Audit Event

**Application:** audit

Purpose:

Provides traceability for important operational actions.

Proposed fields:

- id
- actor — nullable foreign key to User
- action
- entity_type
- entity_id
- description
- before_data — optional JSON
- after_data — optional JSON
- ip_address — optional
- created_at
- correlation_reference — optional

Audit records should be append-oriented.

Ordinary application users must not be able to edit or delete audit history.

Avoid recording passwords, authentication tokens, or unnecessary sensitive information.

# 21. Reporting and Analytics Data

Reporting should primarily use database queries, annotations, and aggregations over operational records.

Do not create duplicate tables for every dashboard statistic.

Where historical snapshots are genuinely required, introduce a dedicated reporting snapshot model only after a specific need is established.

Potential report dimensions:

- Arrival date.
- Departure date.
- Container type.
- Container status.
- Customs outcome.
- Inspection outcome.
- Payment status.
- Yard zone.
- Warehouse.
- Importer.
- Clearing agent.

# 22. Principal Relationship Catalogue

The following table summarizes the most important relationships.

| Parent | Child | Relationship |
|---|---|---|
| User | UserProfile | One-to-one |
| User | Manifest | One-to-many |
| User | CustomsDeclaration | One-to-many |
| Importer | Container | One-to-many |
| Importer | CustomsDeclaration | One-to-many |
| ClearingAgent | CustomsDeclaration | One-to-many |
| Train | TrainWagonAssignment | One-to-many |
| Wagon | TrainWagonAssignment | One-to-many |
| Train | TransportMovement | One-to-many |
| Truck | TransportMovement | One-to-many |
| TransportMovement | Manifest | One-to-many |
| Manifest | ManifestItem | One-to-many |
| Container | ManifestItem | One-to-many |
| Container | CargoItem | One-to-many |
| Container | WeighbridgeRecord | One-to-many |
| Yard | YardZone | One-to-many |
| YardZone | YardSlot | One-to-many |
| Container | YardAllocation | One-to-many |
| YardSlot | YardAllocation | One-to-many |
| Container | YardMovement | One-to-many |
| Container | CustomsDeclaration | One-to-many |
| CustomsDeclaration | CustomsDeclarationItem | One-to-many |
| HSCode | CustomsDeclarationItem | One-to-many |
| CustomsDeclaration | CustomsDecision | One-to-many |
| Container | Inspection | One-to-many |
| Inspection | InspectionFinding | One-to-many |
| Inspection | InspectionChecklistItem | One-to-many |
| Inspection | XRayExamination | One-to-many |
| Container | RiskAssessment | One-to-many |
| RiskAssessment | RiskIndicator | One-to-many |
| CustomsDeclaration | DutyAssessment | One-to-many |
| CustomsDeclaration | Invoice | One-to-many |
| Invoice | InvoiceItem | One-to-many |
| Invoice | Payment | One-to-many |
| Invoice | FinancialAdjustment | One-to-many |
| Warehouse | WarehouseLocation | One-to-many |
| Container | WarehouseAllocation | One-to-many |
| Container | WarehouseDispatch | One-to-many |
| Container | SecurityCheck | One-to-many |
| Container | GatePass | One-to-many |
| Container | GateEvent | One-to-many |
| Container | ReleaseVerification | One-to-many |
| User | AuditEvent | One-to-many |
| User | Notification | One-to-many |

The final model definitions may include additional relationships needed for workflow correctness.

# 23. Important Integrity Constraints

## 23.1 Container Constraints

- Container number must be unique.
- Weight values must be non-negative.
- Gross weight must be at least tare weight.
- Container status must use defined values.
- A container cannot be exited twice through ordinary workflow operations.

## 23.2 Manifest Constraints

- Manifest number must be unique.
- A container cannot appear twice on the same manifest.
- Declared container count should reconcile with manifest items.
- Manifest records must preserve their submitted and received history.

## 23.3 Yard Constraints

- Slot identifiers must be unique within a zone.
- Active slot occupancy must be unique.
- Allocations must respect weight and capacity.
- Movement records must preserve location history.

## 23.4 Customs Constraints

- Declaration references must be unique.
- HS codes must be valid reference records.
- Declaration decisions must retain decision history.
- Active holds must block release.
- Only authorized roles may make customs decisions.

## 23.5 Financial Constraints

- Monetary amounts must be non-negative unless a specifically authorized adjustment model permits otherwise.
- Payment amounts must be positive.
- Only verified payments count toward settled balances.
- Duplicate transaction references must be prevented or explicitly reconciled.
- Financial records must preserve history.

## 23.6 Release Constraints

- A gate pass must reference a valid container.
- A gate pass cannot be issued while any mandatory blocker exists.
- A current eligibility check must occur at issuance.
- A gate pass does not itself record exit.
- Exit must be recorded as a separate event.
- All critical release operations must be transaction-safe.

# 24. Indexing Strategy

Indexes should support common operational searches.

Proposed indexes include:

| Entity | Indexed fields |
|---|---|
| User | username, email |
| Importer | importer_code, business_name |
| ClearingAgent | agent_code, agency_name |
| Container | container_number, current_status, importer |
| TransportMovement | movement_reference (unique), movement_type, status, train, truck |
| Manifest | manifest_number, status, transport_movement |
| ManifestItem | manifest, container |
| CustomsDeclaration | declaration_number, container, status |
| HSCode | code |
| Inspection | inspection_reference, container, status |
| RiskAssessment | container, assessed_at |
| Invoice | invoice_number, importer, status |
| Payment | payment_reference, invoice, payment_status |
| YardSlot | zone, slot_code, status |
| YardAllocation | container, yard_slot, status |
| WarehouseAllocation | container, warehouse_location, status |
| GatePass | pass_number, container, status |
| GateEvent | container, event_time |
| AuditEvent | actor, entity_type, entity_id, created_at |
| Notification | recipient, is_read, created_at |

Use compound indexes for common multi-field filters.

Do not add indexes to every field without a query-based reason.

Unique constraints may create their own database indexes.

# 25. Status Management

Status fields should use explicit Django choices or controlled reference data.

Proposed status categories:

| Entity | Example statuses |
|---|---|
| Container | expected, arrived, registered, in_yard, under_clearance, release_ready, exited, on_hold |
| Manifest | draft, submitted, received, closed, cancelled |
| Declaration | draft, submitted, under_review, approved, rejected, on_hold |
| Inspection | pending, assigned, in_progress, passed, failed, follow_up_required |
| Invoice | draft, issued, partially_paid, paid, cancelled |
| Payment | pending, submitted, verified, rejected |
| YardAllocation | active, released, cancelled |
| WarehouseAllocation | active, released, cancelled |
| GatePass | issued, used, expired, cancelled |
| SecurityCheck | pending, passed, failed, requires_review |

These are proposed values, not permission to change status arbitrarily.

Every important transition must be validated through the appropriate service.

# 26. Historical Records and Lifecycle

Operational records should preserve important historical events.

Examples:

- Container movement history.
- Manifest submission history.
- Customs decision history.
- Inspection findings.
- Payment verification history.
- Financial adjustment history.
- Hold placement and release history.
- Warehouse allocation history.
- Gate-pass history.
- Gate exit history.
- Audit history.

Do not rely exclusively on the current status field to reconstruct an entity's history.

Where a status transition is operationally significant, create a dedicated history or event record.

# 27. Transaction-Sensitive Operations

Use Django database transactions for operations that involve related updates.

Examples:

## 27.1 Container Registration

Potential operations:

1. Validate container identity.
2. Create the container.
3. Link it to a manifest.
4. Record initial status.
5. Record an audit event.

These actions should not leave inconsistent partial records.

## 27.2 Yard Allocation

Potential operations:

1. Lock or safely validate the target slot.
2. Confirm that the slot is available.
3. Confirm capacity compatibility.
4. Create allocation.
5. Update the container's location status.
6. Record movement history.

## 27.3 Payment Verification

Potential operations:

1. Retrieve the payment and invoice.
2. Validate payment status.
3. Verify authorization.
4. Record verification.
5. Recalculate the settled balance.
6. Update invoice status.
7. Record audit history.

## 27.4 Gate-Pass Issuance

Potential operations:

1. Lock or safely retrieve the container.
2. Re-evaluate all release conditions.
3. Confirm no active blockers.
4. Confirm no conflicting active gate pass.
5. Create the gate pass.
6. Record release verification.
7. Record audit history.

## 27.5 Exit Recording

Potential operations:

1. Validate the gate pass.
2. Validate its status and expiry.
3. Confirm the container has not already exited.
4. Record the gate event.
5. Update container status.
6. Mark the pass as used.
7. Record audit history.

# 28. Data Validation Responsibilities

Validation should occur at the correct layer.

| Validation | Preferred location |
|---|---|
| Required form fields | Django forms |
| User input formats | Forms and model validators |
| Foreign-key integrity | Database |
| Unique business references | Database constraints |
| Valid state transitions | Business services |
| Release eligibility | Centralized release service |
| Payment verification | Finance service |
| Object ownership | Querysets and authorization services |
| Cross-record financial consistency | Finance services and transactions |
| Audit event creation | Business services or controlled audit mechanism |

Model `clean()` methods can provide additional validation, but they are not automatically executed by every `save()` call.

Do not assume that model validation alone protects every database operation.

# 29. Database Security

- Use a dedicated database user for application access.
- Keep database credentials in environment variables.
- Do not commit `.env`.
- Restrict production database privileges.
- Avoid exposing internal database IDs unnecessarily.
- Apply authorization to all sensitive records.
- Validate uploaded files.
- Protect audit history.
- Avoid logging secrets.
- Use backups before important schema changes.
- Apply migrations through controlled procedures.

# 30. Migration Strategy

The database will be built using Django migrations.

Important sequence:

1. Create the Django project.
2. Create the accounts app.
3. Implement the custom user model.
4. Configure `AUTH_USER_MODEL`.
5. Configure PostgreSQL.
6. Review model relationships.
7. Run the first migrations.
8. Add remaining applications incrementally.
9. Generate and inspect each migration.
10. Apply migrations.
11. Test migrations and constraints.
12. Keep schema changes under version control.

Never postpone the custom user model decision until after the initial migration.

# 31. Proposed Model Inventory

The following inventory is a planning checklist, not a requirement to create every model regardless of implementation need.

## Accounts
- [ ] User
- [ ] UserProfile

## Customers
- [ ] Importer
- [ ] ClearingAgent
- [ ] CustomerContact

## Transport
- [ ] Train
- [ ] Wagon
- [ ] TrainWagonAssignment
- [ ] Truck
- [ ] Driver
- [ ] TransportMovement
- [ ] Manifest
- [ ] ManifestItem

## Cargo
- [ ] Container
- [ ] CargoItem
- [ ] WeighbridgeRecord

## Yard
- [ ] Yard
- [ ] YardZone
- [ ] YardSlot
- [ ] YardAllocation
- [ ] YardMovement

## Customs
- [ ] HSCode
- [ ] CustomsDeclaration
- [ ] CustomsDeclarationItem
- [ ] CustomsDecision
- [ ] CustomsHold

## Inspections
- [ ] Inspection
- [ ] InspectionFinding
- [ ] InspectionChecklistItem
- [ ] XRayExamination

## Risk
- [ ] RiskAssessment
- [ ] RiskIndicator

## Finance
- [ ] DutyAssessment
- [ ] Invoice
- [ ] InvoiceItem
- [ ] Payment
- [ ] FinancialAdjustment

## Warehouse
- [ ] Warehouse
- [ ] WarehouseLocation
- [ ] WarehouseAllocation
- [ ] WarehouseDispatch

## Security
- [ ] SecurityCheck
- [ ] GatePass
- [ ] GateEvent
- [ ] ReleaseVerification

## Documents
- [ ] DocumentRecord
- [ ] DocumentRevision

## Notifications
- [ ] Notification

## Audit
- [ ] AuditEvent

Django's built-in authentication, groups, permissions, sessions, and content-type tables will also exist.

Some proposed entities may be combined or deferred after the final scope review.

# 32. Scope and Implementation Priorities

Not every proposed model has equal implementation priority.

## P0 — Essential

Must support the complete demonstration workflow:

- [ ] User and authentication.
- [ ] Importer and clearing agent.
- [ ] Train and manifest.
- [ ] Container and cargo items.
- [ ] Yard and allocation.
- [ ] Customs declaration and decisions.
- [ ] Inspection records.
- [ ] Duty assessment.
- [ ] Invoice and payment.
- [ ] Warehouse allocation and dispatch.
- [ ] Security checks.
- [ ] Release verification.
- [ ] Gate pass and exit.
- [ ] Audit events.

## P1 — Important Enhancements

- [ ] Weighbridge history.
- [ ] Wagon assignments.
- [ ] Truck and driver records.
- [ ] HS code reference management.
- [ ] Risk indicators.
- [ ] X-ray examination records.
- [ ] Financial adjustments.
- [ ] Document revisions.
- [ ] Notifications.
- [ ] Detailed yard movement history.

## P2 — Optional Extensions

- [ ] Advanced reporting snapshots.
- [ ] More complex transport planning.
- [ ] Extended warehouse inventory features.
- [ ] Additional document workflows.
- [ ] More advanced risk analytics.

Priority may change after implementation feasibility is reviewed.

# 33. Database Design Acceptance Criteria

Before implementation begins:

- [ ] Custom user model is defined.
- [ ] User and role strategy is consistent.
- [ ] Every core entity has a clear responsibility.
- [ ] Primary relationships are documented.
- [ ] Container ownership is defined.
- [ ] Manifest-to-container relationships are defined.
- [ ] Customs declaration relationships are defined.
- [ ] Financial relationships are defined.
- [ ] Yard allocation rules are defined.
- [ ] Warehouse allocation rules are defined.
- [ ] Release verification is centralized.
- [ ] Gate-pass issuance is protected.
- [ ] Exit is separate from gate-pass issuance.
- [ ] Important history is preserved.
- [ ] Monetary fields use decimal precision.
- [ ] Unique constraints are identified.
- [ ] Important check constraints are identified.
- [ ] Indexing strategy is documented.
- [ ] Transaction-sensitive operations are identified.
- [ ] P0, P1 and P2 priorities are reviewed.
- [ ] The design is consistent with the requirements document.

# 34. Final Database Decision

PortFlow will use PostgreSQL with Django ORM and a custom Django user model created before the first migration.

The database will be organized around the operational lifecycle of containers and their associated transport, customs, inspection, finance, yard, warehouse, and security records.

The central database design principle is:

**A container's current status must always be supported by valid related operational records and must never be treated as sufficient evidence of clearance on its own.**

The final schema must preserve data integrity, historical accountability, and the release restrictions defined by PortFlow's business rules.
