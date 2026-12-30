
from django.contrib import admin

from .models import Yard, YardZone, YardSlot


class YardZoneInline(admin.TabularInline):
    model = YardZone
    extra = 1


class YardSlotInline(admin.TabularInline):
    model = YardSlot
    extra = 1


@admin.register(Yard)
class YardAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
        "location",
        "is_active",
        "created_at",
    )

    list_filter = ("is_active",)

    search_fields = ("name", "code", "location")

    inlines = [YardZoneInline]


@admin.register(YardZone)
class YardZoneAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
        "yard",
        "zone_type",
        "is_active",
    )

    list_filter = ("zone_type", "is_active", "yard")

    search_fields = ("name", "code", "yard__name")

    inlines = [YardSlotInline]


@admin.register(YardSlot)
class YardSlotAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "zone",
        "capacity",
        "status",
        "is_active",
    )

    list_filter = ("status", "is_active", "zone__yard")

    search_fields = (
        "code",
        "zone__name",
        "zone__yard__name",
    )
