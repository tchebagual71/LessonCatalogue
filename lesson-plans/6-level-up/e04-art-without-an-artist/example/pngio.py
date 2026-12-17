"""Read and write PNG files with only the standard library.

Pixels are (r, g, b, a) tuples, each 0-255. An image is a list of rows.
Writing always produces 8-bit RGBA. Reading handles the common 8-bit and
16-bit, non-interlaced kinds, which covers what image tools normally save.
"""

import struct
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))


def write_png(path, rows):
    """Write rows of (r, g, b, a) tuples as an 8-bit RGBA PNG."""
    height = len(rows)
    width = len(rows[0])
    raw = bytearray()
    for row in rows:
        if len(row) != width:
            raise ValueError("every row must have the same width")
        raw.append(0)  # filter type 0: the row is stored as it is
        for pixel in row:
            raw.extend(pixel)
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    data = (
        PNG_SIGNATURE
        + _chunk(b"IHDR", header)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )
    with open(path, "wb") as handle:
        handle.write(data)


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _unfilter(data, height, stride, bpp):
    """Undo the PNG row filters. Returns one bytes object per row."""
    rows = []
    previous = bytearray(stride)
    position = 0
    for _ in range(height):
        kind = data[position]
        line = bytearray(data[position + 1 : position + 1 + stride])
        position += 1 + stride
        if kind == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif kind == 2:
            for i in range(stride):
                line[i] = (line[i] + previous[i]) & 255
        elif kind == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + (left + previous[i]) // 2) & 255
        elif kind == 4:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                upper_left = previous[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + _paeth(left, previous[i], upper_left)) & 255
        elif kind != 0:
            raise ValueError(f"unknown PNG filter type {kind}")
        rows.append(bytes(line))
        previous = line
    return rows


def read_png(path):
    """Read a PNG. Returns (width, height, rows of (r, g, b, a) tuples)."""
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path} is not a PNG file")

    position = 8
    header = None
    palette = None
    transparency = None
    compressed = bytearray()
    while position < len(data):
        (length,) = struct.unpack(">I", data[position : position + 4])
        kind = data[position + 4 : position + 8]
        body = data[position + 8 : position + 8 + length]
        position += 12 + length
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", body)
        elif kind == b"PLTE":
            palette = [tuple(body[i : i + 3]) for i in range(0, len(body), 3)]
        elif kind == b"tRNS":
            transparency = body
        elif kind == b"IDAT":
            compressed.extend(body)
        elif kind == b"IEND":
            break
    if header is None:
        raise ValueError(f"{path} has no PNG header")

    width, height, depth, colour_type, _, _, interlace = header
    if interlace != 0:
        raise ValueError("interlaced PNG files are not supported")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(colour_type)
    if channels is None:
        raise ValueError(f"unknown PNG colour type {colour_type}")
    if depth not in (8, 16) and colour_type != 3:
        raise ValueError(f"bit depth {depth} is not supported for this PNG kind")
    if colour_type == 3 and depth not in (1, 2, 4, 8):
        raise ValueError(f"bit depth {depth} is not valid for a palette PNG")

    bits_per_pixel = channels * depth
    stride = (width * bits_per_pixel + 7) // 8
    bpp = max(1, bits_per_pixel // 8)
    lines = _unfilter(zlib.decompress(bytes(compressed)), height, stride, bpp)

    rows = []
    for line in lines:
        row = []
        if colour_type == 3:
            for x in range(width):
                if depth == 8:
                    index = line[x]
                else:
                    bit = x * depth
                    shift = 8 - depth - (bit % 8)
                    index = (line[bit // 8] >> shift) & ((1 << depth) - 1)
                r, g, b = palette[index]
                alpha = 255
                if transparency is not None and index < len(transparency):
                    alpha = transparency[index]
                row.append((r, g, b, alpha))
        else:
            step = depth // 8  # 16-bit samples: keep the high byte
            for x in range(width):
                samples = [line[(x * channels + c) * step] for c in range(channels)]
                if colour_type == 0:
                    row.append((samples[0], samples[0], samples[0], 255))
                elif colour_type == 2:
                    row.append((samples[0], samples[1], samples[2], 255))
                elif colour_type == 4:
                    row.append((samples[0], samples[0], samples[0], samples[1]))
                else:
                    row.append(tuple(samples))
        rows.append(row)
    return width, height, rows
