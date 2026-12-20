# PortFlow — Data Dictionary

**Project:** PortFlow  
**Document:** Database Data Dictionary  
**Version:** 1.0  
**Status:** Proposed  
**Database:** PostgreSQL 18  
**ORM:** Django ORM  
**Target Demonstration:** 5 January 2027

---

# 1. Purpose

This document defines the field-level data specification for PortFlow.

It complements `DATABASE_DESIGN.md` by describing:

- Field names.
- Django field types.
- Required and optional values.
- Default values.
- Validation rules.
- Foreign-key relationships.
- Uniqueness requirements.
- Business meaning.
- Data ownership.
- Sensitive information handling.

The dictionary is the implementation reference for Django models, forms, serializers if introduced, services, and tests.

# 2. Notation and Conventions

## 2.1 Field Types

| Type | Meaning |
|---|---|
| BigAutoField | Auto-incrementing primary key |
| CharField | Short text |
| TextField | Long text |
| EmailField | Validated email |
| BooleanField | True or false |
| IntegerField | Whole number |
| PositiveIntegerField | Non-negative integer |
| DecimalField | Fixed-precision decimal |
| DateField | Calendar date |
| DateTimeField | Date and time |
| ForeignKey | Many-to-one relationship |
| OneToOneField | One-to-one relationship |
| JSONField | Structured JSON data |
| FileField | Uploaded or generated file |
| ImageField | Uploaded image |
| Generic relation | Optional reference to different model types |

## 2.2 Null and Blank

- `null=True` controls whether the database accepts NULL.
- `blank=True` controls whether Django form/model validation accepts an empty value.
- Optional fields should use both only when database NULL is appropriate.
- Required fields should not be made nullable without a business reason.

## 2.3 Standard Fields

Where appropriate, operational models should include:

| Field | Type | Requirement | Meaning |
|---|---|---|---|
| id | BigAutoField | Automatic | Primary key |
| created_at | DateTimeField | Required, auto-created | Creation timestamp |
| updated_at | DateTimeField | Required, auto-updated | Last modification timestamp |

Not every historical event model requires `updated_at`. Immutable event records may only need `created_at` or their own event timestamp.

## 2.4 Common Rules

1. Use timezone-aware timestamps.
2. Use DecimalField for financial values.
3. Use explicit Django choices for controlled statuses.
4. Use foreign keys instead of duplicating related record details.
5. Use meaningful `related_name` values.
6. Use database constraints for uniqueness and basic integrity.
7. Use service-level validation for multi-record business rules.
8. Avoid storing passwords, tokens, or secrets in ordinary fields.
9. Use descriptive help text for important fields.
10. Keep historical records where operational accountability requires them.

# 3. Accounts Application

## 3.1 User

**Model:** `User`  
**Base:** Django `AbstractUser`  
**Primary key:** BigAutoField

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| username | UsernameField | Yes | Unique |
| email | EmailField | Yes | Follow account email policy |
| first_name | CharField(150) | No | Optional |
| last_name | CharField(150) | No | Optional |
| password | PasswordField | Yes | Store Django password hash only |
| is_active | BooleanField | Yes | Default true |
| is_staff | BooleanField | Yes | Default false |
| is_superuser | BooleanField | Yes | Default false |
| employee_id | CharField(30) | No | Unique when supplied |
| phone_number | CharField(25) | No | Validate format |
| date_joined | DateTimeField | Yes | Inherited Django field |
| last_login | DateTimeField | No | Inherited Django field |

Additional inherited fields and manager behavior follow Django's `AbstractUser`.

Relationships:

- Many-to-many with Django Group.
- Many-to-many with Django Permission.
- One-to-one with UserProfile.
- One-to-many with records created, reviewed, or approved by the user.

Important:

- Configure `AUTH_USER_MODEL = "accounts.User"` before the first migration.
- Use Groups and Permissions as the authorization foundation.
- `employee_id` must be unique when present.
- Do not add a competing role field without a documented authorization reason.

## 3.2 UserProfile

**Model:** `UserProfile`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| user | OneToOneField(User) | Yes | One profile per user |
| profile_photo | ImageField | No | Validate file type and size |
| department | CharField(100) | No | Optional |
| designation | CharField(100) | No | Optional |
| address | TextField | No | Optional |
| created_at | DateTimeField | Yes | Creation timestamp |
| updated_at | DateTimeField | Yes | Update timestamp |

# 4. Customers Application

## 4.1 Importer

**Model:** `Importer`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| importer_code | CharField(30) | Yes | Unique |
| business_name | CharField(200) | Yes | Non-empty |
| registration_number | CharField(100) | Yes | Validate according to sample-data policy |
| tax_registration_number | CharField(100) | No | Optional |
| contact_person | CharField(150) | Yes | Non-empty |
| email | EmailField | Yes | Valid email |
| phone_number | CharField(25) | Yes | Format validation |
| address | TextField | Yes | Non-empty |
| city | CharField(100) | Yes | Non-empty |
| country | CharField(100) | Yes | Non-empty |
| status | CharField(20) | Yes | active, inactive, suspended |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

Constraints:

- Unique importer code.
- Avoid hard deletion when referenced by operational records.
- Inactive importers cannot initiate new operations.

## 4.2 ClearingAgent

