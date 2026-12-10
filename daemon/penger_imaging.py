#!/usr/bin/env python3
"""Image work for photos from the phone, run as a short-lived process so the service never holds a
decoded photo (or an image library) in its memory.

  penger_imaging.py png <in> <out> [max_bytes]   convert to PNG, scaled down until it fits max_bytes

Exit status 0 on success, 1 on failure. Paths come from the service only, never from the phone.
"""
import sys

PNG_LIMIT = 10 << 20


def to_png(source, target, max_bytes=PNG_LIMIT):
    """Any image GdkPixbuf reads -> PNG under max_bytes (big photos make big PNGs, so shrink until it fits)."""
    import gi
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf
    pixbuf = GdkPixbuf.Pixbuf.new_from_file(source)
    pixbuf = pixbuf.apply_embedded_orientation() or pixbuf  # phones store photos sideways plus a rotate tag
    width, height = pixbuf.get_width(), pixbuf.get_height()
    scale = min(1.0, 4096 / max(width, height))
    while True:
        scaled = pixbuf if scale >= 1.0 else pixbuf.scale_simple(
            max(1, int(width * scale)), max(1, int(height * scale)), GdkPixbuf.InterpType.BILINEAR)
        ok, data = scaled.save_to_bufferv("png", [], [])
        if ok and (len(data) <= max_bytes or scale < 0.1):
            break
        scale *= 0.7
    if len(data) > max_bytes:
        return False
    with open(target, "wb") as out:
        out.write(data)
    return True


def main(argv):
    try:
        if len(argv) >= 3 and argv[0] == "png":
            return 0 if to_png(argv[1], argv[2], int(argv[3]) if len(argv) > 3 else PNG_LIMIT) else 1
    except Exception as e:  # unreadable image, missing library: the caller reports it
        print(f"imaging failed: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    print(__doc__, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
