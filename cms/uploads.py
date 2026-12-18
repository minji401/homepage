from pathlib import Path

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
BLOCKED_UPLOAD_EXTS = {
    ".exe", ".sh", ".bat", ".cmd", ".com", ".msi", ".php", ".py", ".js",
    ".html", ".htm", ".svg", ".jsp", ".asp", ".aspx", ".cgi", ".dll", ".so", ".ps1",
}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
FILE_EXTS = IMAGE_EXTS | {".pdf"}
# 이용신청서 같은 내려받는 서식
FORM_EXTS = {".pdf", ".hwp", ".hwpx", ".doc", ".docx"}
STAFF_SHEET_EXTS = {".xlsx", ".csv"}

SAFE_MIME_BY_EXT = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf",
    ".hwp": "application/x-hwp",
    ".hwpx": "application/haansofthwpx",
    ".doc": "application/msword",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def safe_mime_for_name(name):
    suffix = Path(name or "").suffix.lower()
    return SAFE_MIME_BY_EXT.get(suffix, "application/octet-stream")


def _read_magic(upload):
    try:
        pos = upload.tell()
    except Exception:
        pos = None
    try:
        if hasattr(upload, "seek"):
            upload.seek(0)
        head = upload.read(16) or b""
    except Exception:
        head = b""
    finally:
        try:
            if pos is not None and hasattr(upload, "seek"):
                upload.seek(pos)
            elif hasattr(upload, "seek"):
                upload.seek(0)
        except Exception:
            pass
    return head


def _magic_matches(suffix, head):
    if suffix in (".jpg", ".jpeg"):
        return head.startswith(b"\xff\xd8\xff")
    if suffix == ".png":
        return head.startswith(b"\x89PNG\r\n\x1a\n")
    if suffix == ".webp":
        return len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    if suffix == ".pdf":
        return head.startswith(b"%PDF-")
    if suffix in (".xlsx", ".docx", ".hwpx"):
        return head.startswith(b"PK\x03\x04")
    if suffix in (".hwp", ".doc"):
        return head.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1")
    if suffix == ".csv":
        return bool(head) and b"\x00" not in head
    return True


def upload_error(upload, allowed=None):
    if upload is None:
        return "파일을 선택해 주세요."
    suffix = Path(getattr(upload, "name", "") or "").suffix.lower()
    if suffix in BLOCKED_UPLOAD_EXTS or suffix.startswith(".php"):
        return "실행 가능한 파일은 올릴 수 없습니다."
    allowed = allowed or IMAGE_EXTS
    if suffix not in allowed:
        return "허용되지 않은 파일 형식입니다."
    size = int(getattr(upload, "size", 0) or 0)
    if size <= 0 or size > MAX_UPLOAD_BYTES:
        return "파일은 10MB 이하만 올릴 수 있습니다."
    head = _read_magic(upload)
    if not _magic_matches(suffix, head):
        return "파일 내용과 확장자가 일치하지 않습니다. 올바른 파일을 올려 주세요."
    return ""