**Model:** `ClearingAgent`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| agent_code | CharField(30) | Yes | Unique |
| agency_name | CharField(200) | Yes | Non-empty |
| license_number | CharField(100) | Yes | Unique if required by sample rules |
| contact_person | CharField(150) | Yes | Non-empty |
| email | EmailField | Yes | Valid email |
| phone_number | CharField(25) | Yes | Format validation |
| address | TextField | Yes | Non-empty |
| status | CharField(20) | Yes | active, inactive, suspended |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 4.3 CustomerContact

**Model:** `CustomerContact`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| importer | ForeignKey(Importer) | Conditional | Nullable |
| clearing_agent | ForeignKey(ClearingAgent) | Conditional | Nullable |
| contact_name | CharField(150) | Yes | Non-empty |
| designation | CharField(100) | No | Optional |
| email | EmailField | No | Valid if supplied |
| phone_number | CharField(25) | No | Optional |
| is_primary | BooleanField | Yes | Default false |
| created_at | DateTimeField | Yes | Automatic |

Constraint:

Exactly one of `importer` or `clearing_agent` must be supplied.

# 5. Transport Application

## 5.1 Train

**Model:** `Train`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| train_number | CharField(40) | Yes | Unique |
| train_name | CharField(100) | No | Optional |
| origin_station | CharField(120) | Yes | Non-empty |
| destination_station | CharField(120) | Yes | Non-empty |
| scheduled_arrival | DateTimeField | Yes | Planned arrival |
| actual_arrival | DateTimeField | No | Actual arrival |
| scheduled_departure | DateTimeField | No | Planned departure |
| actual_departure | DateTimeField | No | Actual departure |
| status | CharField(25) | Yes | scheduled, arrived, departed, cancelled |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 5.2 Wagon

**Model:** `Wagon`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| wagon_number | CharField(40) | Yes | Unique |
| wagon_type | CharField(40) | Yes | Controlled choices |
| capacity_kg | DecimalField(12,2) | Yes | Greater than zero |
| status | CharField(20) | Yes | active, inactive, maintenance |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 5.3 TrainWagonAssignment

**Model:** `TrainWagonAssignment`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| train | ForeignKey(Train) | Yes | Parent train |
| wagon | ForeignKey(Wagon) | Yes | Assigned wagon |
| sequence_number | PositiveIntegerField | Yes | Unique within train |
| assigned_at | DateTimeField | Yes | Assignment timestamp |

Constraints:

- Unique `(train, wagon)`.
- Unique `(train, sequence_number)`.

## 5.4 Truck

**Model:** `Truck`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| registration_number | CharField(30) | Yes | Unique |
| vehicle_type | CharField(50) | Yes | Controlled choices |
| capacity_kg | DecimalField(12,2) | Yes | Greater than zero |
| owner_name | CharField(150) | Yes | Non-empty |
| status | CharField(20) | Yes | active, inactive, maintenance |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 5.5 Driver

**Model:** `Driver`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| full_name | CharField(150) | Yes | Non-empty |
| identification_reference | CharField(100) | No | Minimize sensitive data |
| license_number | CharField(100) | Yes | Unique |
| phone_number | CharField(25) | Yes | Format validation |
| license_expiry | DateField | No | Optional |
| status | CharField(20) | Yes | active, inactive, suspended |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 5.6 TransportMovement

**Model:** `TransportMovement`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| movement_reference | CharField(40) | Yes | Unique |
| movement_type | CharField(20) | Yes | rail or road |
| train | ForeignKey(Train) | Conditional | Nullable |
| truck | ForeignKey(Truck) | Conditional | Nullable |
| driver | ForeignKey(Driver) | No | Nullable |
| origin | CharField(150) | Yes | Non-empty |
| destination | CharField(150) | Yes | Non-empty |
| planned_arrival | DateTimeField | No | Optional |
| actual_arrival | DateTimeField | No | Optional |
| planned_departure | DateTimeField | No | Optional |
| actual_departure | DateTimeField | No | Optional |
| status | CharField(25) | Yes | planned, in_transit, arrived, departed, cancelled |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

A road movement must reference a truck and must not reference a train. A rail movement must reference a train and must not reference a truck. Enforce this mutually exclusive relationship with a database check constraint and service-layer validation.

## 5.7 Manifest

**Model:** `Manifest`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| manifest_number | CharField(40) | Yes | Unique |
| transport_movement | ForeignKey(TransportMovement) | No | Nullable until submission |
| origin | CharField(150) | Yes | Non-empty |
| destination | CharField(150) | Yes | Non-empty |
| declared_container_count | PositiveIntegerField | Yes | Non-negative |
| status | CharField(25) | Yes | draft, submitted, received, closed, cancelled |
| prepared_by | ForeignKey(User) | Yes | Responsible user |
| submitted_at | DateTimeField | No | Nullable |
| received_at | DateTimeField | No | Nullable |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

A manifest may remain without a transport movement while in draft. A valid TransportMovement is mandatory before submission or operational receipt.

## 5.8 ManifestItem

**Model:** `ManifestItem`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| manifest | ForeignKey(Manifest) | Yes | Parent manifest |
| container | ForeignKey(Container) | Yes | Listed container |
| wagon | ForeignKey(Wagon) | No | Optional assignment |
| sequence_number | PositiveIntegerField | Yes | Unique within manifest |
| declared_weight_kg | DecimalField(12,2) | Yes | Non-negative |
| remarks | TextField | No | Optional |

