from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext_lazy

from django_celery_beat.models import PeriodicTask, PeriodicTasks
from django_celery_beat.admin import PeriodicTaskAdmin


admin.site.unregister(PeriodicTask)


@admin.register(PeriodicTask)
class CustomPeriodicTaskAdmin(PeriodicTaskAdmin):
    @admin.action(description=_("Disable selected tasks"))
    def disable_tasks(self, request, queryset):
        """
        copied the admin code 1-1 except for resetting the last_run_at
        in the queryset.update(...) on the first line
        """

        rows_updated = queryset.update(enabled=False)
        PeriodicTasks.update_changed()
        self.message_user(
            request,
            ngettext_lazy(
                "{0} task was successfully disabled",
                "{0} tasks were successfully disabled",
                rows_updated,
            ).format(rows_updated),
        )
