
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class CustomsDeclaration(models.Model):

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        UNDER_REVIEW = "under_review", "Under Review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    container = models.OneToOneField(
        "freight.Container",
        on_delete=models.PROTECT,
        related_name="customs_declaration",
    )

    declaration_number = models.CharField(
        max_length=50,
        unique=True,
    )

    goods_description = models.TextField()

    declared_value = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    currency = models.CharField(
        max_length=3,
        default="PKR",
    )

    country_of_origin = models.CharField(
        max_length=100,
    )

    customs_office = models.CharField(
        max_length=150,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_customs_declarations",
    )

    submitted_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.declaration_number


class CustomsDuty(models.Model):

    class DutyType(models.TextChoices):
        CUSTOMS_DUTY = "customs_duty", "Customs Duty"
        SALES_TAX = "sales_tax", "Sales Tax"
        INCOME_TAX = "income_tax", "Income Tax"
        REGULATORY_DUTY = "regulatory_duty", "Regulatory Duty"
        ADDITIONAL_DUTY = "additional_duty", "Additional Customs Duty"
        OTHER = "other", "Other"

    declaration = models.ForeignKey(
        CustomsDeclaration,
        on_delete=models.PROTECT,
        related_name="duties",
    )

    duty_type = models.CharField(
        max_length=30,
        choices=DutyType.choices,
    )

    taxable_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    rate_percent = models.DecimalField(
        max_digits=7,
        decimal_places=3,
        validators=[MinValueValidator(0)],
    )

    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    currency = models.CharField(
        max_length=3,
        default="PKR",
    )

    assessed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assessed_customs_duties",
    )

    assessed_at = models.DateTimeField(auto_now_add=True)

    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["assessed_at"]

    def __str__(self):
        return (
            f"{self.get_duty_type_display()} - "
            f"{self.declaration.declaration_number}"
        )


class CustomsInspection(models.Model):

    class InspectionType(models.TextChoices):
        DOCUMENT = "document", "Document Inspection"
        PHYSICAL = "physical", "Physical Inspection"
        SCANNER = "scanner", "Scanner Inspection"
        RISK_BASED = "risk_based", "Risk-Based Inspection"

    class Outcome(models.TextChoices):
        PENDING = "pending", "Pending"
        PASSED = "passed", "Passed"
        FLAGGED = "flagged", "Flagged"
        FAILED = "failed", "Failed"

    declaration = models.ForeignKey(
        CustomsDeclaration,
        on_delete=models.PROTECT,
        related_name="inspections",
    )

    inspection_type = models.CharField(
        max_length=20,
        choices=InspectionType.choices,
    )

    outcome = models.CharField(
        max_length=20,
        choices=Outcome.choices,
        default=Outcome.PENDING,
        db_index=True,
    )

    findings = models.TextField(blank=True)

    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="customs_inspections",
    )

    inspected_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.declaration.declaration_number} - "
            f"{self.get_inspection_type_display()}"
        )


class CustomsHold(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        RELEASED = "released", "Released"

    declaration = models.ForeignKey(
        CustomsDeclaration,
        on_delete=models.PROTECT,
        related_name="holds",
    )

    reason = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )

    imposed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="imposed_customs_holds",
    )

    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="resolved_customs_holds",
        null=True,
        blank=True,
    )

    resolution_notes = models.TextField(blank=True)

    imposed_at = models.DateTimeField(auto_now_add=True)

    resolved_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-imposed_at"]

    def __str__(self):
        return (
            f"Hold - {self.declaration.declaration_number} "
            f"({self.get_status_display()})"
        )
