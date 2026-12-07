from utilities.choices import ChoiceSet


class SyncStatusChoices(ChoiceSet):
    NEVER = "never"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"

    CHOICES = (
        (NEVER, "Never synchronized", "secondary"),
        (RUNNING, "Synchronizing", "info"),
        (SUCCESS, "Succeeded", "success"),
        (FAILED, "Failed", "danger"),
    )
