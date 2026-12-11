"""Mux still lossy WebP frames into one looping animated WebP (stdlib only).

    python3 scripts/turntable/mux_webp.py <frames_dir> <out.webp> [frame_ms]

Each input must be a simple lossy WebP ('VP8 ' chunk), as produced by
canvas.toBlob(..., 'image/webp') for an opaque canvas.
"""
import glob, os, struct, sys


def u24(n):
    return struct.pack("<I", n)[:3]


def chunk(tag, data):
    out = tag + struct.pack("<I", len(data)) + data
    return out + (b"\0" if len(data) % 2 else b"")


def vp8_of(path):
    b = open(path, "rb").read()
    assert b[:4] == b"RIFF" and b[8:12] == b"WEBP", path
    i, found = 12, {}
    while i < len(b):
        tag, size = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        found[tag] = b[i + 8:i + 8 + size]
        i += 8 + size + (size & 1)
    if b"VP8 " not in found:
        raise SystemExit(f"{path}: expected lossy VP8 frame, got {list(found)}")
    data = found[b"VP8 "]
    # VP8 key-frame header: 3-byte tag, start code 9d 01 2a, then 14-bit w/h
    assert data[3:6] == b"\x9d\x01\x2a", path
    w = struct.unpack("<H", data[6:8])[0] & 0x3FFF
    h = struct.unpack("<H", data[8:10])[0] & 0x3FFF
    return data, w, h


def mux(frames, out, ms):
    parts, W, H = [], 0, 0
    for p in frames:
        data, w, h = vp8_of(p)
        W, H = max(W, w), max(H, h)
        anmf = u24(0) + u24(0) + u24(w - 1) + u24(h - 1) + u24(ms) + bytes([0b10])  # no blend, no dispose
        parts.append(chunk(b"ANMF", anmf + chunk(b"VP8 ", data)))
    vp8x = chunk(b"VP8X", bytes([0b10, 0, 0, 0]) + u24(W - 1) + u24(H - 1))   # animation flag
    anim = chunk(b"ANIM", bytes([0x0b, 0x0b, 0x0d, 0xff]) + struct.pack("<H", 0))  # bg BGRA, loop forever
    body = b"WEBP" + vp8x + anim + b"".join(parts)
    with open(out, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", len(body)) + body)
    return W, H, len(frames), os.path.getsize(out)


if __name__ == "__main__":
    frames = sorted(glob.glob(os.path.join(sys.argv[1], "frame_*.webp")))
    if not frames:
        raise SystemExit("no frames")
    ms = int(sys.argv[3]) if len(sys.argv) > 3 else 70
    W, H, n, size = mux(frames, sys.argv[2], ms)
    print(f"{n} frames {W}x{H} @ {ms}ms -> {size/1e6:.2f} MB")
