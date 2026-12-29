from io import StringIO
from django.core import mail
from django.core.management import call_command
from django.test import TestCase


from sdg.accounts.tests.factories import UserFactory, RoleFactory
from sdg.core.constants import TaalChoices
from .constants import FUTURE_DATE
from .factories.localized import LocalizedProductFactory
from .factories.product import (
    BrokenLinksFactory,
    GeneriekProductFactory,
    ProductVersieFactory,
    SpecifiekProductFactory,
)
from sdg.core.tests.factories.catalogus import ProductenCatalogusFactory
from sdg.organisaties.tests.factories.overheid import LokaleOverheidFactory


class TestBrokenLinksReportCommandTestCase(TestCase):
    def call_command(self, command_name, *args, **kwargs):
        out = StringIO()
        call_command(
            command_name,
            *args,
            stdout=out,
            stderr=StringIO(),
            **kwargs,
        )
        return out.getvalue()

    def test_send_broken_mail(self):
        lokale_overheid = LokaleOverheidFactory.create()
        user = UserFactory.create()
        RoleFactory.create(
            user=user,
            lokale_overheid=lokale_overheid,
            is_beheerder=True,
            is_redacteur=True,
            is_raadpleger=True,
            ontvangt_mail=True,
        )

        catalogus = ProductenCatalogusFactory.create(lokale_overheid=lokale_overheid)
        generiek_product = GeneriekProductFactory.create()
        product = SpecifiekProductFactory.create(
            referentie_product=None,
            generiek_product=generiek_product,
            catalogus=catalogus,
        )
        product_versie = ProductVersieFactory.create(
            product=product,
            publicatie_datum=FUTURE_DATE,
            versie=1,
        )
        LocalizedProductFactory.create(
            taal=TaalChoices.nl,
            product_versie=product_versie,
            specifieke_tekst="Dummy text with a <a href='https://example.com/specifieke_tekst'>valid url</a>.",
            verwijzing_links=[],
            decentrale_procedure_label="",
            decentrale_procedure_link="",
        )
        BrokenLinksFactory.create(
            product=product,
            occurring_field=f"specifieke_tekst ({TaalChoices.nl})",
            url="https://example.com/specifieke_tekst",
            url_label="valid url",
            error_count=3,
        )

        self.call_command("send_monthly_broken_links_report")

        self.assertEqual(len(mail.outbox), 1)
        sent_email = mail.outbox[0]
        self.assertIn("https://example.com/specifieke_tekst", sent_email.body)

    def test_do_not_send_broken_mail_when_count_too_low(self):
        lokale_overheid = LokaleOverheidFactory.create()
        user = UserFactory.create()
        RoleFactory.create(
            user=user,
            lokale_overheid=lokale_overheid,
            is_beheerder=True,
            is_redacteur=True,
            is_raadpleger=True,
            ontvangt_mail=True,
        )

        catalogus = ProductenCatalogusFactory.create(lokale_overheid=lokale_overheid)
        generiek_product = GeneriekProductFactory.create()
        product = SpecifiekProductFactory.create(
            referentie_product=None,
            generiek_product=generiek_product,
            catalogus=catalogus,
        )
        product_versie = ProductVersieFactory.create(
            product=product,
            publicatie_datum=FUTURE_DATE,
            versie=1,
        )
        LocalizedProductFactory.create(
            taal=TaalChoices.nl,
            product_versie=product_versie,
            specifieke_tekst="Dummy text with a <a href='https://example.com/specifieke_tekst'>valid url</a>.",
            verwijzing_links=[],
            decentrale_procedure_label="",
            decentrale_procedure_link="",
        )
        BrokenLinksFactory.create(
            product=product,
            occurring_field=f"specifieke_tekst ({TaalChoices.nl})",
            url="https://example.com/specifieke_tekst",
            url_label="valid url",
            error_count=2,
        )

        self.call_command("send_monthly_broken_links_report")

        self.assertEqual(len(mail.outbox), 0)

    def test_do_not_send_broken_mail_when_if_link_is_marked_as_ignore(self):
        lokale_overheid = LokaleOverheidFactory.create()
        user = UserFactory.create()
        RoleFactory.create(
            user=user,
            lokale_overheid=lokale_overheid,
            is_beheerder=True,
            is_redacteur=True,
            is_raadpleger=True,
            ontvangt_mail=True,
        )

        catalogus = ProductenCatalogusFactory.create(lokale_overheid=lokale_overheid)
        generiek_product = GeneriekProductFactory.create()
        product = SpecifiekProductFactory.create(
            referentie_product=None,
            generiek_product=generiek_product,
            catalogus=catalogus,
        )
        product_versie = ProductVersieFactory.create(
            product=product,
            publicatie_datum=FUTURE_DATE,
            versie=1,
        )
        LocalizedProductFactory.create(
            taal=TaalChoices.nl,
            product_versie=product_versie,
            specifieke_tekst="Dummy text with a <a href='https://example.com/specifieke_tekst'>valid url</a>.",
            verwijzing_links=[],
            decentrale_procedure_label="",
            decentrale_procedure_link="",
        )
        BrokenLinksFactory.create(
            product=product,
            occurring_field=f"specifieke_tekst ({TaalChoices.nl})",
            url="https://example.com/specifieke_tekst",
            url_label="valid url",
            error_count=99,
            ignore=True,
        )

        self.call_command("send_monthly_broken_links_report")

        self.assertEqual(len(mail.outbox), 0)
