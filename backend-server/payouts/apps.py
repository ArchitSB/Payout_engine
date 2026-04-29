from django.apps import AppConfig


class PayoutsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "payouts"

    def ready(self) -> None:
        # Ensure task module import so Celery always registers app tasks.
        import payouts.tasks  # noqa: F401
