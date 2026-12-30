
from django.conf import settings
from django.core.validators import MinLengthValidator
from django.db import models


class SecurityInspection(models.Model):

    class InspectionType(models.TextChoices):
        DOCUMENT = "document", "Document Verification"
        SEAL = "seal", "Seal Verification"
        PHYSICAL = "physical", "Physical Security Check"
        FINAL = "final", "Final Gate Inspection"

    class Outcome(models.TextChoices):
        PENDING = "pending", "Pending"
        PASSED = "passed", "Passed"
        FLAGGED = "flagged", "Flagged"
        FAILED = "failed", "Failed"

    container = models.ForeignKey(
        "freight.Container",
        on_delete=models.PROTECT,
        related_name="security_inspections",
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
    inspected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="security_inspections",
    )
    inspected_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.container.container_number} - "
            f"{self.get_inspection_type_display()}"
        )


class SecurityHold(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        RELEASED = "released", "Released"

    container = models.ForeignKey(
        "freight.Container",
        on_delete=models.PROTECT,
        related_name="security_holds",
    )
    reason = models.TextField(
        validators=[MinLengthValidator(5)],
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )
    imposed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="security_holds_imposed",
    )
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="security_holds_resolved",
        null=True,
        blank=True,
    )
    resolution_notes = models.TextField(blank=True)
    imposed_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-imposed_at"]

    def __str__(self):
        return f"Security Hold - {self.container.container_number}"
