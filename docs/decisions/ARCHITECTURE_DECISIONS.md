# PortFlow — Architecture Decision Records (ADR)



## 1. Document Purpose



This document records the major architectural and technical decisions made during the design and development of PortFlow.



Each decision includes its context, selected approach, alternatives considered, and expected consequences.



The purpose is to:

- Maintain architectural consistency.

- Explain why particular technologies and patterns were selected.

- Prevent contradictory implementation decisions.

- Support future maintenance and development.

- Provide technical justification during academic evaluation and viva.



## 2. ADR Status Definitions



| Status | Meaning |

|---|---|

| Proposed | Under consideration |

| Accepted | Approved for implementation |

| Superseded | Replaced by a newer decision |

| Deprecated | No longer recommended |



Unless otherwise stated, decisions in this document are accepted design decisions. They remain subject to review if technical requirements change.



---



# 3. ADR-001: Selection of Python



*\*Status:\*\* Accepted



### Context



PortFlow requires a maintainable backend capable of handling operational workflows, database operations, reporting, data processing, and machine learning.



### Decision



Use Python 3.14.11 as the primary programming language.



### Alternatives Considered



- Java

- JavaScript with Node.js

- PHP

- C#



### Rationale



Python provides:

- Strong integration with Django.

- Readable and maintainable syntax.

- Mature database and data-processing libraries.

- Machine learning ecosystem support.

- Extensive documentation and community resources.



### Consequences



- All backend application logic will use Python.

- Dependencies will be managed in a project virtual environment.

- Compatible package versions must be verified before installation.



---



# 4. ADR-002: Selection of Django 5.2 LTS



*\*Status:\*\* Accepted



### Context



PortFlow requires authentication, authorization, database management, forms, administrative interfaces, security protections, and server-side rendering.



### Decision



Use Django 5.2 LTS, installing its latest compatible patch release.



### Alternatives Considered



- Django 6.1

- Flask

- FastAPI

- Express.js



### Rationale



Django provides an integrated framework with:

- Authentication and session management.

- ORM and database migrations.

- Built-in administrative interface.

- Form handling and validation.

- CSRF protection.

- Security features.

- Mature documentation and ecosystem.



The 5.2 LTS release provides a longer support horizon than the newer feature-release branch.



### Consequences



- Django will be the central application framework.

- Built-in Django capabilities will be preferred over unnecessary third-party replacements.

- The project will follow Django conventions.

- The exact installed patch version will be documented.



---



# 5. ADR-003: Selection of PostgreSQL 18



*\*Status:\*\* Accepted



### Context



PortFlow manages interconnected operational records, financial transactions, container movements, declarations, inspections, and release approvals.



Data integrity is essential.



### Decision



Use PostgreSQL 18 as the primary relational database.



### Alternatives Considered



- SQLite

- MySQL

- PostgreSQL 19



### Rationale



PostgreSQL provides:

- Strong relational integrity.

- Transactions and concurrency control.

- Foreign-key constraints.

- Indexing capabilities.

- Advanced query capabilities.

- Reliable support for Django.



PostgreSQL 18 is selected as a mature supported release rather than immediately adopting a newly released major version.



### Consequences



- PostgreSQL will be used for development and final demonstration.

- Database configuration will be stored in environment variables.

- Database migrations will be maintained through Django.

- SQLite-specific assumptions will be avoided.



---



# 6. ADR-004: Modular Django Monolith



*\*Status:\*\* Accepted



### Context



PortFlow contains multiple interconnected business departments. These departments share users, containers, transport records, financial information, and operational status.



### Decision



Implement PortFlow as a modular Django monolith.



### Alternatives Considered



- Microservices architecture.

- Separate applications with independent databases.

- A single large, unstructured Django application.



### Rationale



A modular monolith provides:

- Clear separation of business responsibilities.

- Simpler development and deployment.

- Easier transaction management.

- Direct integration between related modules.

