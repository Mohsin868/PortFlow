# PortFlow — Container Lifecycle Specification

**Project:** PortFlow  
**Document:** Container Lifecycle and State Machine  
**Version:** 1.0  
**Status:** Proposed  
**Target Demonstration:** 5 January 2027

---

# 1. Purpose

This document defines the controlled lifecycle of a container within PortFlow.

It establishes:

- Container operational states.
- Permitted state transitions.
- Actors authorized to request transitions.
- Preconditions for each transition.
- Blocking conditions.
- Hold and exception behavior.
- Historical state tracking.
- Transaction and concurrency requirements.
- Backend enforcement and testing expectations.

This document complements `BUSINESS_WORKFLOWS.md` and must remain consistent with the requirements, architecture, database design and data dictionary.

# 2. Lifecycle Design Principles

## 2.1 Controlled State Changes

Container status must only change through approved backend services.

Users must not be able to bypass business rules by directly editing status fields through forms, URLs, APIs or administrative interfaces.

## 2.2 Explicit Transitions

Every transition must have:

- A defined source state.
- A defined destination state.
- An authorized actor or system service.
- Required preconditions.
- Validation rules.
- An audit event.

## 2.3 Separation of Operational and Clearance States

Container location, customs clearance, financial settlement, warehouse processing and security approval are related but distinct concerns.

A container's physical location must not be treated as proof of customs clearance or release eligibility.

## 2.4 Holds Override Progression

An applicable active hold must block any transition that would violate the hold.

## 2.5 Historical Integrity

Previous state changes must remain traceable. A new status must not erase the history of earlier statuses.

# 3. Container State Catalogue

The following statuses represent the proposed primary operational lifecycle.

| State | Meaning |
|---|---|
| EXPECTED | Container is expected but has not been registered as arrived |
| ARRIVED | Container arrival has been registered |
| REGISTERED | Container identity and initial operational record have been established |
| YARD_ALLOCATED | Container has an active yard allocation |
| UNDER_PROCESSING | Container is undergoing customs and related operational processing |
| INSPECTION_REQUIRED | An applicable inspection is required |
| UNDER_INSPECTION | Inspection is actively being performed |
| INSPECTION_COMPLETED | Required inspection has been completed |
| CUSTOMS_PENDING | Customs decision or required customs processing remains incomplete |
| CUSTOMS_CLEARED | Customs has authorized the applicable customs clearance |
| FINANCIAL_PENDING | Required financial obligations remain unsettled |
| FINANCIAL_CLEARED | Required financial obligations have been verified as settled |
| WAREHOUSE_PENDING | Required warehouse processing or authorization remains incomplete |
| WAREHOUSE_CLEARED | Applicable warehouse requirements have been satisfied |
| RELEASE_PENDING | Container is awaiting final release verification |
| RELEASE_APPROVED | Current release verification has passed |
| GATE_PASS_ISSUED | An authorized gate pass has been issued |
| EXITED | Container exit has been successfully recorded |
| ON_HOLD | An applicable operational hold currently blocks progression |
| EXCEPTION | Processing requires authorized corrective action |
| CANCELLED | Container processing has been formally cancelled where permitted |

These statuses are a proposed conceptual lifecycle. Implementation must avoid treating every independent department status as a mutually exclusive container state. Customs, finance, inspection, warehouse and security records should retain their own authoritative statuses.

# 4. Recommended State Machine

The normal operational path is:

```text
EXPECTED
   |
   v
ARRIVED
   |
   v
REGISTERED
   |
   v
YARD_ALLOCATED
   |
   v
UNDER_PROCESSING
   |
   +--------------------------+
   |                          |
   v                          v
INSPECTION_REQUIRED      CUSTOMS_PENDING
   |
   v
UNDER_INSPECTION
   |
   v
INSPECTION_COMPLETED
   |
   v
CUSTOMS_PENDING
   |
   v
CUSTOMS_CLEARED
   |
   v
FINANCIAL_PENDING
   |
   v
FINANCIAL_CLEARED
   |
   v
WAREHOUSE_PENDING
   |
   v
WAREHOUSE_CLEARED
   |
   v
RELEASE_PENDING
   |
   v
RELEASE_APPROVED
   |
   v
GATE_PASS_ISSUED
   |
   v
EXITED
```

