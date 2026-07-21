"""
Attachment analysis: detect executables, ZIPs, macro-enabled Office files.
"""
from __future__ import annotations
from schemas import AttachmentResult

EXECUTABLE_EXTS = {".exe", ".bat", ".cmd", ".com", ".scr", ".pif", ".vbs",
                   ".js", ".jar", ".ps1", ".sh", ".msi", ".dll", ".hta"}
MACRO_EXTS = {".xlsm", ".xlsb", ".docm", ".dotm", ".pptm", ".potm", ".xltm"}
ZIP_EXTS = {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".iso", ".img"}


def analyze_attachment(filename: str) -> AttachmentResult:
    import os
    ext = os.path.splitext(filename)[1].lower()
    is_exec = ext in EXECUTABLE_EXTS
    is_zip = ext in ZIP_EXTS
    is_macro = ext in MACRO_EXTS

    if is_exec:
        risk = "critical"
    elif is_macro:
        risk = "high"
    elif is_zip:
        risk = "medium"
    else:
        risk = "low"

    return AttachmentResult(
        filename=filename,
        extension=ext,
        is_executable=is_exec,
        is_zip=is_zip,
        is_macro_enabled=is_macro,
        risk=risk,
    )


def analyze_attachments(attachments: list[dict]) -> list[AttachmentResult]:
    return [analyze_attachment(a["filename"]) for a in attachments]
