"""Extract only mongod.exe from MongoDB's official Windows archive using byte ranges."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen, Request
from time import sleep
import io
import os
import struct
import tempfile
import zipfile
import zlib

URL = "https://fastdl.mongodb.org/windows/mongodb-windows-x86_64-8.0.12.zip"
RUNTIME = Path(__file__).resolve().parents[1] / ".runtime"

def part(start, end):
    for attempt in range(4):
        try:
            request = Request(URL, headers={"Range": f"bytes={start}-{end}"})
            with urlopen(request, timeout=45) as response:
                if response.status != 206:
                    raise RuntimeError("Archive server must support range requests")
                data = response.read()
                if len(data) != end - start + 1:
                    raise ValueError("Incomplete archive range")
                return data
        except (OSError, ValueError):
            if attempt == 3:
                raise
            sleep(2 ** attempt)

def install():
    RUNTIME.mkdir(exist_ok=True)
    with urlopen(Request(URL,method="HEAD"),timeout=30) as response:
        size = int(response.headers["Content-Length"])
    # Supply the central directory to ZipFile using a sparse temporary file.
    with tempfile.TemporaryFile() as directory:
        directory.seek(size - 65536)
        directory.write(part(size - 65536, size - 1))
        with zipfile.ZipFile(directory) as archive:
            entry = next(i for i in archive.infolist() if i.filename.endswith("/bin/mongod.exe"))
    offset = entry.header_offset
    header = part(offset, offset+29)
    name_len, extra_len = struct.unpack_from("<HH", header, 26)
    start = offset + 30 + name_len + extra_len
    chunk = 2 * 1024**2
    ranges = [(i, min(i+chunk, start+entry.compress_size)-1) for i in range(start,start+entry.compress_size,chunk)]
    with ThreadPoolExecutor(max_workers=6) as pool:
        compressed = b"".join(pool.map(lambda r:part(*r),ranges))
    data = zlib.decompress(compressed,-15)
    if len(data)!=entry.file_size or zlib.crc32(data)!=entry.CRC:
        raise ValueError("Corrupt MongoDB executable")
    staged = RUNTIME/"mongod.staged.exe"
    staged.write_bytes(data)
    os.replace(staged,RUNTIME/"mongod.exe")
    print("MongoDB Community Server installed in project runtime.")

if __name__=="__main__" and not (RUNTIME/"mongod.exe").exists():
    install()
