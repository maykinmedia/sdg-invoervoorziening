from datetime import datetime
from io import StringIO

from django.core.management import call_command
from django.db.models.signals import pre_save
from django.test import TestCase

from django_celery_beat.models import PeriodicTask
from freezegun import freeze_time

# "Standaardlijsten bijwerken", a crontab task from the periodic_tasks fixture.
TASK_PK = 2


def load_tasks():
    call_command("load_tasks", "periodic_tasks", verbosity=0, stdout=StringIO())


class LoadTasksTests(TestCase):
    # The periodic tasks are loaded in via the post_migrate signal in core/apps.py

    def test_keeps_last_run_at_and_total_run_count_of_existing_task(self):
        PeriodicTask.objects.filter(pk=TASK_PK).update(
            last_run_at=datetime(2026, 2, 1, 12, 30), total_run_count=5
        )

        load_tasks()

        task = PeriodicTask.objects.get(pk=TASK_PK)
        self.assertEqual(task.last_run_at, datetime(2026, 2, 1, 12, 30))
        self.assertEqual(task.total_run_count, 5)

    @freeze_time("2026-12-15T10:00:00")
    def test_sets_last_run_at_for_task_that_never_ran(self):
        PeriodicTask.objects.filter(pk=TASK_PK).update(last_run_at=None)

        load_tasks()

        task = PeriodicTask.objects.get(pk=TASK_PK)
        self.assertEqual(task.last_run_at, datetime(2026, 12, 15, 10, 0))

    @freeze_time("2026-12-15T10:00:00")
    def test_sets_last_run_at_for_new_task(self):
        PeriodicTask.objects.filter(pk=TASK_PK).delete()

        load_tasks()

        task = PeriodicTask.objects.get(pk=TASK_PK)
        self.assertEqual(task.last_run_at, datetime(2026, 12, 15, 10, 0))
        self.assertEqual(task.total_run_count, 0)

    def test_never_saves_a_task_without_last_run_at(self):
        """
        Celery beat reloads the schedule as soon as a PeriodicTask is saved. A task
        saved without last_run_at, even for a moment, is seen as overdue and runs
        right away.
        """
        PeriodicTask.objects.update(last_run_at=datetime(2026, 2, 1, 12, 30))
        saved_last_run_at_values = []

        def receiver(sender, instance, **kwargs):
            saved_last_run_at_values.append(instance.last_run_at)

        pre_save.connect(receiver, sender=PeriodicTask)
        self.addCleanup(pre_save.disconnect, receiver, sender=PeriodicTask)

        load_tasks()

        self.assertTrue(saved_last_run_at_values)
        self.assertNotIn(None, saved_last_run_at_values)

    def test_updates_fields_from_fixture(self):
        PeriodicTask.objects.filter(pk=TASK_PK).update(
            task="some.other.task", enabled=False
        )

        load_tasks()

        task = PeriodicTask.objects.get(pk=TASK_PK)
        self.assertEqual(task.task, "sdg.core.tasks.import_logius_data")
        self.assertTrue(task.enabled)
