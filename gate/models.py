
from django.conf import settings
from django.core.validators import MinLengthValidator
from django.db import models


class GatePass(models.Model):

    class Status(models.TextChoices):
        ISSUED = "issued", "Issued"
        USED = "used", "Used"
        CANCELLED = "cancelled", "Cancelled"

    container = models.OneToOneField(
        "freight.Container",
        on_delete=models.PROTECT,
        related_name="gate_pass",
    )

    pass_number = models.CharField(
        max_length=40,
        unique=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ISSUED,
        db_index=True,
    )

    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="gate_passes_issued",
    )

    issued_at = models.DateTimeField(auto_now_add=True)

    valid_until = models.DateTimeField()

    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-issued_at"]

    def __str__(self):
        return f"{self.pass_number} - {self.container.container_number}"


class GateRelease(models.Model):

    class Status(models.TextChoices):
        RELEASED = "released", "Released"
        REVOKED = "revoked", "Revoked"

    gate_pass = models.OneToOneField(
        GatePass,
        on_delete=models.PROTECT,
        related_name="release",
    )

    container = models.ForeignKey(
        "freight.Container",
        on_delete=models.PROTECT,
        related_name="gate_releases",
    )

    released_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="gate_releases",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.RELEASED,
        db_index=True,
    )

    vehicle_registration = models.CharField(
        max_length=30,
        validators=[MinLengthValidator(3)],
    )

    driver_name = models.CharField(
        max_length=100,
        validators=[MinLengthValidator(2)],
    )

    release_notes = models.TextField(blank=True)

    released_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-released_at"]

    def __str__(self):
        return f"Gate Release - {self.container.container_number}"
