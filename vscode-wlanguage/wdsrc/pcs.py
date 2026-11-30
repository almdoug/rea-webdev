"""Reader for WINDEV/WEBDEV 26 PCS source containers (.wdc, .wwh, .wwn, .wwt, .wdg, ...).

Layout (reverse engineered, read-only):
  * The file is a "PCS\\0" container holding several ZLW-compressed sections
    (see zlw.py). Sections are located by validating the 11-byte block header.
  * Strings use the frame  FF CE 88 F1 | u32 total_len | bytes | 00 | FE ED 98 E1
    (total_len counts the whole frame); an empty string is a single 00 byte.
  * Elements (page, class, control, procedure) are records
        [name string | u32 kind] 0B (0A in v21) | u32 size | u64 id | u32 flags(0/1) | u32 kind | u32 n_slots ...
  * A code slot (one event / one procedure body) starts with
        u16 event | u16 lang | 14 (12 in v21) | u32 ? | u32 n_lines | u16 event | u16 lang | u32 code_lang | u32 flag
    (code_lang: 0 = WLanguage, 3 = JavaScript)
    followed by n_lines line records
        03 | text string | author string | u32 unix_time | u32 ? | u32 ?
"""
import re
import struct
from dataclasses import dataclass, field

from . import zlw

MK = b'\xff\xce\x88\xf1'
END = b'\xfe\xed\x98\xe1'


# ---------------------------------------------------------------- sections

def find_sections(data):
    """Return [(offset, decompressed_bytes)] for every valid ZLW block in a PCS file."""
    out = []
    i = 0
    n = len(data)
    while i < n - 11:
        j = data.find(b'\x04', i)
        if j < 0 or j > n - 11:
            break
        i = j + 1
        if data[j + 9:j + 11] != b'\0\0':
            continue
        comp, decomp = struct.unpack_from('<II', data, j + 1)
        if not (8 < comp < decomp < 256_000_000) or j + 11 + comp > n:
            continue
        try:
            buf = zlw.decompress(data, j)
        except zlw.ZLWError:
            continue
        if len(buf) == decomp:
            out.append((j, buf))
            i = j + 11 + comp
    return out


# ---------------------------------------------------------------- primitives

def decode_text(b):
    """Sources store text as UTF-8; very old files may still be cp1252."""
    try:
        return b.decode('utf-8')
    except UnicodeDecodeError:
        return b.decode('cp1252', 'replace')


def read_string(d, i):
    """Return (text, next_index) or (None, i) if no string starts at i."""
    if i >= len(d):
        return None, i
    if d[i] == 0:
        return '', i + 1
    if d[i:i + 4] != MK:
        return None, i
    (total,) = struct.unpack_from('<I', d, i + 4)
    if total < 13 or d[i + total - 4:i + total] != END:
        return None, i
    return decode_text(d[i + 8:i + total - 5]), i + total


def string_ending_at(d, end):
    """Text of the framed string that ends exactly at `end`, if any."""
    j = d.rfind(MK, max(0, end - 4096), end)
    while j >= 0:
        (total,) = struct.unpack_from('<I', d, j + 4)
        if j + total == end and d[end - 4:end] == END:
            return decode_text(d[j + 8:end - 5])
        j = d.rfind(MK, max(0, end - 4096), j)
    return None


# WINDEV/WEBDEV 21 keeps IDE annotations inside the code lines, delimited by 08 (backspace):
#   08 v<8 hex index><8 hex scope>Name 08   a declared variable (the IDE shows only Name)
#   08 X§0§2§, Hint§,§...§ 08                an unfilled parameter hint left by autocompletion
#                                           (shown greyed in the IDE, not part of the code)
#   08 &<8 hex> 08                          reference to a string kept elsewhere (content not
#                                           located yet; shown as &<hex>)
# Version 26 stores plain text. Lines are exported clean; write.py puts the annotations back.
MARKUP_RE = re.compile('\x08(?:v[0-9a-f]{16}([^\x08\n]*)|X§[^\x08\n]*|(&[0-9a-f]{8}))\x08')


def clean_text(raw):
    """Visible text of a code line (drops the v21 IDE annotations)."""
    if '\x08' not in raw:
        return raw
    return MARKUP_RE.sub(lambda m: m.group(1) if m.group(1) is not None else (m.group(2) or ''), raw)


@dataclass
class Line:
    text: str    # visible text (clean_text of raw)
    author: str
    time: int
    raw: str = ''  # text as stored in the file


def read_line(d, i):
    if i >= len(d) or d[i] != 3:
        return None, i
    text, j = read_string(d, i + 1)
    if text is None:
        return None, i
    author, k = read_string(d, j)
    if author is None or k + 12 > len(d):
        return None, i
    ts, = struct.unpack_from('<I', d, k)
    return Line(clean_text(text), author, ts, text), k + 12


# ---------------------------------------------------------------- records