- Lower infrastructure complexity.

- A realistic architecture for an academic project.



### Consequences



- Each major business domain will have a dedicated Django application.

- Applications will communicate through defined model, service, and interface boundaries.

- Business logic will not be placed indiscriminately inside views.

- Microservices will not be introduced without a genuine requirement.



---



# 7. ADR-005: Django Templates Instead of a React SPA



*\*Status:\*\* Accepted



### Context



The application requires dashboards, forms, tables, administrative screens, and operational interfaces.



A separate frontend framework is not necessary to meet these requirements.



### Decision



Use Django Templates with Bootstrap 5, HTML5, CSS3, and vanilla JavaScript.



### Alternatives Considered



- React with a REST API.

- Vue.js.

- Angular.

- A separate frontend and backend deployment.



### Rationale



Server-rendered pages provide:

- Simpler application architecture.

- Integrated Django authentication.

- Straightforward CSRF protection.

- Reduced frontend build complexity.

- Faster development of CRUD-heavy workflows.

- Easier demonstration and maintenance.



### Consequences



- Django will render the primary application interface.

- Bootstrap will provide responsive layout components.

- JavaScript will support focused interactions.

- Chart.js may be used for dashboard visualizations.

- A separate React frontend is outside the initial project scope.



---



# 8. ADR-006: Custom User Model Before Initial Migration



*\*Status:\*\* Accepted



### Context



PortFlow requires multiple operational roles and a controlled authentication structure.



Changing Django's user model after the initial database migration can introduce significant complications.



### Decision



Create a custom Django user model before running the first database migration.



### Alternatives Considered



- Using Django's default User model.

- Extending the default user through a profile model only.



### Rationale



A custom user model provides flexibility for:

- Role assignment.

- Account status.

- Authentication-related requirements.

- Future user-specific fields.

- Consistent authorization design.



### Consequences



- The custom user model must be configured through `AUTH\_USER\_MODEL` before the first migration.

- All relationships to users must reference the configured user model.

- User creation and authentication must follow Django's supported mechanisms.



---



# 9. ADR-007: Role-Based and Object-Level Authorization



*\*Status:\*\* Accepted



### Context



Different departments must access different operations and records.



A user must not gain access to another customer's or department's restricted information merely by changing a URL or submitted identifier.



### Decision



Use role-based access control combined with object-level ownership and authorization checks.



### Alternatives Considered



- Hiding navigation links only.

- Allowing every authenticated user to access all modules.

- Relying exclusively on frontend restrictions.



### Rationale



PortFlow requires both:

- Function-level authorization: whether a user may perform an operation.

- Object-level authorization: whether a user may access a particular record.



### Consequences



- Django permissions and groups will support role-based access.

- Views and services will validate access on the server.

- Querysets will be restricted where appropriate.

- Frontend visibility will improve usability but will never replace backend authorization.

- Sensitive operations will require explicit permission checks.



---



# 10. ADR-008: Service-Layer Business Logic



*\*Status:\*\* Accepted



### Context



Critical PortFlow workflows involve multiple related records and business rules.



Examples include duty calculation, container release verification, payment processing, and yard allocation.



### Decision



Use dedicated service functions or service modules for important business operations.



### Alternatives Considered



- Putting all business logic inside views.

- Relying entirely on model methods.

- Using signals for all workflow coordination.



### Rationale



A service layer provides:

- Reusable business logic.

- Clear separation between HTTP handling and operations.

- Easier unit testing.

- Better transaction management.

- More consistent enforcement of business rules.



### Consequences



- Views will primarily handle requests, validation, authorization, and responses.

- Services will coordinate important business operations.

- Model methods may contain behavior closely related to individual entities.

- Signals will be reserved for appropriate secondary actions rather than critical workflows.



---



# 11. ADR-009: Atomic Transactions for Critical Operations



*\*Status:\*\* Accepted



### Context



Some operations update multiple related records.



A partial update could leave PortFlow in an inconsistent state.



