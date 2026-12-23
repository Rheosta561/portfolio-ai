"""Parse one attachment per short-lived, resource-limited process."""

import asyncio
import base64
import io
import json
import sys
import zipfile
from pathlib import Path


def parse(ext, data):
    if ext in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif"}:
        from PIL import Image, ImageOps

        with Image.open(
            io.BytesIO(data), formats=["JPEG", "PNG", "WEBP", "GIF", "AVIF"]
        ) as image:
            if image.width * image.height > 16_000_000:
                raise ValueError
            image.thumbnail((1400, 1400))
            buf = io.BytesIO()
            ImageOps.exif_transpose(image).convert("RGB").save(buf, "JPEG", quality=82)
            return {
                "image": "data:image/jpeg;base64,"
                + base64.b64encode(buf.getvalue()).decode()
            }
    if ext == ".pdf" and data.startswith(b"%PDF-"):
        from pypdf import PdfReader

        pdf = PdfReader(io.BytesIO(data))
        if pdf.is_encrypted or len(pdf.pages) > 30:
            raise ValueError
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    elif ext == ".docx":
        from docx import Document

        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if (
                len(z.infolist()) > 500
                or sum(i.file_size for i in z.infolist()) > 20_000_000
            ):
                raise ValueError
        doc = Document(io.BytesIO(data))
        text = "\n".join(
            [p.text for p in doc.paragraphs]
            + [c.text for table in doc.tables for row in table.rows for c in row.cells]
        )
    elif ext in {".txt", ".md", ".csv", ".json"}:
        text = data.decode("utf-8-sig")
    else:
        raise ValueError
    if not text.strip() or "\x00" in text or len(text) > 40000:
        raise ValueError
    return {"text": text}


async def attachments(files):
    result = []
    total = 0
    for file in files:
        data = await file.read(5 * 1024**2 + 1)
        total += len(data)
        if not data or len(data) > 5 * 1024**2 or total > 10 * 1024**2:
            raise ValueError
        process = await asyncio.create_subprocess_exec(
            sys.executable,
            "-I",
            __file__,
            Path(file.filename or "").suffix.lower(),
            stdin=-1,
            stdout=-1,
            stderr=asyncio.subprocess.DEVNULL,
            env={},
        )
        try:
            output, _ = await asyncio.wait_for(process.communicate(data), 8)
        finally:
            if process.returncode is None:
                process.kill()
                await process.wait()
        if process.returncode:
            raise ValueError
        result.append(json.loads(output))
    if sum(len(r.get("text", "")) for r in result) > 40000:
        raise ValueError
    return result


if __name__ == "__main__":
    import resource

    resource.setrlimit(resource.RLIMIT_CPU, (6, 7))
    if sys.platform == "linux":
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024**2, 512 * 1024**2))
    print(json.dumps(parse(sys.argv[1], sys.stdin.buffer.read())))