Constraints:

- Unique `(manifest, container)`.
- Unique `(manifest, sequence_number)`.

# 6. Cargo Application

## 6.1 Container

**Model:** `Container`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container_number | CharField(20) | Yes | Unique; validate format |
| container_type | CharField(30) | Yes | Controlled choices |
| size | PositiveSmallIntegerField | Yes | Approved sizes such as 20 or 40 |
| importer | ForeignKey(Importer) | Yes | Owner |
| gross_weight_kg | DecimalField(12,2) | Yes | Non-negative |
| tare_weight_kg | DecimalField(12,2) | Yes | Non-negative |
| declared_weight_kg | DecimalField(12,2) | Yes | Non-negative |
| seal_number | CharField(60) | No | Optional |
| origin_country | CharField(100) | Yes | Non-empty |
| destination | CharField(150) | Yes | Non-empty |
| arrival_date | DateTimeField | No | Nullable before arrival |
| current_status | CharField(30) | Yes | Controlled lifecycle choices |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

Constraints:

- Gross weight must be greater than or equal to tare weight.
- All weight values must be non-negative.
- Container number must be unique.
- Container status transitions must be service-controlled.

Manifest membership and its history are represented through ManifestItem records. The Container model does not store a duplicate current_manifest foreign key.

## 6.2 CargoItem

**Model:** `CargoItem`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container | ForeignKey(Container) | Yes | Parent container |
| description | TextField | Yes | Goods description |
| hs_code | ForeignKey(HSCode) | Yes | Tariff classification |
| quantity | DecimalField(12,3) | Yes | Greater than zero |
| unit_of_measure | CharField(30) | Yes | Controlled or validated |
| declared_unit_value | DecimalField(14,2) | Yes | Non-negative |
| declared_total_value | DecimalField(16,2) | Yes | Non-negative |
| country_of_origin | CharField(100) | Yes | Non-empty |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

The total value must reconcile with quantity and unit value according to the chosen rounding rules.

## 6.3 WeighbridgeRecord

**Model:** `WeighbridgeRecord`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container | ForeignKey(Container) | Yes | Weighed container |
| recorded_weight_kg | DecimalField(12,2) | Yes | Greater than zero |
| reading_type | CharField(30) | Yes | Controlled choices |
| weighbridge_reference | CharField(60) | No | Optional |
| recorded_by | ForeignKey(User) | Yes | Recording user |
| recorded_at | DateTimeField | Yes | Reading timestamp |
| remarks | TextField | No | Optional |

# 7. Yard Application

## 7.1 Yard

**Model:** `Yard`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| yard_code | CharField(30) | Yes | Unique |
| yard_name | CharField(120) | Yes | Non-empty |
| description | TextField | No | Optional |
| location | CharField(150) | Yes | Non-empty |
| status | CharField(20) | Yes | active, inactive, maintenance |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 7.2 YardZone

**Model:** `YardZone`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| yard | ForeignKey(Yard) | Yes | Parent yard |
| zone_code | CharField(30) | Yes | Unique within yard |
| zone_name | CharField(100) | Yes | Non-empty |
| zone_type | CharField(30) | Yes | Controlled choices |
| capacity | PositiveIntegerField | Yes | Greater than zero |
| status | CharField(20) | Yes | active, inactive, full |
| created_at | DateTimeField | Yes | Automatic |

## 7.3 YardSlot

**Model:** `YardSlot`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| zone | ForeignKey(YardZone) | Yes | Parent zone |
| slot_code | CharField(30) | Yes | Unique within zone |
| slot_type | CharField(30) | Yes | Controlled choices |
| maximum_weight_kg | DecimalField(12,2) | Yes | Greater than zero |
| status | CharField(20) | Yes | available, occupied, blocked, maintenance |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 7.4 YardAllocation

**Model:** `YardAllocation`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container | ForeignKey(Container) | Yes | Allocated container |
| yard_slot | ForeignKey(YardSlot) | Yes | Assigned slot |
| allocated_by | ForeignKey(User) | Yes | Responsible user |
| allocated_at | DateTimeField | Yes | Allocation time |
| released_at | DateTimeField | No | Release time |
| status | CharField(20) | Yes | active, released, cancelled |
| remarks | TextField | No | Optional |

At most one active allocation per container and one active container per slot.

Use transaction-safe allocation and conditional uniqueness constraints where supported.

## 7.5 YardMovement

**Model:** `YardMovement`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container | ForeignKey(Container) | Yes | Moved container |
| from_slot | ForeignKey(YardSlot) | No | Previous slot |
| to_slot | ForeignKey(YardSlot) | No | Destination slot |
| moved_by | ForeignKey(User) | Yes | Responsible user |
| movement_reason | CharField(150) | Yes | Reason |
| moved_at | DateTimeField | Yes | Movement time |
| remarks | TextField | No | Optional |

# 8. Customs Application

## 8.1 HSCode

**Model:** `HSCode`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| code | CharField(20) | Yes | Unique |
| description | TextField | Yes | Non-empty |
| chapter | CharField(10) | Yes | Classification |
| heading | CharField(10) | No | Optional |
| subheading | CharField(10) | No | Optional |
| duty_rate | DecimalField(7,4) | Yes | Non-negative percentage |
| tax_rate | DecimalField(7,4) | Yes | Non-negative percentage |
| effective_from | DateField | Yes | Effective date |
| effective_to | DateField | No | Optional end date |
| is_active | BooleanField | Yes | Default true |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