The actual sequence may vary when an inspection or warehouse operation is not required.

A container must not be forced through an unnecessary inspection or warehouse stage merely to satisfy the diagram.

# 5. Independent Departmental Statuses

The main container state is not sufficient to represent all operational conditions.

The following records must retain their own statuses.

## 5.1 Customs Declaration

Suggested states:

- DRAFT
- SUBMITTED
- UNDER_REVIEW
- AMENDMENT_REQUIRED
- APPROVED
- REJECTED
- CANCELLED

## 5.2 Inspection

Suggested states:

- REQUESTED
- SCHEDULED
- IN_PROGRESS
- COMPLETED
- FAILED
- REQUIRES_REVIEW
- CANCELLED

A failed inspection must not automatically mean that the container is eligible for release.

## 5.3 Financial Processing

Suggested states:

- NOT_ASSESSED
- ASSESSED
- INVOICED
- PARTIALLY_PAID
- PAYMENT_PENDING_VERIFICATION
- PAID
- ADJUSTED
- REVERSED
- OVERDUE

Financial clearance must be determined from the authoritative invoice, payment and adjustment records.

## 5.4 Warehouse Processing

Suggested states:

- NOT_REQUIRED
- PENDING
- ALLOCATED
- STORED
- DISPATCH_PENDING
- DISPATCHED
- COMPLETED
- CANCELLED

## 5.5 Gate Pass

Suggested states:

- NOT_ISSUED
- ISSUED
- USED
- EXPIRED
- REVOKED
- CANCELLED

A gate pass marked USED must not authorize a second exit.

# 6. Allowed Container Transitions

The following table defines the proposed primary transitions.

| From | To | Responsible actor | Main condition |
|---|---|---|---|
| EXPECTED | ARRIVED | Freight Operator | Actual arrival recorded |
| ARRIVED | REGISTERED | Freight Operator | Container identity validated |
| REGISTERED | YARD_ALLOCATED | Yard Operator | Valid yard slot allocated |
| YARD_ALLOCATED | UNDER_PROCESSING | System / authorized operator | Required initial records available |
| UNDER_PROCESSING | INSPECTION_REQUIRED | Customs service | Inspection requirement established |
| INSPECTION_REQUIRED | UNDER_INSPECTION | Customs Inspector | Authorized inspection started |
| UNDER_INSPECTION | INSPECTION_COMPLETED | Customs Inspector | Required inspection completed |
| INSPECTION_COMPLETED | CUSTOMS_PENDING | System / Customs personnel | Inspection result recorded |
| UNDER_PROCESSING | CUSTOMS_PENDING | System / Customs personnel | Declaration submitted |
| CUSTOMS_PENDING | CUSTOMS_CLEARED | Customs Supervisor / authorized customs role | Customs decision permits clearance |
| CUSTOMS_CLEARED | FINANCIAL_PENDING | Financial service | Financial obligations require settlement |
| FINANCIAL_PENDING | FINANCIAL_CLEARED | Financial Officer / system service | Required payments verified |
| FINANCIAL_CLEARED | WAREHOUSE_PENDING | System / Warehouse Manager | Warehouse handling required |
| FINANCIAL_CLEARED | RELEASE_PENDING | System service | Warehouse handling not required or completed |
| WAREHOUSE_PENDING | WAREHOUSE_CLEARED | Warehouse Manager | Required warehouse operation completed |
| WAREHOUSE_CLEARED | RELEASE_PENDING | System service | Warehouse conditions satisfied |
| RELEASE_PENDING | RELEASE_APPROVED | Release-verification service | All applicable release conditions pass |
| RELEASE_APPROVED | GATE_PASS_ISSUED | Authorized Security Officer | Current eligibility revalidated |
| GATE_PASS_ISSUED | EXITED | Security Officer | Gate checks pass and exit recorded |

Transitions must be implemented using the actual business conditions, not simply by checking the preceding status string.

# 7. Hold and Exception Transitions

A hold is an operational restriction, not a successful lifecycle stage.

## 7.1 Entering ON_HOLD

A container may enter an applicable hold condition from an active processing state when an authorized restriction is created.

Examples:

- Customs hold.
- Unresolved inspection finding.
- Financial restriction.
- Security restriction.
- Missing mandatory documentation.
- Authorized administrative restriction.

