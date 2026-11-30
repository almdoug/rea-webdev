"""PC SOFT "ZLW" compressor/decompressor (LZW variant used in WINDEV/WEBDEV PCS containers).

Reimplemented from CZLWCompresseur::_dwDecompression (wd260net4_64.dll, RVA 0x20670) and
CZLWCompresseur::_dwCompression (RVA 0x204d0); compress() reproduces the original byte for byte.

Block header (11 bytes):
    u8  method        0 = stored, 4 = ZLW (2 = other, unsupported)
    u32 comp_size     size of the compressed data (header excluded)
    u32 decomp_size
    u16 reserved      (0)
Bitstream: LSB-first codes, width starts at 9 and grows up to 16 bits.
    0       -> reset dictionary (width back to 9)
    1..256  -> literal byte (code - 1)
    257     -> end of stream
    258+    -> dictionary entries
"""
import struct

HEADER_SIZE = 11


class ZLWError(ValueError):
    pass


def block_sizes(buf, pos=0):
    method = buf[pos]
    if method == 0:
        (size,) = struct.unpack_from('<I', buf, pos + 1)
        return method, size + 5, size
    comp, decomp = struct.unpack_from('<II', buf, pos + 1)
    return method, comp + HEADER_SIZE, decomp


def decompress(buf, pos=0):
    """Decompress the block starting at buf[pos]; returns bytes."""
    method = buf[pos]
    if method == 0:
        (size,) = struct.unpack_from('<I', buf, pos + 1)
        return bytes(buf[pos + 5:pos + 5 + size])
    if method != 4:
        raise ZLWError(f'unsupported compression method {method}')
    comp, decomp = struct.unpack_from('<II', buf, pos + 1)
    end = pos + HEADER_SIZE + comp
    src = memoryview(buf)
    rd = pos + HEADER_SIZE
    bitbuf = 0
    bitcnt = 0
    width = 9
    out = bytearray()

    def read_code():
        nonlocal rd, bitbuf, bitcnt
        while bitcnt < width and rd < end:
            bitbuf |= src[rd] << bitcnt
            rd += 1
            bitcnt += 8
        if bitcnt < width and bitbuf == 0:
            return 0x101  # input exhausted
        code = bitbuf & ((1 << width) - 1)
        bitbuf >>= width
        bitcnt -= width
        return code

    # Dictionary entry = (prefix_code, last_byte, length)
    def reset():
        nonlocal width
        width = 9
        return [None] + [(0, c - 1, 1) for c in range(1, 257)] + [None], 0x102

    def expand(code):
        s = bytearray()
        while code:
            prefix, ch, _ = table[code]
            s.append(ch)
            if code <= 256:
                break
            code = prefix
        s.reverse()
        return s

    table, nxt = reset()
    while len(out) < decomp:
        code = read_code()
        if code == 0:
            table, nxt = reset()
            continue
        if code == 0x101:
            break
        if not 1 <= code <= 256:
            raise ZLWError(f'bad first code {code} at byte {rd}')
        out.append(code - 1)
        prev = code
        while len(out) < decomp:
            code = read_code()
            if code == 0:
                table, nxt = reset()
                break
            if code == 0x101:
                return bytes(out)
            if code < nxt:
                s = expand(code)
                kwkwk = False
            elif code == nxt:
                s = expand(prev)
                kwkwk = True
            else:
                raise ZLWError(f'bad code {code} (next {nxt}) at byte {rd}')
            out += s
            first = s[0]
            if nxt < 0x10000:
                table.append((prev, first, 0))
                nxt += 1
                if width < 16 and nxt >= (1 << width):
                    width += 1
            if kwkwk:
                out.append(first)
            prev = code
    return bytes(out[:decomp])


def _stored(data):
    return bytes([0]) + struct.pack('<I', len(data)) + bytes(data)


def compress(data):
    """Compress like CZLWCompresseur::_dwCompression; returns the whole block (header included).

    Faithful port, including its quirks: hashed dictionary with at most 10 probes on insert
    (overflow -> reset code 0), entry (code, 0x0F) added at end of input, and a reset heuristic
    when the dictionary is full based on the running compression ratio.
    """
    data = bytes(data)
    n = len(data)
    if n < 0x14:
        return _stored(data)

    out = bytearray(HEADER_SIZE)
    st = {'bitbuf': 0, 'bitcnt': 0, 'width': 9, 'bytes_in': 0.0, 'bytes_out': 0.0, 'best': 0.0}
    table = [0] * 0x20000       # hash slot -> code
    keys = [0] * 0x10000        # code -> (prefix << 16) | byte
    nxt = 0x102

    def emit(code):
        st['bitbuf'] |= (code << st['bitcnt']) & 0xffffffff
        st['bitcnt'] += st['width']
        while st['bitcnt'] > 7:
            out.append(st['bitbuf'] & 0xff)
            st['bitbuf'] >>= 8
            st['bitcnt'] -= 8
            st['bytes_out'] += 1.0

    def reset():
        nonlocal table, nxt
        table = [0] * 0x20000
        nxt = 0x102
        st['width'] = 9
        st['best'] = 0.0

    def first_slot(key):
        h = ((key >> 16) + ((key & 0xff) << 8)) & 0xffffffff
        return (2 * h + 1) & 0x1ffff

    def lookup(key):
        idx = first_slot(key)
        k = 0
        while True:
            slot = table[idx]
            if slot == 0:
                return 0
            if keys[slot] == key:
                return slot
            idx = ((idx + k + 0x3fb) & 0xffff) * 2
            k += 1

    def add(key):
        nonlocal nxt
        if nxt == 0x10000:
            gain = 1.0 - st['bytes_out'] / st['bytes_in']
            if gain > st['best']:
                st['best'] = gain
                return
            t = 1.0 - st['best']
            if 0.2 > t:
                t = 0.2
            t += gain
            if st['best'] > t:
                emit(0)
                reset()
            return
        idx = first_slot(key)
        k = 0
        while table[idx] != 0:
            idx = ((idx + k + 0x3fb) & 0xffff) * 2
            k += 1
            if k > 10:
                if st['width'] < 16 and nxt == (1 << st['width']):
                    st['width'] += 1
                emit(0)
                reset()
                return
        table[idx] = nxt
        keys[nxt] = key
        nxt += 1
        if st['width'] < 16 and nxt > (1 << st['width']):
            st['width'] += 1

    pos = 0
    while pos < n:
        if len(out) >= n + 3:
            return _stored(data)
        code = data[pos] + 1
        while True:  # longest match
            pos += 1
            st['bytes_in'] += 1.0
            if pos >= n:
                break
            c = lookup((code << 16) | data[pos])
            if not c:
                break
            code = c
        emit(code)
        add((code << 16) | (data[pos] if pos < n else 0x0f))
    if len(out) >= n + 3:
        return _stored(data)
    emit(0x101)
    if st['bitcnt'] > 0:
        out.append(st['bitbuf'] & 0xff)
    out[0] = 4
    struct.pack_into('<IIH', out, 1, len(out) - HEADER_SIZE, n, 0)
    return bytes(out)
