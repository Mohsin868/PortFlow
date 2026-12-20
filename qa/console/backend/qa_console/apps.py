from django.apps import AppConfig


class QaConsoleConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "qa.console.backend.qa_console"
    label = "qa_console"
    verbose_name = "PortFlow QA Console"