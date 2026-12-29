from django.urls import path
from ..views.broken_links import BrokenLinksUpdateView


app_name = "broken_links"
urlpatterns = [
    path("", BrokenLinksUpdateView.as_view(), name="edit"),
]
