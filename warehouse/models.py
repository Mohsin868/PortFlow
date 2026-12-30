
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Warehouse(models.Model):

    name = models.CharField(max_length=150)
    code = models.CharField(max_length=30, unique=True)
    location = models.CharField(max_length=200)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class WarehouseZone(models.Model):

    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name="zones",
    )

    name = models.CharField(max_length=100)
    code = models.CharField(max_length=30)

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["warehouse", "code"]
        constraints = [
            models.UniqueConstraint(
                fields=["warehouse", "code"],
                name="unique_warehouse_zone_code",
            ),
        ]

    def __str__(self):
        return f"{self.warehouse.code} - {self.code}"


class StorageLocation(models.Model):

    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        OCCUPIED = "occupied", "Occupied"
        BLOCKED = "blocked", "Blocked"
        MAINTENANCE = "maintenance", "Maintenance"

    zone = models.ForeignKey(
        WarehouseZone,
        on_delete=models.PROTECT,
        related_name="storage_locations",
    )

    location_code = models.CharField(max_length=30)

    capacity_tons = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
        db_index=True,
    )

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["zone", "location_code"]
        constraints = [
            models.UniqueConstraint(
                fields=["zone", "location_code"],
                name="unique_storage_location_code",
            ),
        ]

    def __str__(self):
        return f"{self.zone.code} - {self.location_code}"


class WarehouseReceipt(models.Model):

    class Status(models.TextChoices):
        RECEIVED = "received", "Received"
        STORED = "stored", "Stored"
        RELEASED = "released", "Released"

    container = models.OneToOneField(
        "freight.Container",
        on_delete=models.PROTECT,
        related_name="warehouse_receipt",
    )

    storage_location = models.ForeignKey(
        StorageLocation,
        on_delete=models.PROTECT,
        related_name="receipts",
    )

    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="warehouse_receipts",
    )

    received_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.RECEIVED,
        db_index=True,
    )

    notes = models.TextField(blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-received_at"]

    def __str__(self):
        return f"Receipt - {self.container.container_number}"