## 7.2 Leaving ON_HOLD

A container may resume processing only when:

1. The applicable hold has been formally resolved.
2. The resolving user has permission.
3. Required corrective actions are complete.
4. All other active holds are checked.
5. The previous valid lifecycle state is identified.
6. A fresh validation is performed.

The container must not automatically resume at a later stage merely because one hold was removed.

## 7.3 Exception State

EXCEPTION is used when processing cannot safely continue due to an invalid or inconsistent operational condition.

Examples:

- Missing required relationship.
- Conflicting container allocations.
- Invalid transition request.
- Inconsistent financial records.
- Unrecoverable processing failure.

An authorized user must investigate and resolve the exception.

# 8. Transition Guard Conditions

Every transition must evaluate applicable conditions on the server.

| Transition area | Guard condition |
|---|---|
| Arrival | Valid transport movement and arrival information |
| Registration | Unique valid container identity |
| Yard allocation | Active yard, available slot and no conflicting allocation |
| Inspection | Authorized inspector and valid inspection request |
| Inspection completion | Required findings and checklist information recorded |
| Customs clearance | Authorized decision and no unresolved blocking customs issue |
| Financial clearance | Required amounts verified and outstanding balance resolved |
| Warehouse clearance | Required allocation and dispatch operations completed |
| Release approval | All applicable release requirements pass |
| Gate-pass issuance | Current successful release verification |
| Gate exit | Valid unused gate pass, matching container and current eligibility |

A failed guard must reject the transition without partially updating related records.

# 9. Release Eligibility Rules

Release eligibility must be calculated from authoritative records.

The system must check:

1. Container identity is valid.
2. Relevant declaration exists and is in an eligible state.
3. Customs decision permits release.
4. No applicable active customs hold exists.
5. Required inspections are completed.
6. No unresolved inspection finding blocks release.
7. Required duties and charges have been assessed.
8. Required payments are verified.
9. No applicable financial hold exists.
10. Required warehouse authorization is complete.
11. Required security checks are satisfied.
12. No other applicable operational restriction exists.

If a required record is missing or cannot be evaluated, the system must fail safely and block release.

# 10. Verification Expiry and Revalidation

A successful release verification represents the conditions at the time it was performed.

It must not be treated as permanent authorization.

A fresh verification is required:

- Before gate-pass issuance.
- Before physical gate exit.
- After a new applicable hold.
- After a material change to customs clearance.
- After a relevant payment reversal.
- After a security restriction.
- After a relevant inspection decision changes.

A previous successful verification must never override a newer blocking event.

# 11. State Transition History

Every successful transition must produce a traceable history record.

Recommended information:

- Container reference.
- Previous state.
- New state.
- Acting user or system service.
- Transition timestamp.
- Transition reason.
- Related business record.
- Relevant remarks.
- Correlation reference where available.

History must be append-oriented.

Ordinary users must not be allowed to delete or rewrite previous transition records.

# 12. Database Design Implications

The implementation should distinguish:

## 12.1 Current State

The container record may contain a current operational status for efficient filtering and dashboard display.

## 12.2 Transition History

A dedicated history record should preserve each state transition.

## 12.3 Departmental Records

Customs, inspection, finance, warehouse, security and gate-pass entities must maintain their own statuses and histories.

## 12.4 Holds

Hold records should retain:

- Hold type.
- Related container or business entity.
- Reason.
- Creation timestamp.
- Creating user.
- Active or resolved status.
- Resolution timestamp.
- Resolving user.
- Resolution notes.

## 12.5 Avoiding Duplicate Sources of Truth

Do not store the same authoritative status in several tables unless the purpose and synchronization rules are explicitly defined.

Derived dashboard labels may be calculated from departmental records.

# 13. Backend Service Requirements

Container state changes should be implemented through dedicated service functions rather than scattered across views.

Proposed service responsibilities:

- Validate requested transition.
- Load current container state.
- Verify actor permissions.
- Evaluate transition guards.
- Check active holds.
- Lock relevant records where required.
- Update the current state.
- Create transition history.
- Create required audit events.
- Commit the operation atomically.

The exact module and function names will be selected during implementation planning.

# 14. Transaction and Concurrency Requirements