Rates must be clearly identified as sample academic data unless verified against an authoritative current source.

## 8.2 CustomsDeclaration

**Model:** `CustomsDeclaration`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| declaration_number | CharField(40) | Yes | Unique |
| container | ForeignKey(Container) | Yes | Related container |
| importer | ForeignKey(Importer) | Yes | Importing party |
| clearing_agent | ForeignKey(ClearingAgent) | Yes | Assigned agent |
| submitted_by | ForeignKey(User) | Yes | Submitting user |
| declaration_date | DateField | Yes | Declaration date |
| declared_value | DecimalField(16,2) | Yes | Non-negative |
| currency | CharField(3) | Yes | ISO currency code; initial PKR |
| country_of_origin | CharField(100) | Yes | Non-empty |
| status | CharField(25) | Yes | Controlled declaration states |
| submitted_at | DateTimeField | No | Submission time |
| reviewed_at | DateTimeField | No | Review time |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 8.3 CustomsDeclarationItem

**Model:** `CustomsDeclarationItem`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| declaration | ForeignKey(CustomsDeclaration) | Yes | Parent declaration |
| cargo_item | ForeignKey(CargoItem) | No | Optional cargo reference |
| hs_code | ForeignKey(HSCode) | Yes | Tariff classification |
| goods_description | TextField | Yes | Non-empty |
| quantity | DecimalField(12,3) | Yes | Greater than zero |
| unit_of_measure | CharField(30) | Yes | Valid unit |
| unit_value | DecimalField(14,2) | Yes | Non-negative |
| total_value | DecimalField(16,2) | Yes | Non-negative |
| country_of_origin | CharField(100) | Yes | Non-empty |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 8.4 CustomsDecision

**Model:** `CustomsDecision`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| declaration | ForeignKey(CustomsDeclaration) | Yes | Reviewed declaration |
| decision_type | CharField(30) | Yes | Controlled choices |
| decision_status | CharField(25) | Yes | approved, rejected, referred, on_hold |
| decision_reason | TextField | Yes | Required explanation |
| decided_by | ForeignKey(User) | Yes | Authorized reviewer |
| decided_at | DateTimeField | Yes | Decision time |
| remarks | TextField | No | Optional |

Decision records should be retained as history.

## 8.5 CustomsHold

**Model:** `CustomsHold`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container | ForeignKey(Container) | Conditional | Nullable |
| declaration | ForeignKey(CustomsDeclaration) | Conditional | Nullable |
| hold_reason | TextField | Yes | Required |
| hold_status | CharField(20) | Yes | active, released |
| placed_by | ForeignKey(User) | Yes | Responsible user |
| placed_at | DateTimeField | Yes | Hold timestamp |
| released_by | ForeignKey(User) | No | Nullable |
| released_at | DateTimeField | No | Nullable |
| release_reason | TextField | No | Nullable |

Constraint:

At least one of container or declaration must be supplied.

# 9. Inspections Application

## 9.1 Inspection

**Model:** `Inspection`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| inspection_reference | CharField(40) | Yes | Unique |
| container | ForeignKey(Container) | Yes | Inspected container |
| declaration | ForeignKey(CustomsDeclaration) | No | Optional |
| inspection_type | CharField(30) | Yes | Physical, documentary, scanner, etc. |
| priority | CharField(15) | Yes | low, normal, high, urgent |
| status | CharField(25) | Yes | pending, assigned, in_progress, completed, cancelled |
| assigned_to | ForeignKey(User) | No | Assigned inspector |
| assigned_by | ForeignKey(User) | No | Assigning user |
| scheduled_at | DateTimeField | No | Optional |
| started_at | DateTimeField | No | Optional |
| completed_at | DateTimeField | No | Optional |
| outcome | CharField(25) | No | passed, failed, follow_up_required |
| remarks | TextField | No | Optional |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 9.2 InspectionFinding

**Model:** `InspectionFinding`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| inspection | ForeignKey(Inspection) | Yes | Parent inspection |
| finding_category | CharField(50) | Yes | Controlled category |
| description | TextField | Yes | Detailed finding |
| severity | CharField(20) | Yes | low, medium, high, critical |
| requires_follow_up | BooleanField | Yes | Default false |
| created_at | DateTimeField | Yes | Automatic |

## 9.3 InspectionChecklistItem

**Model:** `InspectionChecklistItem`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| inspection | ForeignKey(Inspection) | Yes | Parent inspection |
| checklist_label | CharField(150) | Yes | Checklist criterion |
| result | CharField(20) | Yes | pass, fail, not_applicable |
| remarks | TextField | No | Optional |
| checked_by | ForeignKey(User) | Yes | Responsible inspector |
| checked_at | DateTimeField | Yes | Check time |

## 9.4 XRayExamination

**Model:** `XRayExamination`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| inspection | ForeignKey(Inspection) | Yes | Parent inspection |
| examination_reference | CharField(40) | Yes | Unique |
| result | CharField(25) | Yes | clear, anomaly_detected, inconclusive |
| anomaly_detected | BooleanField | Yes | Result indicator |
| reviewed_by | ForeignKey(User) | No | Optional reviewer |
| examined_at | DateTimeField | Yes | Examination time |
| reviewed_at | DateTimeField | No | Review time |
| remarks | TextField | No | Optional |

