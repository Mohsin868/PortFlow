from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        ADMINISTRATOR = "administrator", "Administrator"
        FREIGHT_OPERATOR = "freight_operator", "Freight Operator"
        IMPORTER = "importer", "Importer"
        CLEARING_AGENT = "clearing_agent", "Clearing Agent"
        CUSTOMS_INSPECTOR = "customs_inspector", "Customs Inspector"
        CUSTOMS_SUPERVISOR = "customs_supervisor", "Customs Supervisor"
        WAREHOUSE_MANAGER = "warehouse_manager", "Warehouse Manager"
        FINANCIAL_OFFICER = "financial_officer", "Financial Officer"
        SECURITY_OFFICER = "security_officer", "Security Officer"
        YARD_OPERATOR = "yard_operator", "Yard Operator"

    role = models.CharField(
        max_length=30,
        choices=Role.choices,
        default=Role.IMPORTER,
        db_index=True,
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
