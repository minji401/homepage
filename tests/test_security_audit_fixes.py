from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import RequestFactory, TestCase

from accounts.jwt_auth import read_token
from cms.context_processors import clear_public_cms_cache, public_cms
from cms.models import SiteContent, StoredUpload
from cms.pii import clean_text
from cms.uploads import safe_mime_for_name, upload_error
from cms.richtext import headline_from_text
from cms.views import serve_stored_upload


class SecurityAuditFixesTest(TestCase):
    def test_upload_magic_bytes_block_spoofed_html(self):
        fake_jpg = SimpleUploadedFile("xss.jpg", b"<html><script>alert(1)</script></html>", content_type="text/html")
        self.assertTrue(upload_error(fake_jpg))

        valid_png = SimpleUploadedFile(
            "ok.png",
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01",
            content_type="image/png",
        )
        self.assertEqual(upload_error(valid_png), "")

        fake_pdf = SimpleUploadedFile("fake.pdf", b"<svg onload=alert(1)>", content_type="application/pdf")
        self.assertTrue(upload_error(fake_pdf, allowed={".pdf"}))

        valid_pdf = SimpleUploadedFile("ok.pdf", b"%PDF-1.7\n%sample", content_type="application/pdf")
        self.assertEqual(upload_error(valid_pdf, allowed={".pdf"}), "")

    def test_serve_stored_upload_forces_safe_mime_and_filename_match(self):
        pdf = StoredUpload.objects.create(
            folder="posts",
            filename="123_doc.pdf",
            content_type="text/html",
            data=b"%PDF-1.7\nbody",
        )
        req = RequestFactory().get(f"/uploads/db/{pdf.id}/123_doc.pdf")
        res = serve_stored_upload(req, pdf.id, "123_doc.pdf")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res["Content-Type"], "application/pdf")
        self.assertEqual(res["X-Content-Type-Options"], "nosniff")
        self.assertIn("attachment;", res["Content-Disposition"])
        self.assertEqual(safe_mime_for_name("evil.html"), "application/octet-stream")

        # Filename mismatch must 404
        from django.http import Http404

        with self.assertRaises(Http404):
            serve_stored_upload(req, pdf.id, "wrong_name.pdf")

    def test_clean_text_and_headline_sanitize_block_xss(self):
        with self.assertRaises(ValueError):
            clean_text('<img src=x onerror="alert(1)">', 200)
        with self.assertRaises(ValueError):
            clean_text("javascript:alert(1)", 200)
        self.assertEqual(clean_text("정상 안내 문구입니다.", 200), "정상 안내 문구입니다.")

        cleaned = headline_from_text('따스한 손길\n<img src=x onerror=alert(1)>')
        self.assertTrue(cleaned.startswith("따스한 손길<br>"))
        self.assertNotIn("<img", cleaned)

    def test_jwt_read_token_handles_malformed_base64(self):
        self.assertIsNone(read_token("a.b.%%%invalid%%%"))
        self.assertIsNone(read_token("not-a-jwt"))

    def test_public_cms_maps_company_and_caches(self):
        clear_public_cms_cache()
        SiteContent.objects.update_or_create(key="center_name", defaults={"label": "시설명", "body": "영천 헤리움"})
        req = RequestFactory().get("/main.html")
        ctx = public_cms(req)
        self.assertEqual(ctx["info"]["company"], "영천 헤리움")
        clear_public_cms_cache()