This record represents a simulated examination, not live scanner data.

# 10. Risk Application

## 10.1 RiskAssessment

**Model:** `RiskAssessment`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container | ForeignKey(Container) | Yes | Assessed container |
| declaration | ForeignKey(CustomsDeclaration) | No | Related declaration |
| assessment_type | CharField(20) | Yes | rule_based or machine_learning |
| risk_score | DecimalField(6,2) | Yes | Defined scoring range |
| risk_category | CharField(20) | Yes | low, medium, high, critical |
| model_name | CharField(100) | No | Model identifier |
| model_version | CharField(50) | No | Model version |
| explanation | TextField | Yes | Human-readable explanation |
| assessment_status | CharField(20) | Yes | generated, reviewed, dismissed |
| assessed_by | ForeignKey(User) | No | Human reviewer if applicable |
| assessed_at | DateTimeField | Yes | Assessment timestamp |

## 10.2 RiskIndicator

**Model:** `RiskIndicator`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| assessment | ForeignKey(RiskAssessment) | Yes | Parent assessment |
| indicator_code | CharField(40) | Yes | Indicator identifier |
| indicator_name | CharField(120) | Yes | Display name |
| indicator_value | CharField(150) | No | Optional value |
| contribution | DecimalField(8,3) | No | Optional model contribution |
| explanation | TextField | Yes | Reason for indicator |

# 11. Finance Application

## 11.1 DutyAssessment

**Model:** `DutyAssessment`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| declaration | ForeignKey(CustomsDeclaration) | Yes | Assessed declaration |
| assessment_reference | CharField(40) | Yes | Unique |
| assessable_value | DecimalField(16,2) | Yes | Non-negative |
| customs_duty | DecimalField(16,2) | Yes | Non-negative |
| sales_tax | DecimalField(16,2) | Yes | Non-negative |
| additional_tax | DecimalField(16,2) | Yes | Non-negative |
| regulatory_duty | DecimalField(16,2) | Yes | Non-negative |
| other_charges | DecimalField(16,2) | Yes | Non-negative |
| total_amount | DecimalField(16,2) | Yes | Reconciled total |
| currency | CharField(3) | Yes | Initial PKR |
| calculation_version | CharField(30) | Yes | Calculation rules version |
| assessed_by | ForeignKey(User) | Yes | Responsible officer |
| assessed_at | DateTimeField | Yes | Assessment time |
| status | CharField(20) | Yes | draft, assessed, approved, cancelled |

## 11.2 Invoice

**Model:** `Invoice`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| invoice_number | CharField(40) | Yes | Unique |
| importer | ForeignKey(Importer) | Yes | Customer |
| declaration | ForeignKey(CustomsDeclaration) | Yes | Related declaration |
| duty_assessment | ForeignKey(DutyAssessment) | No | Optional assessment |
| issue_date | DateField | Yes | Issue date |
| due_date | DateField | No | Optional |
| subtotal | DecimalField(16,2) | Yes | Non-negative |
| tax_amount | DecimalField(16,2) | Yes | Non-negative |
| total_amount | DecimalField(16,2) | Yes | Reconciled total |
| currency | CharField(3) | Yes | Initial PKR |
| status | CharField(20) | Yes | draft, issued, partially_paid, paid, cancelled |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 11.3 InvoiceItem

**Model:** `InvoiceItem`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| invoice | ForeignKey(Invoice) | Yes | Parent invoice |
| description | CharField(200) | Yes | Charge description |
| charge_type | CharField(40) | Yes | Controlled type |
| quantity | DecimalField(12,3) | Yes | Greater than zero |
| unit_amount | DecimalField(16,2) | Yes | Non-negative |
| total_amount | DecimalField(16,2) | Yes | Reconciled line amount |

## 11.4 Payment

**Model:** `Payment`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| payment_reference | CharField(40) | Yes | Unique |
| invoice | ForeignKey(Invoice) | Yes | Related invoice |
| amount | DecimalField(16,2) | Yes | Greater than zero |
| payment_method | CharField(30) | Yes | Controlled choices |
| transaction_reference | CharField(100) | No | Unique when supplied, subject to policy |
| payment_status | CharField(20) | Yes | pending, submitted, verified, rejected |
| recorded_by | ForeignKey(User) | Yes | Recording user |
| verified_by | ForeignKey(User) | No | Verifying officer |
| paid_at | DateTimeField | No | Payment time |
| verified_at | DateTimeField | No | Verification time |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

Only verified payments count toward the settled balance.

## 11.5 FinancialAdjustment

**Model:** `FinancialAdjustment`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| invoice | ForeignKey(Invoice) | Yes | Related invoice |
| adjustment_type | CharField(30) | Yes | credit, debit, correction |
| amount | DecimalField(16,2) | Yes | Greater than zero |
| reason | TextField | Yes | Required explanation |
| reference | CharField(100) | No | Optional reference |
| created_by | ForeignKey(User) | Yes | Creator |
| approved_by | ForeignKey(User) | No | Approver |
| created_at | DateTimeField | Yes | Creation timestamp |

# 12. Warehouse Application

## 12.1 Warehouse

