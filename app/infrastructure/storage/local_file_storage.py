import os
import aiofiles
from pathlib import Path

UPLOAD_DIR = Path("./uploads/")
UPLOAD_DIR.mkdir(exist_ok=True)

class LocalFileStorage:
    async def save(self, file_content: bytes, filename: str) -> str:
        safe_filename = Path(filename).name # sanitize file name
        file_path = UPLOAD_DIR / safe_filename
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(file_content)
        return str(file_path)