@dataclass
class CodeSlot:
    offset: int
    event: int
    lang: int
    lines: list
    code_lang: int = 0

    @property
    def code(self):
        return '\n'.join(l.text for l in self.lines)

    @property
    def empty(self):
        return not any(l.text.strip() for l in self.lines)


@dataclass
class Element:
    offset: int
    end: int
    name: str
    kind: int
    elem_id: int
    n_slots: int
    slots: list = field(default_factory=list)
    children: list = field(default_factory=list)
    parent: 'Element' = None
    template: str = ''   # set by callers for inherited template code

    @property
    def path(self):
        names = []
        e = self
        while e is not None:
            if e.name:
                names.append(e.name)
            elif e.template:
                names.append(f'[{e.template}]')
            e = e.parent
        return '.'.join(reversed(names))


SLOT_RE = re.compile(rb'(..)([\x00-\x40]\x00)[\x10-\x14](....)(....)\1\2([\x00-\x10])\x00\x00\x00([\x00\x01])\x00\x00\x00', re.S)


def _slot_at(d, i):
    """True if a code-slot header followed by its first line record starts exactly at i."""
    m = SLOT_RE.match(d, i)
    if not m:
        return False
    (n_lines,) = struct.unpack('<I', m.group(4))
    return 0 < n_lines < 200_000 and read_line(d, m.end())[0] is not None


def _scan_slots(d, start, end):
    slots = []
    for m in SLOT_RE.finditer(d, start, end):
        (n_lines,) = struct.unpack('<I', m.group(4))
        if not 0 < n_lines < 200_000:
            continue
        i = m.end()
        lines = []
        for _ in range(n_lines):
            line, i = read_line(d, i)
            if line is None:
                break
            lines.append(line)
        if len(lines) != n_lines:
            continue
        ev, lang = struct.unpack('<HH', m.group(1) + m.group(2))
        slots.append(CodeSlot(m.start(), ev, lang, lines, m.group(5)[0]))
    return slots


def parse_code_section(d):
    """Return the root elements of a decompressed code section."""
    elems = []
    for i in range(4, len(d) - 30):
        if d[i] not in (0x0a, 0x0b):  # 0x0a in older (v21) files
            continue
        size, = struct.unpack_from('<I', d, i + 1)
        if not 30 < size <= len(d) - i:
            continue
        flags, kind, n_slots = struct.unpack_from('<III', d, i + 13)
        if flags > 1 or not 0 < n_slots < 512 or kind > 0xffff:
            continue
        if d[i - 4:i] == END:
            name = string_ending_at(d, i)
            if name is None:
                continue
        elif _slot_at(d, i + 25):
            # root element, or code inherited from a template (a list "u32 count + records", so only
            # the first one follows the count): accept it when a code slot starts right after the header
            name = ''
        else:
            continue
        elem_id, = struct.unpack_from('<Q', d, i + 5)
        elems.append(Element(i, i + size, name, kind, elem_id, n_slots))

    # nest by range
    elems.sort(key=lambda e: (e.offset, -e.end))
    roots, stack = [], []
    for e in elems:
        # nest only on full containment: a record whose declared size overlaps a later sibling
        # (seen with unusual JavaScript procedure records) must not swallow it
        while stack and (e.offset >= stack[-1].end or e.end > stack[-1].end):
            stack.pop()
        if stack:
            e.parent = stack[-1]
            stack[-1].children.append(e)
        else:
            roots.append(e)
        stack.append(e)

    # assign slots to the innermost element
    for s in _scan_slots(d, 0, len(d)):
        owner = None
        level = roots
        while True:
            hit = next((e for e in level if e.offset <= s.offset < e.end), None)
            if hit is None:
                break
            owner = hit
            level = hit.children
        if owner is not None:
            owner.slots.append(s)
    return roots


def walk(elems):
    for e in elems:
        yield e
        yield from walk(e.children)


def load_versions(path):
    """Parse a PCS file into its stored versions.

    A source file is a sequence of *parts*; the IDE appends a new part with the whole element on
    some saves, keeping the previous ones (dates always increase, the last part is the current
    element). Each part has the same section layout, with exactly one section holding code.
    Returns [(part_sections, code_roots)] oldest first.
    """
    data = open(path, 'rb').read()
    if not data.startswith(b'PCS\0'):
        raise ValueError(f'{path}: not a PCS file')
    sections = find_sections(data)
    parsed = [parse_code_section(buf) for _, buf in sections]
    code_idx = [i for i, roots in enumerate(parsed) if roots]
    if not code_idx:
        return [(sections, [])]
    lead = code_idx[0]  # position of the code section inside a part
    versions = []
    for k, ci in enumerate(code_idx):
        start = ci - lead if k else 0
        end = code_idx[k + 1] - lead if k + 1 < len(code_idx) else len(sections)
        versions.append((sections[max(start, 0):max(end, ci + 1)], parsed[ci]))
    return versions


def load(path):
    """Parse a PCS file; returns (sections, code_roots) of the current (last stored) version."""
    return load_versions(path)[-1]
