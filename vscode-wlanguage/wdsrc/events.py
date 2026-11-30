"""Human names for element kinds and code-slot events.

Event ids are inferred from the code found in each slot across a real project
(browser-only vs server-only functions) and must be confirmed against the IDE.
Entries marked with '?' are guesses. Unknown ids fall back to their hex value.
"""

KINDS = {
    0x02: 'Static', 0x03: 'Edit', 0x04: 'Button', 0x05: 'CheckBox', 0x06: 'Radio',
    0x07: 'ListBox', 0x09: 'Table', 0x0a: 'Class', 0x0c: 'Method', 0x0e: 'Procedure',
    0x17: 'Combo', 0x1b: 'Constructor', 0x1c: 'Destructor', 0x26: 'Page', 0x2a: 'Looper',
    0x2f: 'Link', 0x31: 'HorizontalRule', 0x34: 'MenuOption', 0x39: 'Image', 0x3c: 'Cell',
    0x44: 'Column', 0x50: 'Chart', 0x5c: 'ControlTemplate', 0x67: 'Property',
    0x68: 'Upload', 0x78: 'Popup', 0x84: 'RichTextArea', 0x97: 'Layout', 0x9b: 'CheckBox',
}

# (event, lang) -> name for slots whose meaning depends on the category
EVENTS_BY_LANG = {
    (0x00, 0x0d): 'Declarações globais (servidor)',
    (0x00, 0x14): 'Declarações globais (navegador)',
    (0x00, 0x02): 'Declaração da classe',
    (0x02, 0x02): 'Declaração da classe (fim)',
    (0x00, 0x07): 'Procedure',
    (0x01, 0x07): 'Procedure',
    (0x00, 0x09): 'Constructor',
    (0x00, 0x0a): 'Destructor',
    (0x00, 0x1e): 'Propriedade (Get)',
    (0x00, 0x1f): 'Propriedade (Set)',
    (0x0c, 0x14): 'Inicialização (navegador)?',
    (0x10, 0x14): 'Clique (servidor, template)?',
}

# event id -> name (confirmed in the IDE unless marked '?')
EVENTS = {
    0x0c: 'Inicialização (servidor)',
    0x0f: 'Saída com modificação (onchange, navegador)',
    0x10: 'Clique (servidor)',
    0x13: 'Exibição de uma linha?',
    0x19: 'Duplo clique (ondblclick, navegador)?',
    0x1b: 'Seleção de uma linha?',
    0x1c: 'Inicialização (servidor)',
    0x1e: 'Clique (onclick, navegador)',
    0x1f: 'Carregamento (onload, navegador)',
    0x20: 'Descarregamento (onunload, navegador)?',
    0x22: 'Tecla solta (onkeyup, navegador)?',
    0x23: 'Tecla pressionada (onkeydown, navegador)?',
    0x29: 'Saída (onblur, navegador)',
    0x2a: 'Entrada (onfocus, navegador)',
    0x2f: 'Modificação (servidor)?',
    0x7d: 'Upload: arquivos selecionados?',
    0x7e: 'Upload: progresso?',
    0x7f: 'Upload: concluído?',
    0xb5: 'Clique (navegador)',
    0x103: 'Evento 0x103?',
    0x10c: 'Mouse sobre (onmouseover, navegador)',
    0x10d: 'Mouse sai (onmouseout, navegador)',
    0x114: 'Adição de token',
    0x115: 'Remoção de token',
    0x116: 'Clique em token',
}


def kind_name(kind):
    return KINDS.get(kind, f'kind_{kind:#x}')


def event_name(event, lang):
    return EVENTS_BY_LANG.get((event, lang)) or EVENTS.get(event) or f'evento {event:#x}/{lang:#x}'