### Decision



Use Django database transactions, particularly `transaction.atomic()`, for operations that must succeed or fail as a complete unit.



### Applicable Operations



- Payment recording and verification.

- Duty assessment and invoice generation.

- Container allocation and movement.

- Customs decisions involving related status changes.

- Final release verification.

- Gate-pass issuance.

- Other multi-record critical workflows.



### Alternatives Considered



- Saving each record independently.

- Relying exclusively on application-level validation.



### Rationale



Atomic transactions help ensure that related database changes are committed together.



### Consequences



- Critical service operations will define clear transaction boundaries.

- Database constraints will reinforce application-level validation.

- Concurrency-sensitive operations will be tested.

- External side effects will not be treated as automatically reversible database operations.



---



# 12. ADR-010: Independent Departmental Statuses



*\*Status:\*\* Accepted



### Context



A container passes through several departments.



Customs, inspection, finance, warehouse, and security may progress independently.



A single status field cannot accurately represent every department's work.



### Decision



Maintain departmental statuses separately from the overall container lifecycle status.



### Alternatives Considered



- One large container status enumeration for every operation.

- Independent statuses without an overall lifecycle indicator.



### Rationale



Separate statuses provide:

- Clear departmental responsibility.

- More accurate operational reporting.

- Better identification of pending work.

- Easier handling of holds and exceptions.

- A more understandable container detail page.



### Consequences



- Each department will maintain its relevant workflow status.

- The container lifecycle status will provide an overall operational summary.

- Status transitions will be validated by backend business rules.

- A container's overall status must not override an active departmental hold.



---



# 13. ADR-011: Centralized Container Release Verification



*\*Status:\*\* Accepted



### Context



Container release is a critical operation.



A container must not leave the facility if required clearances remain incomplete.



### Decision



Implement centralized release verification through a dedicated backend service.



### Required Checks



The release process must verify:

- Customs clearance.

- Required inspection completion.

- Financial obligations.

- Warehouse authorization where applicable.

- Active holds and exceptions.

- Required security checks.

- Relevant gate-pass conditions.



### Alternatives Considered



- Allowing individual departments to issue release approval independently.

- Relying on a frontend button to determine release eligibility.



### Rationale



Centralized verification ensures that all required conditions are checked consistently.



### Consequences



- No frontend-only release decision is trusted.

- Release eligibility is recalculated on the server.

- Applicable holds block release.

- Gate-pass issuance must use verified release eligibility.

- Critical release decisions must be auditable.

- Concurrent changes must not bypass release requirements.



---



# 14. ADR-012: Machine Learning as Advisory Risk Assessment



*\*Status:\*\* Accepted



### Context



PortFlow may use machine learning to support risk identification and operational prioritization.



However, machine learning predictions must not replace legal, financial, customs, or departmental authorization.



### Decision



Use machine learning as an advisory risk-assessment component only.



### Alternatives Considered



- Automatic customs clearance based on model output.

- Automatic rejection of declarations based solely on prediction.

- No machine learning component.



### Rationale



An advisory model can demonstrate practical machine learning integration while keeping operational decisions accountable and rule-based.



### Consequences



- Model output may inform risk scores and inspection priorities.

- Human-authorized departmental decisions remain authoritative.

- Model predictions cannot independently approve or deny container release.

- Model versions and relevant prediction results should be traceable.

- Prediction limitations must be documented.



---



# 15. ADR-013: Academic Simulation and External Integration Boundary



*\*Status:\*\* Accepted



### Context



PortFlow represents a simulated dry-port and freight-terminal management environment.



Real government, financial, railway, and scanning integrations would require external authorization, credentials, infrastructure, and additional compliance.



### Decision



Implement the system as a self-contained academic simulation.



### Out of Scope



The initial project will not claim live integration with:

- FBR or WeBOC.

- Pakistan Single Window.

- Commercial banks or payment gateways.

