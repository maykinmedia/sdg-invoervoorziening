from django.urls import reverse
from django.utils.translation import gettext as _
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django_webtest import WebTest
from maykin_2fa.test import disable_admin_mfa as disable_mfa

from sdg.accounts.tests.factories import RoleFactory, UserFactory
from sdg.conf.utils import org_type_cfg
from sdg.core.tests.factories.catalogus import ProductenCatalogusFactory
from sdg.producten.tests.factories.product import (
    GeneriekProductFactory,
    SpecifiekProductFactory,
    BrokenLinksFactory,
)

from .factories.overheid import (
    LokaleOverheidFactory,
    BevoegdeOrganisatieFactory,
)


@disable_mfa()
class BrokenLinksTests(WebTest):
    def setUp(self):
        super().setUp()
        self.lokale_overheid = LokaleOverheidFactory.create()
        self.user = UserFactory.create()
        RoleFactory.create(
            user=self.user,
            lokale_overheid=self.lokale_overheid,
            is_beheerder=True,
            is_redacteur=True,
            is_raadpleger=True,
        )

        self.catalogus = ProductenCatalogusFactory.create(
            lokale_overheid=self.lokale_overheid
        )

        self.app.set_user(self.user)

        org_type_cfg.cache_clear()

    def test_user_not_manager(self):
        user = UserFactory.create()
        RoleFactory.create(
            user=user,
            lokale_overheid=self.lokale_overheid,
            is_beheerder=False,
            is_redacteur=True,
            is_raadpleger=True,
        )
        self.app.set_user(user)

        response = self.app.get(
            reverse(
                "organisaties:broken_links:edit",
                kwargs={"pk": self.lokale_overheid.pk},
            ),
            expect_errors=True,
        )

        self.assertEqual(response.status_code, 403)

    def test_user_not_part_of_correct_org(self):
        lokale_overheid = LokaleOverheidFactory.create()

        response = self.app.get(
            reverse(
                "organisaties:broken_links:edit",
                kwargs={"pk": lokale_overheid.pk},
            ),
            expect_errors=True,
        )

        self.assertEqual(response.status_code, 403)

    def test_user_not_logged_in(self):
        self.app.set_user(None)

        url = reverse(
            "organisaties:broken_links:edit",
            kwargs={"pk": self.lokale_overheid.pk},
        )

        response = self.app.get(url, expect_errors=True)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("two_factor:login") + "?next=" + url)

    def test_user_may_mark_link_as_ignore(self):
        generiek_product = GeneriekProductFactory.create()
        product = SpecifiekProductFactory.create(
            referentie_product=None,
            generiek_product=generiek_product,
            catalogus=self.catalogus,
        )
        wrong_product = BrokenLinksFactory.create(
            product=SpecifiekProductFactory.create(
                catalogus=ProductenCatalogusFactory.create(
                    lokale_overheid=LokaleOverheidFactory.create(),
                ),
            ),
            url_label="valid url",
            error_count=99,
            ignore=False,
        )
        count_too_low = BrokenLinksFactory.create(
            product=product,
            url_label="valid url",
            error_count=2,
            ignore=False,
        )
        broken_link = BrokenLinksFactory.create(
            product=product,
            url_label="valid url",
            error_count=99,
            ignore=False,
        )

        response = self.app.get(
            reverse(
                "organisaties:broken_links:edit",
                kwargs={"pk": self.lokale_overheid.pk},
            )
        )

        form = response.forms["broken-links"]
        form["form-0-ignore"].checked = True
        self.assertFalse(hasattr(form, "form-1-ignore"))
        self.assertFalse(hasattr(form, "form-2-ignore"))

        response = form.submit().follow()

        cfg = org_type_cfg()

        broken_link.refresh_from_db()
        self.assertTrue(broken_link.ignore)
        self.assertFalse(wrong_product.ignore)
        self.assertFalse(count_too_low.ignore)

        self.assertContains(
            response,
            _(
                "De link rapportage van {org_type_name} {organisatie} zijn succesvol gewijzigd."
            ).format(
                org_type_name=cfg.name, organisatie=self.lokale_overheid.organisatie
            ),
        )

    def test_queries_does_not_ramp_up(self):
        bevoegde_organisatie = BevoegdeOrganisatieFactory.create(
            naam="test_filter_catalogus",
            lokale_overheid=self.catalogus.lokale_overheid,
            organisatie=None,
        )

        for i in range(50):
            generiek_product = GeneriekProductFactory.create()
            product = SpecifiekProductFactory.create(
                referentie_product=None,
                generiek_product=generiek_product,
                bevoegde_organisatie=bevoegde_organisatie,
                catalogus=self.catalogus,
            )
            BrokenLinksFactory.create(
                product=product,
                error_count=99,
                ignore=False,
            )

        with CaptureQueriesContext(connection) as context:
            self.app.get(
                reverse(
                    "organisaties:broken_links:edit",
                    kwargs={"pk": self.lokale_overheid.pk},
                )
            )

        # check that there is no N+1 occurring
        self.assertLess(len(context), 50)
