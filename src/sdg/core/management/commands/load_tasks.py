from django.core.management.commands import loaddata
from django.utils import timezone

from django_celery_beat.models import PeriodicTask


class Command(loaddata.Command):
    """
    Load periodic task fixtures without disturbing the run state of the tasks.

    The fixtures do not contain ``last_run_at`` and ``total_run_count``, so a plain
    ``loaddata`` resets them. Celery beat treats a task without ``last_run_at`` as
    last run at its ``date_changed``, which comes from the fixture and lies in the
    past, so the task runs immediately. Here the run state is taken from the
    database before each task is saved, and a task that never ran starts from now.
    """

    help = (
        "Load periodic task fixtures, keeping last_run_at and total_run_count of "
        "existing tasks."
    )

    def save_obj(self, obj):
        if isinstance(obj.object, PeriodicTask):
            self.keep_run_state(obj.object)
        return super().save_obj(obj)

    def keep_run_state(self, task: PeriodicTask):
        current = (
            PeriodicTask.objects.using(self.using)
            .filter(pk=task.pk)
            .values("last_run_at", "total_run_count")
            .first()
        )
        if current:
            task.last_run_at = current["last_run_at"]
            task.total_run_count = current["total_run_count"]

        if task.last_run_at is None:
            task.last_run_at = timezone.now()
