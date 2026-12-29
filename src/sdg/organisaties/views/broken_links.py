from django.contrib import messages
from django.contrib.auth import get_user_model
from django.utils.translation import gettext as _
from django.views.generic import UpdateView
from collections import defaultdict
from django.urls import reverse_lazy
from sdg.conf.utils import org_type_cfg
from django.db.models import F
from sdg.accounts.mixins import OverheidMixin
from sdg.accounts.models import Role
from sdg.organisaties.forms import BrokenLinkFormFormSet
from sdg.organisaties.models import LokaleOverheid
from sdg.producten.models import BrokenLinks

User = get_user_model()


class BrokenLinksUpdateView(OverheidMixin, UpdateView):
    template_name = "organisaties/broken_links/update.html"
    form_class = BrokenLinkFormFormSet
    model = LokaleOverheid
    required_roles = [Role.choices.MANAGER]

    def get_lokale_overheid(self):
        self.object = self.get_object()
        return self.object

    def get_broken_links(self):
        return (
            BrokenLinks.objects.select_related(
                "product",
                "product__catalogus",
            )
            .filter(
                product__catalogus__lokale_overheid=self.object,
                error_count__gte=3,
            )
            .annotate(product_name=F("product__generiek_product__upn__upn_label"))
            .order_by("product", "error_count")
        )

    def get_success_url(self):
        return reverse_lazy(
            "organisaties:broken_links:edit", kwargs={"pk": self._lokale_overheid.pk}
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()

        del kwargs["instance"]
        kwargs["queryset"] = self.get_broken_links()

        return kwargs

    def get_context_data(self, **kwargs):
        context_data = super().get_context_data(**kwargs)

        product_forms = defaultdict(list)

        for form in context_data["form"]:
            product = form.instance.product_name
            product_forms[product].append(form)

        context_data["formset"] = dict(product_forms)

        return context_data

    def form_valid(self, form):
        organisatie = self.object

        response = super().form_valid(form)
        cfg = org_type_cfg()

        messages.success(
            self.request,
            _(
                "De link rapportage van {org_type_name} {organisatie} zijn succesvol gewijzigd."
            ).format(
                org_type_name=cfg.name,
                organisatie=organisatie,
            ),
        )
        return response
