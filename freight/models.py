
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class FreightManifest(models.Model):

    class TransportMode(models.TextChoices):
        RAIL = "rail", "Rail"
        ROAD = "road", "Road"
        MULTIMODAL = "multimodal", "Multimodal"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        ARRIVED = "arrived", "Arrived"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    manifest_number = models.CharField(
        max_length=40,
        unique=True,
    )

    transport_mode = models.CharField(
        max_length=20,
        choices=TransportMode.choices,
        default=TransportMode.RAIL,
    )

    carrier_name = models.CharField(max_length=150)

    origin = models.CharField(max_length=150)

    destination = models.CharField(max_length=150)

    expected_arrival = models.DateTimeField(
        null=True,
        blank=True,
    )

    actual_arrival = models.DateTimeField(
        null=True,
        blank=True,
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
        related_name="created_freight_manifests",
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
        return self.manifest_number


class Wagon(models.Model):

    class Status(models.TextChoices):
        REGISTERED = "registered", "Registered"
        ARRIVED = "arrived", "Arrived"
        UNLOADING = "unloading", "Unloading"
        UNLOADED = "unloaded", "Unloaded"
        DEPARTED = "departed", "Departed"

    manifest = models.ForeignKey(
        FreightManifest,
        on_delete=models.PROTECT,
        related_name="wagons",
    )

    wagon_number = models.CharField(
        max_length=40,
        unique=True,
    )

    wagon_type = models.CharField(
        max_length=80,
    )

    sequence_number = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
    )

    payload_capacity_tons = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.REGISTERED,
        db_index=True,
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["manifest", "sequence_number"]

        constraints = [
            models.UniqueConstraint(
                fields=["manifest", "sequence_number"],
                name="unique_wagon_sequence_per_manifest",
            ),
        ]

    def __str__(self):
        return self.wagon_number


class Container(models.Model):

    class SizeType(models.TextChoices):
        TWENTY_FT = "20ft", "20 Feet"
        FORTY_FT = "40ft", "40 Feet"
        FORTY_FIVE_FT = "45ft", "45 Feet"

    class ContainerType(models.TextChoices):
        GENERAL = "general", "General Purpose"
        REEFER = "reefer", "Refrigerated"
        OPEN_TOP = "open_top", "Open Top"
        TANK = "tank", "Tank"
        FLAT_RACK = "flat_rack", "Flat Rack"

    class Status(models.TextChoices):
        REGISTERED = "registered", "Registered"
        ARRIVED = "arrived", "Arrived"
        IN_YARD = "in_yard", "In Yard"
        DEPARTED = "departed", "Departed"
        CANCELLED = "cancelled", "Cancelled"

    manifest = models.ForeignKey(
        FreightManifest,
        on_delete=models.PROTECT,
        related_name="containers",
    )

    wagon = models.ForeignKey(
        Wagon,
        on_delete=models.PROTECT,
        related_name="containers",
        null=True,
        blank=True,
    )

    container_number = models.CharField(
        max_length=20,
        unique=True,
    )

    seal_number = models.CharField(
        max_length=50,
        blank=True,
    )

    size_type = models.CharField(
        max_length=10,
        choices=SizeType.choices,
        default=SizeType.TWENTY_FT,
    )

    container_type = models.CharField(
        max_length=20,
        choices=ContainerType.choices,
        default=ContainerType.GENERAL,
    )

    cargo_description = models.TextField()

    gross_weight_tons = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        validators=[MinValueValidator(0.001)],
    )

    declared_value = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    origin_country = models.CharField(max_length=100)

    destination = models.CharField(max_length=150)

    yard_slot = models.ForeignKey(
        "yard.YardSlot",
        on_delete=models.PROTECT,
        related_name="containers",
        null=True,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.REGISTERED,
        db_index=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["container_number"]

    def clean(self):
        super().clean()

        if (
            self.wagon_id
            and self.manifest_id
            and self.wagon.manifest_id != self.manifest_id
        ):
            raise ValidationError({
                "wagon": (
                    "The selected wagon must belong "
                    "to the same freight manifest."
                )
            })

    def __str__(self):
        return self.container_number