Critical transitions must use appropriate database transaction management.

Use `transaction.atomic()` for operations that update multiple related records.

Use database constraints and locking where necessary to prevent:

- Duplicate active yard allocations.
- Conflicting container movements.
- Duplicate active gate passes.
- Repeated gate exits.
- Concurrent release authorization.
- Payment verification inconsistencies.

The system must recheck important conditions inside the transaction rather than relying exclusively on earlier page-load validation.

# 15. Cancellation and Reopening Rules

Cancellation must be controlled.

A container must not be cancelled if it has already exited.

A submitted declaration, finalized financial transaction, completed inspection or used gate pass must not be silently deleted to simulate cancellation.

Where correction or reversal is permitted:

- Preserve the original record.
- Create an authorized corrective record.
- Record the reason.
- Preserve the actor and timestamp.
- Re-evaluate affected lifecycle conditions.

Reopening a completed stage requires explicit permission and a defined business reason.

# 16. Role-Based Transition Permissions

| Role | Permitted lifecycle responsibilities |
|---|---|
| Administrator | Configuration and authorized exceptional administration |
| Freight Operator | Arrival, registration and transport-related transitions |
| Yard Operator | Yard allocation and movement |
| Clearing Agent | Declaration preparation; no direct release approval |
| Customs Inspector | Inspection-related transitions |
| Customs Supervisor | Authorized customs decisions and hold resolution |
| Financial Officer | Financial processing and payment verification |
| Warehouse Manager | Warehouse allocation and dispatch |
| Security Officer | Gate-pass and exit operations |
| Importer | View permitted records; no operational clearance transitions |

Administrative access must not automatically bypass business safeguards.

# 17. Audit Requirements

The following events must be auditable:

- Container arrival.
- Container registration.
- Yard allocation and movement.
- Inspection start and completion.
- Customs decision.
- Hold creation and resolution.
- Financial clearance.
- Warehouse clearance.
- Release verification.
- Gate-pass issuance and revocation.
- Gate exit.
- Exception creation and resolution.
- Authorized reopening or correction.

Sensitive credentials and secrets must never be written to audit logs.

# 18. Testing Requirements

The test suite must verify:

## 18.1 Valid Transitions

- Expected to arrived.
- Arrived to registered.
- Registered to yard allocated.
- Required processing transitions.
- Successful release approval.
- Gate-pass issuance.
- Valid gate exit.

## 18.2 Invalid Transitions

- Skipping mandatory stages.
- Unauthorized state changes.
- Invalid source state.
- Missing required records.
- Duplicate exit.
- Reusing a used gate pass.
- Cancelling an exited container.

## 18.3 Hold Enforcement

- Active customs hold blocks release.
- Active financial hold blocks release.
- Security restriction blocks gate exit.
- Resolving one hold does not bypass another.
- New hold invalidates release eligibility.

## 18.4 Financial Conditions

- Unverified payment blocks financial clearance.
- Partial payment blocks full settlement where full payment is required.
- Payment reversal triggers re-evaluation.
- Duplicate payment verification is prevented.

## 18.5 Concurrency

- Concurrent allocation requests do not create conflicting allocations.
- Concurrent gate-exit requests do not create duplicate exits.
- Concurrent gate-pass issuance does not create duplicate active authorization.

## 18.6 History

- Every successful transition creates history.
- Failed transitions do not leave partial state updates.
- Historical records remain available after later transitions.

# 19. Acceptance Criteria

The lifecycle implementation is acceptable when:

- Every defined transition is controlled by backend logic.
- Invalid transitions are rejected.
- Permissions are enforced server-side.
- Active holds block affected operations.
- Departmental statuses remain independently traceable.
- Release eligibility is based on current authoritative records.
- Gate-pass issuance requires successful release verification.
- Gate exit requires a valid unused gate pass.
- Duplicate exits are prevented.
- State history is preserved.
- Critical multi-record changes are atomic.
- Automated tests cover positive and negative paths.

# 20. Final Lifecycle Rule

**The container lifecycle is a controlled operational process, not a freely editable status field.**

No user, administrator, ML prediction, previously successful verification or frontend action may bypass the backend transition rules.

A container may reach EXITED only after the system has validated its current release eligibility, gate-pass validity and required security checks.
