"""Generate a small, tileable mottling texture for the warrior skin material."""
import math
import random
import struct
import zlib
from pathlib import Path

size = 128
rng = random.Random(37)
waves = []
for frequency, amplitude, count in ((2, 0.16, 5), (5, 0.12, 7), (15, 0.07, 8), (35, 0.035, 8)):
    for _ in range(count):
        x = rng.randint(-frequency, frequency)
        y = rng.randint(-frequency, frequency)
        waves.append((x, y, rng.random() * math.tau, amplitude / math.sqrt(count)))

rows = bytearray()
for y in range(size):
    rows.append(0)
    for x in range(size):
        value = sum(a * math.sin(math.tau * (u*x + v*y) / size + p) for u, v, p, a in waves)
        rows.append(round(max(0, min(1, 0.5 + value)) * 255))

def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)

path = Path(__file__).parent / "textures" / "warrior_skin_mottle.png"
path.parent.mkdir(exist_ok=True)
path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 0, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(bytes(rows))) + chunk(b"IEND", b""))