- Live railway tracking systems.

- Physical scanning or X-ray equipment.

- External customs clearance systems.



### Rationale



A controlled simulation allows the project to demonstrate complete workflows without falsely representing external connectivity.



### Consequences



- Demonstration data will be generated or entered within the application.

- Payment verification will be simulated.

- X-ray examination records will represent simulated examination results.

- External integration boundaries will remain clearly documented.

- The application must never claim that simulated approvals are official government approvals.



---



# 16. ADR-014: Django ORM and Database Migrations



*\*Status:\*\* Accepted



### Context



The application contains many interconnected entities and requires controlled database schema changes.



### Decision



Use Django ORM and Django's migration framework.



### Alternatives Considered



- Raw SQL for all database operations.

- A separate database access layer.

- Manual database schema management.



### Rationale



Django ORM provides:

- Model definitions.

- Relationship management.

- Query construction.

- Validation integration.

- Migration generation and application.

- Consistency with Django applications.



### Consequences



- Database models will define the primary application data structure.

- Migrations will be committed to version control.

- Destructive migrations will be reviewed carefully.

- Raw SQL will be reserved for cases where it offers a justified advantage.



---



# 17. ADR-015: Testing Strategy



*\*Status:\*\* Accepted



### Context



PortFlow contains sensitive authorization and operational rules.



A feature that appears functional may still violate important business constraints.



### Decision



Use Django's testing framework, supplemented by pytest and pytest-django where appropriate.



### Testing Levels



- Unit tests.

- Model and validation tests.

- Service-layer tests.

- Integration tests.

- Permission and ownership tests.

- Workflow tests.

- Regression tests.

- End-to-end acceptance scenarios.



### Rationale



Testing must verify both normal workflows and prohibited operations.



### Consequences



- Critical business services will have automated tests.

- Every major role will have permission tests.

- Release-blocking conditions will be tested.

- Financial and lifecycle operations will receive additional coverage.

- Test results will be reviewed before major milestones.



---



# 18. ADR-016: Security and File Upload Handling



*\*Status:\*\* Accepted



### Context



PortFlow may store declarations, invoices, inspection evidence, and other operational documents.



Uploaded files and user input introduce security risks.



### Decision



Apply Django security protections and validate uploaded content on the backend.



### Security Measures



- CSRF protection.

- Secure password handling.

- Server-side authorization.

- Object-level access checks.

- Input validation.

- Safe template rendering.

- File type and size restrictions.

- Environment-based secret management.

- Audit logging for important operations.

- Appropriate production security settings.



### Consequences



- Uploaded files will not be trusted based only on their filename or extension.

- Sensitive files will not be placed in publicly accessible static directories.

- Access to documents will be permission-checked.

- Secrets will not be committed to Git.

- Security tests will cover important application boundaries.



---



# 19. ADR-017: Reporting and Data Processing



*\*Status:\*\* Accepted



### Context



Management and operational users require summaries of container activity, clearance progress, financial records, and departmental performance.



### Decision



Use Django ORM aggregations for routine reporting and Pandas/NumPy for appropriate analytical processing.



Chart.js will support browser-based visualizations.



### Alternatives Considered



- A separate analytics platform.

- Manual report calculations inside templates.

- Loading all operational records into the browser.



### Rationale



This approach supports useful reporting without introducing an unnecessary analytics infrastructure.



### Consequences



- Reports will use authorized and appropriately filtered data.

- Database aggregation will be preferred for routine summaries.

- Large datasets will use pagination and query optimization.

- Chart data will be prepared by backend views or services.

- Financial totals must use appropriate decimal arithmetic rather than floating-point calculations.



---



# 20. ADR-018: Document Generation



*\*Status:\*\* Accepted



### Context



Operational users may require printable invoices, gate passes, declarations, and reports.



### Decision



Use ReportLab for server-generated PDF documents where required.



### Alternatives Considered



- Browser printing only.

- Manually generated PDF files.

