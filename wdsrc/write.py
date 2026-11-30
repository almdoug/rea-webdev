"""Write edited code back into WEBDEV/WINDEV 26 source files (.wdc, .wwh, .wwt, .wwn, .wdg).

Only the code lines of existing slots (events/procedures) are changed. Unchanged lines keep
their original records (author, date, GDS version); new or modified lines get the configured
author, the current time and the GDS version being produced (NumVersion from the SCM cache).

Layout facts used (see pcs.py):
  * record  : 0B | u32 size (bytes after the field) | ...
  * slot    : u16 ev | u16 cat | 14 | u32 size (from the field itself to the slot end) |
              u32 n_lines | u16 ev | u16 cat | u32 code_lang | u32 flag | lines | trailer
  * line    : 03 | text | author | u32 unix_time | u32 gds_version | u32 0
  * part header holds u32 (4 + 11 + compressed size) of the code section block
"""
import difflib
import os
import re
import struct
import time

from . import pcs, zlw


class WriteError(Exception):
    pass


# ------------------------------------------------------------------ encoding

def encode_string(text):
    if text == '':
        return b'\x00'
    raw = text.encode('utf-8')
    total = 4 + 4 + len(raw) + 1 + 4
    return pcs.MK + struct.pack('<I', total) + raw + b'\x00' + pcs.END


def encode_line(text, author, ts, version):
    return b'\x03' + encode_string(text) + encode_string(author) + struct.pack('<III', ts, version, 0)


def restore_markup(new, replaced_raws):
    """Put the v21 IDE annotations (see pcs.MARKUP_RE) of the replaced lines back into an edited line.

    The most similar replaced line is used: each variable marker / string reference is re-applied
    to the same occurrence of its visible text, when that text is still there. Parameter hints are
    dropped (as when the user fills them in the IDE). Version 26 lines carry no annotations.
    """
    olds = [r for r in replaced_raws if '\x08' in r]
    if not olds:
        return new
    best = max(olds, key=lambda r: difflib.SequenceMatcher(None, pcs.clean_text(r), new).ratio())
    marks, clean, pos = [], '', 0
    for m in pcs.MARKUP_RE.finditer(best):
        clean += best[pos:m.start()]
        pos = m.end()
        visible = m.group(1) if m.group(1) is not None else m.group(2)
        if visible:
            marks.append((visible, m.group(0), len(_word_hits(clean, visible))))
            clean += visible
    spans = []
    for visible, marker, k in marks:
        hits = _word_hits(new, visible)
        if k < len(hits):
            spans.append((hits[k], hits[k] + len(visible), marker))
    out = new
    for start, end, marker in sorted(set(spans), reverse=True):
        out = out[:start] + marker + out[end:]
    return out if pcs.clean_text(out) == new else new


def _word_hits(text, word):
    return [m.start() for m in re.finditer(r'(?<![\w&])' + re.escape(word) + r'(?![\w])', text)]


def gds_version(source_path):
    """NumVersion of the element in the SCM cache (the version a check-in will create)."""
    p = os.path.join(os.path.dirname(source_path), 'cache.gestion de sources',
                     os.path.basename(source_path) + '.GdsInfo')
    try:
        text = open(p, 'rb').read().decode('utf-16')
        return int(text.split('NumVersion=')[1].split()[0])
    except (OSError, ValueError, IndexError, UnicodeDecodeError):
        return None


# ------------------------------------------------------------------ slot trailer (per-line arrays)
#
# After the lines, a slot trailer holds two arrays with one u32 per line:
#   A: at the very start of the trailer (values 0/1)
#   B: after the marker 10 00 00 00 | 01 00 00 00 | xx 00 00 00 | 00 00 00 00 (values 0/1)
# The IDE inserts/removes entries when lines are added/removed (seen by diffing versions it saved).

B_MARK = re.compile(rb'\x10\x00\x00\x00\x01\x00\x00\x00(....)', re.S)


def find_line_array_b(tr, n):
    """Offsets (inside the trailer) where array B starts; a valid hit has n values in {0, 1}.

    Marker: 10 00 00 00 | 01 00 00 00 | u32 flags | u32 (0/1) | B
    """
    hits = []
    for m in B_MARK.finditer(tr, 4 * n):
        flags, = struct.unpack('<I', m.group(1))
        if flags & 0x0fffff00 or m.end() + 4 > len(tr):
            continue
        if struct.unpack_from('<I', tr, m.end())[0] not in (0, 1):
            continue
        j = m.end() + 4
        if j + 4 * n > len(tr):
            continue
        if all(struct.unpack_from('<I', tr, j + 4 * i)[0] in (0, 1) for i in range(n)):
            hits.append(j)
    return hits