**Model:** `Warehouse`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| warehouse_code | CharField(30) | Yes | Unique |
| warehouse_name | CharField(120) | Yes | Non-empty |
| location | CharField(150) | Yes | Non-empty |
| capacity | PositiveIntegerField | Yes | Greater than zero |
| status | CharField(20) | Yes | active, inactive, maintenance |
| created_at | DateTimeField | Yes | Automatic |
| updated_at | DateTimeField | Yes | Automatic |

## 12.2 WarehouseLocation

**Model:** `WarehouseLocation`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| warehouse | ForeignKey(Warehouse) | Yes | Parent warehouse |
| location_code | CharField(30) | Yes | Unique within warehouse |
| location_type | CharField(30) | Yes | Controlled type |
| capacity_kg | DecimalField(12,2) | Yes | Greater than zero |
| status | CharField(20) | Yes | available, occupied, blocked, maintenance |

## 12.3 WarehouseAllocation

**Model:** `WarehouseAllocation`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container | ForeignKey(Container) | Yes | Allocated container |
| warehouse_location | ForeignKey(WarehouseLocation) | Yes | Storage location |
| allocated_by | ForeignKey(User) | Yes | Responsible user |
| allocated_at | DateTimeField | Yes | Allocation time |
| released_at | DateTimeField | No | Release time |
| status | CharField(20) | Yes | active, released, cancelled |
| remarks | TextField | No | Optional |

At most one active allocation per container and one active allocation per location unless a different capacity-based allocation model is explicitly designed.

## 12.4 WarehouseDispatch

**Model:** `WarehouseDispatch`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| dispatch_reference | CharField(40) | Yes | Unique |
| container | ForeignKey(Container) | Yes | Dispatched container |
| allocation | ForeignKey(WarehouseAllocation) | No | Related allocation |
| requested_by | ForeignKey(User) | Yes | Requester |
| authorized_by | ForeignKey(User) | No | Authorizing manager |
| dispatch_status | CharField(25) | Yes | requested, approved, rejected, dispatched |
| requested_at | DateTimeField | Yes | Request time |
| authorized_at | DateTimeField | No | Authorization time |
| dispatched_at | DateTimeField | No | Dispatch time |
| remarks | TextField | No | Optional |

# 13. Security Application

## 13.1 SecurityCheck

**Model:** `SecurityCheck`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container | ForeignKey(Container) | Yes | Checked container |
| check_reference | CharField(40) | Yes | Unique |
| check_type | CharField(30) | Yes | Controlled type |
| result | CharField(20) | Yes | pending, passed, failed, review |
| checked_by | ForeignKey(User) | Yes | Security officer |
| checked_at | DateTimeField | Yes | Check time |
| remarks | TextField | No | Optional |

## 13.2 GatePass

**Model:** `GatePass`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| pass_number | CharField(40) | Yes | Unique |
| container | ForeignKey(Container) | Yes | Released container |
| issued_to | CharField(150) | Yes | Authorized recipient |
| vehicle_registration | CharField(30) | No | Optional |
| driver_name | CharField(150) | No | Optional |
| issued_by | ForeignKey(User) | Yes | Issuing officer |
| issued_at | DateTimeField | Yes | Issue time |
| expiry_at | DateTimeField | No | Optional expiry |
| status | CharField(20) | Yes | issued, used, expired, cancelled |
| verification_reference | UUIDField | Yes | Unique verification identifier |

A pass can only be issued after fresh release eligibility validation.

## 13.3 GateEvent

**Model:** `GateEvent`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container | ForeignKey(Container) | Yes | Related container |
| gate_pass | ForeignKey(GatePass) | No | Associated pass |
| event_type | CharField(15) | Yes | entry or exit |
| vehicle_registration | CharField(30) | No | Optional |
| recorded_by | ForeignKey(User) | Yes | Recording officer |
| event_time | DateTimeField | Yes | Event timestamp |
| remarks | TextField | No | Optional |

Exit must be a separate event from gate-pass issuance.

## 13.4 ReleaseVerification

**Model:** `ReleaseVerification`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| container | ForeignKey(Container) | Yes | Evaluated container |
| verification_reference | UUIDField | Yes | Unique |
| customs_clear | BooleanField | Yes | Evaluation result |
| inspection_clear | BooleanField | Yes | Evaluation result |
| finance_clear | BooleanField | Yes | Evaluation result |
| warehouse_clear | BooleanField | Yes | Evaluation result |
| security_clear | BooleanField | Yes | Evaluation result |
| documentation_clear | BooleanField | Yes | Evaluation result |
| overall_eligible | BooleanField | Yes | Combined result |
| evaluated_by | ForeignKey(User) | Yes | Evaluating user |
| evaluated_at | DateTimeField | Yes | Evaluation time |
| blocker_summary | JSONField | Yes | List of unresolved blockers |

A verification record is a snapshot. It must not be used as permanent authorization if the underlying clearance conditions change.

# 14. Documents Application

## 14.1 DocumentRecord

