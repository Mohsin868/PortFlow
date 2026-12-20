# PortFlow — Technology Stack and Technical Decisions

**Project:** PortFlow  
**Document:** Technology Stack Specification  
**Version:** 1.0  
**Status:** Proposed and selected for initial implementation  
**Target Demonstration:** 5 January 2027

---

# 1. Technology Selection Philosophy

Technology selection for PortFlow is based on:

1. Compatibility and stability.
2. Django ecosystem maturity.
3. Development speed.
4. Security.
5. Maintainability.
6. Database reliability.
7. Data science compatibility.
8. Ease of testing.
9. Academic demonstration requirements.
10. Available development time.

The project will prioritize reliable and understandable technologies over unnecessary technological complexity.

# 2. Core Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Programming language | Python 3.14.11 | Application development |
| Web framework | Django 5.2 LTS | Backend and web application |
| Database | PostgreSQL 18 | Relational data storage |
| ORM | Django ORM | Database interaction |
| Database driver | Psycopg 3 | PostgreSQL connectivity |
| Frontend | Django Templates | Server-rendered interface |
| Markup | HTML5 | Page structure |
| Styling | CSS3 | Application styling |
| UI framework | Bootstrap 5 | Responsive interface |
| Browser scripting | JavaScript | Interactive functionality |
| Charts | Chart.js | Analytics and dashboards |
| Data processing | Pandas | Data manipulation |
| Numerical computing | NumPy | Numerical operations |
| Machine learning | Scikit-learn | Risk and anomaly modelling |
| Model persistence | Joblib | Model artifact storage |
| Testing | Django TestCase | Application testing |
| Additional testing | pytest-django | Extended testing |
| PDF generation | ReportLab | Reports and printable documents |
| Version control | Git | Source control |
| Repository hosting | GitHub | Remote source management |
| Development editor | Visual Studio Code | Development environment |
| Terminal | PowerShell | Windows development commands |

Exact package versions will be recorded in requirements.txt and validated during environment setup.

# 3. Python

## Selected Version

Python 3.14.11.

## Responsibilities

- Django application logic.
- Data validation.
- Risk calculations.
- Machine learning.
- Report generation.
- Data processing.
- Automated tests.

## Selection Rationale

Python provides an extensive ecosystem for web development, database access, automation and data science.

Python 3.14.11 is a stable maintenance release and is supported by the selected Django LTS release.

## Compatibility Requirement

Third-party packages must be checked for Python 3.14 compatibility before installation.

# 4. Django

## Selected Version

Django 5.2 LTS.

Use the latest compatible patch release during environment setup.

## Django Features to Demonstrate

- Models.
- Model relationships.
- QuerySets.
- Object managers.
- Model validation.
- Forms and ModelForms.
- Class-based views.
- Function-based views where appropriate.
- URL routing.
- Template inheritance.
- Authentication.
- Authorization.
- Groups and permissions.
- Custom user model.
- Django Admin.
- Middleware.
- Signals.
- Database transactions.
- Database migrations.
- Query optimization.
- Static files.
- Media handling.
- Messages framework.
- Session management.
- Management commands.
- Automated testing.

## Architectural Rules

Django applications shall use reusable services for important business operations.

Views shall coordinate requests and responses rather than contain large amounts of business logic.

Critical operations shall not rely solely on signals.

# 5. PostgreSQL

## Selected Version

PostgreSQL 18 series.

## Responsibilities

- User records.
- Organizational structures.
- Container information.
- Freight records.
- Customs declarations.
- Inspections.
- Financial transactions.
- Clearance history.
- Audit records.
- Notifications.

## Database Requirements

- Primary keys.
- Foreign keys.
- Unique constraints.
- Check constraints.
- Appropriate indexes.
- Transactions.
- Referential integrity.
- Decimal monetary fields.
- Timezone-aware timestamps.

## Design Principles

1. Avoid unnecessary duplicate records.
2. Use meaningful foreign-key relationships.
3. Prevent invalid data through database constraints.
4. Use transactions for critical operations.
5. Index frequently searched fields where appropriate.
6. Optimize important queries.
7. Preserve financial and operational history.

# 6. Django ORM

The Django ORM will be the primary database interaction mechanism.

Expected techniques include:

- ForeignKey.
- OneToOneField.
- ManyToManyField.
- UniqueConstraint.
- CheckConstraint.
- Index.
- Q objects.
- F expressions.
- select_related().
- prefetch_related().
- annotate().
- aggregate().
- transaction.atomic().
- QuerySet filtering.
- Custom managers.
- Model validation.

Raw SQL will only be used when a documented requirement justifies it.