# ------------------------------------------------------------------ structure helpers

def _records(d):
    """Every record header (offset, size_field_pos, end) in a code section, including containers."""
    out = []
    for e in pcs.walk(pcs.parse_code_section(d)):
        size, = struct.unpack_from('<I', d, e.offset + 1)
        out.append((e.offset, e.offset + 1, e.offset + 5 + size))
    return out


def _slot_layout(d, slot_offset):
    m = pcs.SLOT_RE.match(d, slot_offset)
    if not m:
        raise WriteError(f'cabeçalho de slot inválido em {slot_offset:#x}')
    n_lines, = struct.unpack('<I', m.group(4))
    i = m.end()
    starts = []
    raw = []
    for _ in range(n_lines):
        starts.append(i)
        line, j = pcs.read_line(d, i)
        if line is None:
            raise WriteError(f'linha ilegível em {i:#x}')
        version, zero = struct.unpack_from('<II', d, j - 8)
        raw.append((line, version))
        i = j
    return {
        'size_pos': slot_offset + 5,
        'nlines_pos': slot_offset + 9,
        'lines_start': m.end(),
        'lines_end': i,
        'lines': raw,
        'starts': starts,
    }


def _structure_signature(d):
    """Element tree + slot texts, used to check that an edit changed nothing else."""
    sig = []
    for e in pcs.walk(pcs.parse_code_section(d)):
        sig.append((e.path, e.kind, e.elem_id, tuple((s.event, s.lang, len(s.lines)) for s in e.slots)))
    return sig


# ------------------------------------------------------------------ editing one section

def _containers(d, slot_offset=None):
    """Size fields that may enclose a byte range: [(field_pos, covered_start, covered_end)].

    record: field at offset+1, covers [offset+5, offset+5+size)
    slot  : field at offset+5, covers [offset+5, offset+5+size) (the field counts itself)
    Only records and the given slot are returned: a pattern that merely looks like a slot inside
    trailer data must never have its "size" adjusted.
    """
    out = []
    for e in pcs.walk(pcs.parse_code_section(bytes(d))):
        size, = struct.unpack_from('<I', d, e.offset + 1)
        out.append((e.offset + 1, e.offset + 5, e.offset + 5 + size))
    if slot_offset is not None:
        size, = struct.unpack_from('<I', d, slot_offset + 5)
        out.append((slot_offset + 5, slot_offset + 5, slot_offset + 5 + size))
    return out


def splice(d, start, end, new, containers=None):
    """Replace d[start:end] by `new` (bytearray, in place) and grow/shrink every enclosing size."""
    delta = len(new) - (end - start)
    for field_pos, c_start, c_end in (containers if containers is not None else _containers(d)):
        if field_pos < start and c_start <= start and end <= c_end and (c_start, c_end) != (start, end):
            size, = struct.unpack_from('<I', d, field_pos)
            struct.pack_into('<I', d, field_pos, size + delta)
    d[start:end] = new
    return delta


AUTHOR_LIST_RE = re.compile(rb'\xff\xce\x88\xf1(....)([^\x00]{1,4000})\x00\xfe\xed\x98\xe1', re.S)


def _author_lists(d, start, end, known, skip):
    """Framed strings in [start, end) that are author lists (every entry is a known author)."""
    hits = []
    for m in AUTHOR_LIST_RE.finditer(d, start, end):
        if any(a <= m.start() < b for a, b in skip):
            continue
        total, = struct.unpack('<I', m.group(1))
        if total != m.end() - m.start():
            continue
        names = pcs.decode_text(m.group(2)).split('\r\n')
        if names and all(n in known for n in names):
            hits.append((m.start(), m.end(), names))
    return hits


def _add_author(d, element_path_ids, author, known):
    """Append `author` to the author lists of the edited element(s) and the root, if missing."""
    roots = pcs.parse_code_section(bytes(d))
    elems = list(pcs.walk(roots))
    targets = [e for e in elems if e.elem_id in element_path_ids]
    added = 0
    # collect list strings owned directly by each target (not inside child records)
    spots = []
    for e in targets:
        size, = struct.unpack_from('<I', d, e.offset + 1)
        # skip child records and the code lines themselves (each line carries an author string)
        skip = [(c.offset, c.offset + 5 + struct.unpack_from('<I', d, c.offset + 1)[0]) for c in e.children]
        for s in e.slots:
            lay = _slot_layout(bytes(d), s.offset)
            skip.append((lay['lines_start'], lay['lines_end']))
        spots += _author_lists(d, e.offset + 5, e.offset + 5 + size, known, skip)
    for start, end, names in sorted(set((s, e_, tuple(n)) for s, e_, n in spots), reverse=True):
        if author in names:
            continue
        splice(d, start, end, encode_string('\r\n'.join(list(names) + [author])))
        added += 1
    return added