**Model:** `DocumentRecord`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| document_reference | CharField(40) | Yes | Unique |
| document_type | CharField(40) | Yes | Controlled type |
| title | CharField(200) | Yes | Non-empty |
| file | FileField | Yes | Validate type, size and storage |
| related_container | ForeignKey(Container) | No | Nullable |
| related_declaration | ForeignKey(CustomsDeclaration) | No | Nullable |
| uploaded_by | ForeignKey(User) | Yes | Responsible user |
| uploaded_at | DateTimeField | Yes | Upload timestamp |
| verification_status | CharField(20) | Yes | pending, verified, rejected |
| remarks | TextField | No | Optional |

## 14.2 DocumentRevision

**Model:** `DocumentRevision`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| document | ForeignKey(DocumentRecord) | Yes | Parent document |
| revision_number | PositiveIntegerField | Yes | Unique within document |
| file | FileField | Yes | Revision file |
| generated_by | ForeignKey(User) | Yes | Responsible user |
| generated_at | DateTimeField | Yes | Generation time |
| revision_reason | TextField | No | Optional |

# 15. Notifications Application

## 15.1 Notification

**Model:** `Notification`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| recipient | ForeignKey(User) | Yes | Target user |
| title | CharField(160) | Yes | Non-empty |
| message | TextField | Yes | Notification content |
| notification_type | CharField(30) | Yes | Controlled type |
| related_object_type | CharField(100) | No | Optional reference type |
| related_object_id | PositiveBigIntegerField | No | Optional reference ID |
| is_read | BooleanField | Yes | Default false |
| created_at | DateTimeField | Yes | Creation time |
| read_at | DateTimeField | No | Read time |

Notifications must not control operational clearance.

# 16. Audit Application

## 16.1 AuditEvent

**Model:** `AuditEvent`

| Field | Django type | Required | Rules |
|---|---|---|---|
| id | BigAutoField | Yes | Primary key |
| actor | ForeignKey(User) | No | Nullable for system actions |
| action | CharField(60) | Yes | Controlled action name |
| entity_type | CharField(100) | Yes | Model or entity type |
| entity_id | CharField(100) | Yes | Referenced identifier |
| description | TextField | Yes | Action summary |
| before_data | JSONField | No | Previous values where appropriate |
| after_data | JSONField | No | New values where appropriate |
| ip_address | GenericIPAddressField | No | Optional |
| created_at | DateTimeField | Yes | Event timestamp |
| correlation_reference | UUIDField | No | Optional operation correlation |

Audit records must not contain passwords, authentication tokens, or unnecessary sensitive data.

Ordinary application users must not edit or delete audit events.

# 17. Shared Status Specifications

Status values must be implemented using Django `TextChoices` or an equivalent controlled mechanism.

## 17.1 Container Status

Proposed values:

- `expected`
- `arrived`
- `registered`
- `in_yard`
- `under_clearance`
- `release_ready`
- `exited`
- `on_hold`

## 17.2 Manifest Status

- `draft`
- `submitted`
- `received`
- `closed`
- `cancelled`

## 17.3 Customs Declaration Status

- `draft`
- `submitted`
- `under_review`
- `approved`
- `rejected`
- `on_hold`

## 17.4 Inspection Status

- `pending`
- `assigned`
- `in_progress`
- `completed`
- `cancelled`

Inspection outcomes:

- `passed`
- `failed`
- `follow_up_required`

## 17.5 Payment Status

- `pending`
- `submitted`
- `verified`
- `rejected`

## 17.6 Invoice Status

- `draft`
- `issued`
- `partially_paid`
- `paid`
- `cancelled`

## 17.7 Gate Pass Status

- `issued`
- `used`
- `expired`
- `cancelled`

These values are proposals. The final state machine document must define permitted transitions.

# 18. Foreign-Key Deletion Policies

Use the following default guidance:

| Relationship | Suggested deletion policy | Reason |
|---|---|---|
| User to audit event | SET_NULL | Preserve audit event |
| User to payment record | PROTECT | Preserve financial accountability |
| User to customs decision | PROTECT | Preserve decision history |
| User to inspection | PROTECT or SET_NULL | Preserve inspection record |
| Importer to container | PROTECT | Preserve cargo ownership history |
| Container to inspection | PROTECT | Preserve inspection history |
| Container to gate pass | PROTECT | Preserve release history |
| Invoice to payment | PROTECT | Preserve financial records |
| Manifest to manifest item | PROTECT after submission | Preserve submitted manifest |
| Yard to zone | PROTECT when referenced | Preserve yard history |
| Warehouse to location | PROTECT when referenced | Preserve storage history |

Final deletion policies must be reviewed individually during model implementation.

# 19. Database Constraint Catalogue

The following constraints should be implemented wherever technically appropriate.

| Constraint | Entity | Rule |
|---|---|---|
| Unique importer code | Importer | No duplicate importer codes |
| Unique agent code | ClearingAgent | No duplicate agent codes |
| Unique train number | Train | No duplicate train numbers |
| Unique wagon number | Wagon | No duplicate wagon numbers |
| Unique container number | Container | No duplicate container identifiers |
| Unique manifest number | Manifest | No duplicate manifest references |
| Unique declaration number | CustomsDeclaration | No duplicate declarations |
| Unique HS code | HSCode | No duplicate tariff codes |
| Unique invoice number | Invoice | No duplicate invoices |
| Unique payment reference | Payment | No duplicate payment references |
| Unique gate-pass number | GatePass | No duplicate passes |
| Non-negative weights | Container | Weight cannot be negative |
| Gross versus tare | Container | Gross weight at least tare weight |
| Positive quantity | CargoItem | Quantity above zero |
| Positive payment | Payment | Payment above zero |
| Positive assessment amounts | DutyAssessment | No negative charges |
| Valid contact ownership | CustomerContact | Exactly one parent |
| Valid hold ownership | CustomsHold | At least one parent |
| Active yard occupancy | YardAllocation | One active container per slot |
| Active warehouse occupancy | WarehouseAllocation | Respect location capacity |
| Unique manifest container | ManifestItem | No duplicate container per manifest |

