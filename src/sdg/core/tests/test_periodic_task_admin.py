import datetime
from django.urls import reverse

from django_webtest import WebTest
from maykin_2fa.test import disable_admin_mfa

from sdg.accounts.tests.factories import SuperUserFactory

from django_celery_beat.models import PeriodicTask, IntervalSchedule


@disable_admin_mfa()
class TestPeriodicTasksAction(WebTest):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.user = SuperUserFactory.create()

    def test_disabling_task_does_not_remove_last_run_at_value(self):
        interval = IntervalSchedule.objects.first()
        task = PeriodicTask.objects.create(
            name="test_task_2",
            task="none_existing_task",
            interval=interval,
            enabled=True,
            last_run_at=datetime.datetime(2026, 2, 2, 12, 30, 0),
        )

        response = self.app.get(
            reverse("admin:django_celery_beat_periodictask_changelist"),
            user=self.user,
        )

        form = response.forms["changelist-form"]
        form["action"] = "disable_tasks"
        form["_selected_action"] = [task.id]
        form.submit()

        task.refresh_from_db()

        self.assertFalse(task.enabled)
        self.assertEqual(datetime.datetime(2026, 2, 2, 12, 30, 0), task.last_run_at)