def apply_edits_to_section(d, edits, author, version, now=None, update_author_lists=False):
    """edits: [{'elemId': int, 'event': int, 'lang': int, 'occurrence': int, 'lines': [str]}].

    Returns (new_section_bytes, report).
    """
    now = int(now or time.time())
    d = bytearray(d)
    roots = pcs.parse_code_section(bytes(d))
    known = {'<?>', 'PCSOFT_'} | {l.author for e in pcs.walk(roots) for s in e.slots for l in s.lines if l.author}
    targets = []
    for ed in edits:
        matches = [(e, s) for e in pcs.walk(roots) if e.elem_id == ed['elemId']
                   for s in e.slots if s.event == ed['event'] and s.lang == ed['lang']]
        occ = ed.get('occurrence', 0)
        if occ >= len(matches):
            raise WriteError(f'slot não encontrado: elemento {ed["elemId"]:#x} ev={ed["event"]:#x} '
                             f'cat={ed["lang"]:#x}')
        e, s = matches[occ]
        chain = []
        x = e
        while x is not None:
            chain.append(x.elem_id)
            x = x.parent
        targets.append((s.offset, ed, chain))
    report = []
    touched = set()
    # apply from the end so earlier offsets stay valid
    for slot_offset, ed, chain in sorted(targets, key=lambda t: -t[0]):
        lay = _slot_layout(bytes(d), slot_offset)
        old_texts = [l.text for l, _ in lay['lines']]
        new_texts = list(ed['lines'])
        if old_texts == new_texts:
            continue
        n_old, n_new = len(old_texts), len(new_texts)
        size, = struct.unpack_from('<I', d, lay['size_pos'])
        slot_end = lay['size_pos'] + size
        trailer = bytes(d[lay['lines_end']:slot_end])
        arr_a = [struct.unpack_from('<I', trailer, 4 * i)[0] for i in range(n_old)]
        b_hits = find_line_array_b(trailer, n_old)
        if n_new != n_old and len(b_hits) != 1:
            raise WriteError(f'estrutura do evento ev={ed["event"]:#x} não reconhecida com segurança; '
                             'altere o código mantendo o mesmo número de linhas ou edite na IDE')
        b_at = b_hits[0] if b_hits else None
        arr_b = [struct.unpack_from('<I', trailer, b_at + 4 * i)[0] for i in range(n_old)] if b_at is not None else None

        chunks, new_a, new_b = [], [], []
        changed = 0
        sm = difflib.SequenceMatcher(a=old_texts, b=new_texts, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal':
                chunks.append(bytes(d[lay['starts'][i1]:(lay['starts'][i2] if i2 < len(lay['starts'])
                                                          else lay['lines_end'])]))
                new_a += arr_a[i1:i2]
                if arr_b is not None:
                    new_b += arr_b[i1:i2]
            else:
                replaced = [l.raw for l, _ in lay['lines'][i1:i2]]
                for t in new_texts[j1:j2]:
                    chunks.append(encode_line(restore_markup(t, replaced), author, now, version))
                    changed += 1
                new_a += [0] * (j2 - j1)          # no breakpoint/marker on new lines
                if arr_b is not None:
                    new_b += [1] * (j2 - j1)      # value the IDE uses for every line
        if n_new != n_old:
            pack = lambda vals: struct.pack('<%dI' % len(vals), *vals)
            new_trailer = pack(new_a) + trailer[4 * n_old:b_at] + pack(new_b) + trailer[b_at + 4 * n_old:]
        else:
            new_trailer = trailer
        struct.pack_into('<I', d, lay['nlines_pos'], n_new)
        splice(d, lay['lines_start'], slot_end, b''.join(chunks) + new_trailer, _containers(d, slot_offset))
        touched.update(chain)
        report.append({'elemId': f'{ed["elemId"]:016x}', 'event': ed['event'], 'lang': ed['lang'],
                       'linesBefore': n_old, 'linesAfter': n_new, 'linesWritten': changed})
    if report and update_author_lists:
        added = _add_author(d, touched, author, known | {author})
        if added:
            report.append({'authorListsUpdated': added})
    return bytes(d), report


# ------------------------------------------------------------------ whole file

def apply_edits(path, edits, author, version=None, out_path=None, require_writable=True, now=None):
    """Apply code edits to the current version of a source file and write it (atomically)."""
    if require_writable and not os.access(path, os.W_OK):
        raise WriteError(f'{os.path.basename(path)} está somente leitura: faça check-out no GDS antes de gravar')
    data = open(path, 'rb').read()
    versions = pcs.load_versions(path)
    part_sections, roots = versions[-1]
    if not roots:
        raise WriteError('arquivo sem seção de código')
    code = [(off, buf) for off, buf in part_sections if pcs.parse_code_section(buf)][-1]
    off, plain = code
    if version is None:
        version = gds_version(path)
        if version is None:
            version = max([v for e in pcs.walk(roots) for s in e.slots
                           for v in [_slot_version_max(plain, s)]] or [0]) + 1
    before_sig = _structure_signature(plain)
    new_plain, report = apply_edits_to_section(plain, edits, author, version, now)
    if not report:
        return {'changed': False, 'report': []}

    # verify: same tree, only the edited slots changed their line counts, all text matches
    after_sig = _structure_signature(new_plain)
    if [(p, k, i) for p, k, i, _ in before_sig] != [(p, k, i) for p, k, i, _ in after_sig]:
        raise WriteError('verificação falhou: a árvore de elementos mudou após a edição')
    after_roots = pcs.parse_code_section(new_plain)
    for ed in edits:
        got = [s for e in pcs.walk(after_roots) if e.elem_id == ed['elemId']
               for s in e.slots if s.event == ed['event'] and s.lang == ed['lang']]
        occ = ed.get('occurrence', 0)
        if occ >= len(got) or [l.text for l in got[occ].lines] != list(ed['lines']):
            raise WriteError('verificação falhou: o código relido não corresponde ao gravado')

    block = zlw.compress(new_plain)
    if zlw.decompress(block) != new_plain:
        raise WriteError('verificação falhou: compressão não reversível')
    old_comp, = struct.unpack_from('<I', data, off + 1)
    old_total = 4 + zlw.HEADER_SIZE + old_comp
    new_total = 4 + len(block)
    # the part header stores 4 + block size of the code section; it lies anywhere between the
    # previous part's code block (or the file start) and this block, often more than 4 KB before
    # it (large pages, every v21 file). It must be unique in that range.
    head_from = 0
    for sections, _ in versions[:-1]:
        for o, buf in sections:
            if o < off and pcs.parse_code_section(buf):
                head_from = max(head_from, o + zlw.HEADER_SIZE + struct.unpack_from('<I', data, o + 1)[0])
    needle = struct.pack('<I', old_total)
    hits = []
    i = data.find(needle, head_from, off)
    while i >= 0:
        hits.append(i)
        i = data.find(needle, i + 1, off)
    if len(hits) != 1:
        raise WriteError(f'campo de tamanho da seção não identificado com segurança ({len(hits)} candidatos)')
    out = bytearray(data[:off]) + block + data[off + zlw.HEADER_SIZE + old_comp:]
    struct.pack_into('<I', out, hits[0], new_total)

    # final check: the written file parses back to the edited code
    tmp = (out_path or path) + '.wdsrc-tmp'
    with open(tmp, 'wb') as f:
        f.write(out)
    try:
        _, roots2 = pcs.load(tmp)
        if _structure_signature([b for _, b in pcs.load_versions(tmp)[-1][0] if pcs.parse_code_section(b)][-1]) \
                != after_sig:
            raise WriteError('verificação final falhou ao reler o arquivo gravado')
        target = out_path or path
        try:
            os.replace(tmp, target)
        except PermissionError:
            # the IDE keeps project files open without delete sharing: overwrite in place instead
            try:
                with open(target, 'r+b') as f:
                    f.write(out)
                    f.truncate()
            except PermissionError:
                raise WriteError(f'{os.path.basename(target)} está bloqueado por outro programa '
                                 '(feche o elemento na IDE e tente de novo)')
            if open(target, 'rb').read() != bytes(out):
                raise WriteError('verificação final falhou: o conteúdo gravado não confere')
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return {'changed': True, 'report': report, 'version': version, 'author': author}


def _slot_version_max(d, slot):
    try:
        return max(v for _, v in _slot_layout(d, slot.offset)['lines'])
    except (WriteError, ValueError):
        return 0
