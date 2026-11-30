"""Apply edited code blocks to a WEBDEV source file (called by the VSCode extension).

usage: python -m wdsrc.apply < request.json
request: {"source": "C:/.../PAGE_X.wwh", "author": "DOUGLAS",
          "edits": [{"elemId": "1a2b...", "event": 16, "lang": 13, "occurrence": 0, "lines": ["..."]}]}
Prints one JSON object: {"ok": true, ...report} or {"ok": false, "error": "..."}.
"""
import json
import sys

from . import write


def main():
    req = json.loads(sys.stdin.buffer.read().decode('utf-8'))
    author = (req.get('author') or '').strip()
    if not author:
        raise write.WriteError('configure o seu usuário (autor) em webdev.author antes de gravar')
    edits = [{'elemId': int(e['elemId'], 16), 'event': int(e['event']), 'lang': int(e['lang']),
              'occurrence': int(e.get('occurrence', 0)), 'lines': list(e['lines'])} for e in req['edits']]
    return write.apply_edits(req['source'], edits, author)


if __name__ == '__main__':
    try:
        result = main()
        out = {'ok': True, **result}
    except write.WriteError as exc:
        out = {'ok': False, 'error': str(exc)}
    except Exception as exc:  # unexpected: report without a traceback flood
        out = {'ok': False, 'error': f'{type(exc).__name__}: {exc}'}
    sys.stdout.write(json.dumps(out, ensure_ascii=False))