Some cross-table and conditional rules cannot be expressed as ordinary check constraints. Enforce those through transaction-safe services and tests.

# 20. Indexing Catalogue

Recommended indexes:

| Model | Index fields |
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

Index selection must be reviewed against actual queries and dashboard filters.

Avoid unnecessary indexes that increase write overhead.

# 21. Monetary Precision and Rounding

Financial models should use consistent decimal precision.

Proposed defaults:

- Currency amounts: `DecimalField(max_digits=16, decimal_places=2)`.
- Percentage rates: `DecimalField(max_digits=7, decimal_places=4)`.
- Quantities: `DecimalField(max_digits=12, decimal_places=3)`.
- Weights: `DecimalField(max_digits=12, decimal_places=2)`.

Use Python's `Decimal` for calculations.

Document rounding behavior in the finance service.

Do not use binary floating-point values to calculate payment balances or duties.

# 22. File and Image Field Rules

For uploaded documents and profile images:

- Restrict permitted file extensions.
- Validate actual file content where possible.
- Enforce file size limits.
- Generate safe storage names.
- Prevent executable uploads.
- Do not trust the original filename.
- Restrict downloads to authorized users.
- Keep uploaded content outside source-code directories.
- Back up important generated documents.

# 23. Data Ownership and Access

| Entity group | Ownership or access rule |
|---|---|
| User | Own account and authorized administration |
| Importer | Authorized importer and assigned staff |
| ClearingAgent | Assigned agent and authorized staff |
| Container | Importer, assigned agent and operational staff according to role |
| Manifest | Authorized transport staff |
| CustomsDeclaration | Importer, assigned agent and customs staff |
| Inspection | Assigned inspector and authorized supervisors |
| Finance | Authorized financial staff and appropriate customer views |
| Yard | Authorized yard staff |
| Warehouse | Authorized warehouse staff |
| Security | Authorized security staff |
| GatePass | Authorized security and relevant operational staff |
| AuditEvent | Restricted audit and administrative access |

Object-level permissions must be enforced in querysets and service functions, not just template navigation.

# 24. Data Retention and Historical Integrity

The system should preserve important records for the full academic demonstration lifecycle.

Examples:

- Submitted manifests.
- Customs decisions.
- Inspection findings.
- Verified payments.
- Financial adjustments.
- Active and released holds.
- Yard movements.
- Warehouse dispatches.
- Gate passes.
- Exit events.
- Audit events.

Avoid deleting records that are necessary to explain how a container reached its current state.

Where correction is needed, prefer a new corrective record or audited update.

# 25. Implementation Readiness Checklist

## Accounts
- [ ] Custom user model finalized.
- [ ] User profile finalized.
- [ ] Groups and permissions mapped.
- [ ] User field uniqueness reviewed.

## Customers
- [ ] Importer fields reviewed.
- [ ] Clearing-agent fields reviewed.
- [ ] Contact ownership constraint defined.

## Transport and Cargo
- [ ] Train and wagon relationships reviewed.
- [ ] Road transport relationships reviewed.
- [ ] Manifest and manifest-item relationships reviewed.
- [ ] Container identity and weight constraints reviewed.
- [ ] Cargo item valuation rules reviewed.

## Yard
- [ ] Yard hierarchy reviewed.
- [ ] Slot capacity rules reviewed.
- [ ] Active allocation uniqueness reviewed.
- [ ] Movement history reviewed.

## Customs and Inspections
- [ ] HS code structure reviewed.
- [ ] Declaration and declaration-item relationships reviewed.
- [ ] Decision history reviewed.
- [ ] Hold ownership rules reviewed.
- [ ] Inspection and findings structure reviewed.

## Finance
- [ ] Decimal precision reviewed.
- [ ] Duty calculation fields reviewed.
- [ ] Invoice reconciliation rules reviewed.
- [ ] Payment verification rules reviewed.
- [ ] Adjustment authorization reviewed.

## Warehouse and Security
- [ ] Warehouse allocation constraints reviewed.
- [ ] Dispatch authorization reviewed.
- [ ] Security checks reviewed.
- [ ] Release verification reviewed.
- [ ] Gate-pass and exit distinction reviewed.

## Supporting Applications
- [ ] Document file restrictions reviewed.
- [ ] Notification ownership reviewed.
- [ ] Audit immutability approach reviewed.
- [ ] Risk assessment history reviewed.

# 26. Final Data Dictionary Decision

This dictionary establishes the proposed field-level schema for PortFlow.

It is a specification, not an instruction to create every proposed model blindly.

Before implementation, each field and relationship must be reconciled with:

- Project scope.
- Functional requirements.
- Business rules.
- System architecture.
- Container lifecycle.
- Security requirements.
- Development priorities.

The most important data integrity principle remains:

**A container's release status must be supported by current, valid, and traceable records from every required operational department.**
