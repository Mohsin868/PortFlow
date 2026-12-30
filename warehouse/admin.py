
from django.contrib import admin

from .models import (
    StorageLocation,
    Warehouse,
    WarehouseReceipt,
    WarehouseZone,
)


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "location", "is_active")
    list_filter = ("is_active",)
    search_fields = ("code", "name", "location")


@admin.register(WarehouseZone)
class WarehouseZoneAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "warehouse", "is_active")
    list_filter = ("warehouse", "is_active")
    search_fields = ("code", "name", "warehouse__name")


@admin.register(StorageLocation)
class StorageLocationAdmin(admin.ModelAdmin):
    list_display = (
        "location_code",
        "zone",
        "capacity_tons",
        "status",
        "is_active",
    )
    list_filter = ("status", "is_active", "zone__warehouse")
    search_fields = ("location_code", "zone__code")


@admin.register(WarehouseReceipt)
class WarehouseReceiptAdmin(admin.ModelAdmin):
    list_display = (
        "container",
        "storage_location",
        "status",
        "received_by",
        "received_at",
    )
    list_filter = ("status", "received_at")
    search_fields = (
        "container__container_number",
        "storage_location__location_code",
    )
    readonly_fields = ("received_at", "updated_at")
