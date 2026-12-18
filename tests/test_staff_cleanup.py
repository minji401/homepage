import importlib
from io import BytesIO

from django.apps import apps
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from cms.models import WaitlistEntry, ensure_usage_stats
from cms.uploads import FORM_EXTS, upload_error


class WaitlistSampleTests(TestCase):
    def test_usage_stats_no_longer_seeds_sample_names(self):
        WaitlistEntry.objects.all().delete()
        ensure_usage_stats()
        self.assertFalse(WaitlistEntry.objects.exists())

    def test_migration_removes_only_exact_sample_rows(self):
        WaitlistEntry.objects.create(name="김순자", service_type="입소시설", queue_no=3)
        WaitlistEntry.objects.create(name="김순자", service_type="입소시설", queue_no=4)
        module = importlib.import_module("cms.migrations.0011_remove_sample_waitlist")
        module.remove_samples(apps, None)
        self.assertEqual(list(WaitlistEntry.objects.values_list("queue_no", flat=True)), [4])


class FormUploadTests(TestCase):
    def test_hwp_and_pdf_forms_allowed(self):
        hwp = SimpleUploadedFile("신청서.hwp", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"0" * 32)
        pdf = SimpleUploadedFile("form.pdf", b"%PDF-1.4 test")
        self.assertEqual(upload_error(hwp, FORM_EXTS), "")
        self.assertEqual(upload_error(pdf, FORM_EXTS), "")

    def test_fake_hwp_rejected(self):
        fake = SimpleUploadedFile("evil.hwp", b"<script>alert(1)</script>")
        self.assertNotEqual(upload_error(fake, FORM_EXTS), "")
