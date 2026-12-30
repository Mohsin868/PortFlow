
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Yard(models.Model):

    name = models.CharField(max_length=100, unique=True)

    code = models.CharField(
        max_length=20,
        unique=True,
    )

    location = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Yards"

    def __str__(self):
        return f"{self.name} ({self.code})"


class YardZone(models.Model):

    class ZoneType(models.TextChoices):
        IMPORT = "import", "Import"
        EXPORT = "export", "Export"
        INSPECTION = "inspection", "Inspection"
        RESTRICTED = "restricted", "Restricted"
        GENERAL = "general", "General Storage"

    yard = models.ForeignKey(
        Yard,
        on_delete=models.PROTECT,
        related_name="zones",
    )

    name = models.CharField(max_length=100)

    code = models.CharField(max_length=20)

    zone_type = models.CharField(
        max_length=20,
        choices=ZoneType.choices,
        default=ZoneType.GENERAL,
    )

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["yard", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["yard", "code"],
                name="unique_zone_code_per_yard",
            ),
        ]

    def __str__(self):
        return f"{self.yard.code} - {self.name}"


class YardSlot(models.Model):

    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        OCCUPIED = "occupied", "Occupied"
        BLOCKED = "blocked", "Blocked"
        MAINTENANCE = "maintenance", "Maintenance"

    zone = models.ForeignKey(
        YardZone,
        on_delete=models.PROTECT,
        related_name="slots",
    )

    code = models.CharField(max_length=30)

    capacity = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["zone", "code"]
        constraints = [
            models.UniqueConstraint(
                fields=["zone", "code"],
                name="unique_slot_code_per_zone",
            ),
        ]

    def __str__(self):
        return f"{self.zone.code} - {self.code}"