# 7. Database Driver

## Psycopg 3

Psycopg 3 will connect Django to PostgreSQL.

The selected driver version must be checked against the chosen Python and PostgreSQL versions.

# 8. Frontend Architecture

## 8.1 Django Templates

Django Templates will render the application interface.

Template organization will include:

- Shared base layout.
- Role-specific layouts where necessary.
- Reusable navigation.
- Dashboard templates.
- List pages.
- Detail pages.
- Create and update forms.
- Confirmation pages.
- Error pages.
- Printable documents.

## 8.2 HTML5

HTML5 will provide semantic page structure.

## 8.3 CSS3

CSS3 will provide project-specific visual customization.

## 8.4 Bootstrap 5

Bootstrap will provide:

- Responsive grids.
- Navigation bars.
- Cards.
- Forms.
- Tables.
- Modals.
- Dropdowns.
- Alerts.
- Badges.
- Responsive layouts.

Bootstrap components will be customized to maintain a consistent PortFlow identity.

## 8.5 JavaScript

JavaScript will support:

- Form interactions.
- Confirmation dialogs.
- Dynamic filters.
- Interactive tables.
- Dashboard enhancements.
- QR-related browser functionality where applicable.
- Client-side usability improvements.

Server-side validation remains mandatory.

# 9. Chart.js

Chart.js will be used for dashboard visualizations.

Planned visualizations:

- Container arrival trends.
- Container status distribution.
- Customs channel distribution.
- Inspection outcomes.
- Yard occupancy.
- Payment statistics.
- Outstanding invoices.
- Daily operational activity.

All charts shall use actual application data or explicitly identified demonstration data.

# 10. Data Science and Machine Learning

## 10.1 Pandas

Used for:

- Dataset preparation.
- Data cleaning.
- Feature preparation.
- CSV import and export.
- Model evaluation data processing.

## 10.2 NumPy

Used for:

- Numerical calculations.
- Feature transformations.
- Statistical operations.

## 10.3 Scikit-learn

Used for:

- Machine learning pipelines.
- Classification or anomaly detection.
- Model evaluation.
- Feature preprocessing.
- Cross-validation.
- Performance measurement.

## 10.4 Joblib

Used to persist trained model artifacts.

## 10.5 Risk Engine Architecture

PortFlow shall use two complementary assessment layers:

### Layer 1 — Rule-Based Risk Engine

This layer evaluates configurable operational rules.

Potential indicators:

- Weight discrepancies.
- HS classification risk.
- Origin risk configuration.
- Declaration inconsistencies.
- Historical inspection indicators.

### Layer 2 — Machine Learning Engine

This layer evaluates prepared numerical and categorical features using a trained model.

The model shall have documented:

- Training dataset.
- Feature definitions.
- Preprocessing pipeline.
- Algorithm.
- Training procedure.
- Evaluation metrics.
- Model version.
- Prediction limitations.

The model shall not independently authorize container release.

## 10.6 Explainability

The application shall show meaningful contributing risk factors.

A numerical prediction without a human-readable explanation will not be considered sufficient.

## 10.7 Data Integrity

Synthetic training and demonstration datasets must be identified as synthetic.

They must not be represented as genuine government customs records.

# 11. Reporting and Document Generation

## ReportLab

ReportLab will be considered for:

- Duty invoices.
- Payment receipts.
- Inspection reports.
- Container movement reports.
- Gate passes.
- Operational summaries.

## CSV

CSV exports will be generated for authorized operational records.

Export permissions shall respect the requesting user's data access.

# 12. Testing Stack

## 12.1 Django TestCase

Used for:

- Model tests.
- Form validation.
- View tests.
- Authentication tests.
- Permission tests.
- Business service tests.
- Integration tests.

## 12.2 pytest-django

Used where it improves test organization and reusable fixtures.

## 12.3 Testing Requirements

Tests shall cover:

- Valid and invalid input.
- Duplicate records.
- Object ownership.
- Unauthorized requests.
- Model constraints.
- State transitions.
- Financial calculations.
- Risk scoring.
- Inspection workflows.
- Gate-pass authorization.
- Container exit.
- Regression scenarios.

# 13. Version Control

## Git

Git will track source code and project documentation.

## GitHub

GitHub will host the remote repository.

## Branching Strategy

The initial branch will be:

main

Feature branches may be used for substantial independent functionality.

Example:

- feature/authentication
- feature/container-management
- feature/customs-management
- feature/risk-engine
- feature/clearance-system
- feature/reporting

## Commit Principles

Commits shall:

- Describe their actual changes.
- Be reasonably focused.
- Avoid committing secrets.
- Avoid committing virtual environments.
- Avoid committing generated database files.
- Be created after verified milestones.

# 14. Development Environment

Primary development environment:

- Operating system: Windows.
- Editor: Visual Studio Code.
- Terminal: PowerShell.
- Python environment: .venv.
- Source control: Git.
- Database: PostgreSQL.
- Browser: Modern Chromium-based browser.

## Environment Configuration

Environment-specific settings shall be stored in environment variables.

The repository shall include:

- .env.example
- .gitignore
- requirements.txt
- README.md

The actual .env file shall never be committed.

# 15. Proposed Django Project Organization

The final application structure will be reviewed before implementation.

Proposed Django applications:

| Django app | Responsibility |
|---|---|
| accounts | Users, profiles and roles |
| core | Shared utilities and dashboard routing |
| organization | Ports, terminals and departments |
| yards | Yards, zones and storage slots |
| freight | Trains, wagons, trucks and arrivals |
| containers | Container records and movements |
| importers | Importers and clearing agents |
| customs | HS codes, declarations and tariffs |
| risk | Risk scoring and ML integration |
| inspections | Inspections and examination records |
| finance | Duties, invoices and payments |
| warehouses | Storage and dispatch |
| clearance | Clearance decisions and gate passes |
| security | Gate entry, verification and exit |
| notifications | In-app notifications |
| audit | Activity and decision history |
| reports | Exports and printable documents |

The number and boundaries of applications may be adjusted during architecture design to avoid unnecessary fragmentation.

# 16. Architectural Principles

## 16.1 Modular Monolith

All core functionality will initially reside within one Django project.

Each application will have clear business responsibilities.

## 16.2 Service Layer

Important business operations will use explicit service functions.

Examples:

- Container allocation.
- Customs declaration submission.
- Risk assessment.
- Duty calculation.
- Payment verification.
- Clearance evaluation.
- Gate-pass generation.
- Container exit.

## 16.3 Transaction Safety

Financial and clearance operations shall use database transactions where appropriate.

## 16.4 Django Signals

Signals may automate secondary actions.

Examples:

- Notification creation.
- Inspection task creation.
- Audit-related secondary processing.

Critical authorization shall remain in explicit services.

## 16.5 Authorization

Permissions shall be checked on the server side.

Role checks and object ownership checks shall be enforced for sensitive operations.

# 17. Dependency Management

Python dependencies shall be installed within the project virtual environment.

A requirements.txt file shall record the validated dependencies.

The project shall avoid unnecessary packages.

Dependencies shall be reviewed for:

- Python compatibility.
- Django compatibility.
- Maintenance status.
- Security.
- License.
- Installation reliability.

# 18. Technology Exclusions

The initial release will not require:

- React.
- Node.js backend.
- Microservices.
- Kubernetes.
- Docker orchestration.
- Redis-based distributed infrastructure.
- Live customs integrations.
- Live banking integrations.
- Paid proprietary services.

These technologies may be reconsidered only if a genuine project requirement justifies them.

# 19. Official Technology References

- Django downloads: https://www.djangoproject.com/download/
- Django documentation: https://docs.djangoproject.com/en/5.2/
- Python downloads: https://www.python.org/downloads/
- PostgreSQL: https://www.postgresql.org/
- Psycopg documentation: https://www.psycopg.org/psycopg3/docs/
- Bootstrap documentation: https://getbootstrap.com/docs/5.3/
- Chart.js documentation: https://www.chartjs.org/docs/
- Scikit-learn documentation: https://scikit-learn.org/stable/
- Pandas documentation: https://pandas.pydata.org/docs/
- NumPy documentation: https://numpy.org/doc/
- ReportLab documentation: https://www.reportlab.com/docs/

# 20. Technology Approval Checklist

- [x] Python version selected.
- [x] Django release series selected.
- [x] PostgreSQL release series selected.
- [x] Django Templates selected.
- [x] Bootstrap selected.
- [x] JavaScript selected.
- [x] Chart.js selected.
- [x] Scikit-learn selected.
- [x] Pandas and NumPy selected.
- [x] ReportLab selected.
- [x] Git and GitHub selected.
- [ ] Exact package versions validated in the virtual environment.
- [ ] Database connectivity tested.
- [ ] Final dependency lock recorded.

# 21. Final Technical Direction

PortFlow shall be implemented as a modular Django monolith using PostgreSQL, server-rendered Django Templates and an integrated machine learning risk-assessment component.

The selected stack prioritizes reliability, maintainability, academic demonstration value and development within the January 2027 deadline.

**Technology decision status:** Selected for initial implementation, subject to compatibility verification.