- A separate document-generation service.



### Rationale



ReportLab provides programmatic PDF generation within the Python ecosystem.



### Consequences



- Generated documents will use verified database information.

- Document generation will respect user permissions.

- Generated files will be associated with appropriate records.

- Official-looking simulated documents will be clearly understood as academic demonstration outputs.



---



# 21. ADR-019: Auditability of Important Operations



*\*Status:\*\* Accepted



### Context



PortFlow involves decisions that affect financial records, container custody, inspections, and release eligibility.



It must be possible to understand who performed important actions and when.



### Decision



Maintain structured audit records for important business operations.



### Auditable Events



- Authentication-related security events where appropriate.

- Important record creation and updates.

- Customs decisions.

- Inspection outcomes.

- Financial adjustments and payment verification.

- Holds and exceptions.

- Release verification.

- Gate-pass issuance.

- Container exit.



### Consequences



- Important actions will record the responsible user and timestamp.

- Audit records will not be treated as ordinary editable operational notes.

- Sensitive information will be excluded from logs where inappropriate.

- Audit access will be restricted.

- Audit integrity will be considered in critical workflow design.



---



# 22. ADR-020: Architecture and Implementation Priorities



*\*Status:\*\* Accepted



### Context



PortFlow has a substantial scope and a fixed academic demonstration deadline.



Implementing every proposed enhancement before a working end-to-end workflow would create unnecessary delivery risk.



### Decision



Develop the project incrementally, prioritizing a reliable operational vertical slice.



### Priority Order



*\*Priority 1 — Foundation\*\*

- Project configuration.

- Custom user model.

- Authentication.

- Roles and permissions.

- Database structure.

- Shared application layout.



*\*Priority 2 — Core Operations\*\*

- Customers.

- Trains and transport movements.

- Manifests.

- Containers.

- Yard allocation.

- Container lifecycle.



*\*Priority 3 — Clearance\*\*

- Customs declarations.

- HS code classification.

- Risk assessment.

- Inspections.

- Customs decisions.



*\*Priority 4 — Financial and Release Operations\*\*

- Duty assessment.

- Invoices.

- Payments.

- Warehouse authorization.

- Release verification.

- Gate passes and exits.



*\*Priority 5 — Supporting Features\*\*

- Documents.

- Notifications.

- Audit history.

- Dashboards.

- Reports.

- PDF generation.



*\*Priority 6 — Refinement\*\*

- Responsive design.

- Usability improvements.

- Performance.

- Security review.

- Regression testing.

- Demonstration preparation.



### Consequences



- Core workflows will be implemented and tested before optional enhancements.

- Each milestone will have demonstrable results.

- Unnecessary complexity will be avoided.

- Stretch features will not compromise essential operational correctness.



---



# 23. Final Architecture Summary



PortFlow will use the following architecture:



| Area | Selected Technology or Approach |

|---|---|

| Programming language | Python 3.14.11 |

| Backend framework | Django 5.2 LTS |

| Database | PostgreSQL 18 |

| Database access | Django ORM |

| Frontend | Django Templates |

| UI framework | Bootstrap 5 |

| Client-side scripting | Vanilla JavaScript |

| Charts | Chart.js |

| Data processing | Pandas and NumPy |

| Machine learning | Scikit-learn |

| Model persistence | Joblib |

| PDF generation | ReportLab |

| Automated testing | Django TestCase, pytest, pytest-django |

| Version control | Git and GitHub |

| Architecture | Modular Django Monolith |

| Authorization | Role-based and object-level checks |

| Critical operations | Service layer and atomic transactions |



## Final Architectural Principle



PortFlow must prioritize data integrity, security, accountability, and operational correctness over unnecessary technical complexity.



The system is an academic dry-port management simulation. Its simulated workflows must be internally consistent, demonstrable, and supported by automated tests.

No machine learning prediction, frontend control, or individual departmental action may bypass the backend rules governing final container release.
