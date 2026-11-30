# webdev26 — fontes WEBDEV 26 legíveis no VSCode

Extrai o código de projetos WEBDEV/WINDEV 26 (`.wwh`, `.wwt`, `.wdc`, `.wwn`, `.wdg`) para arquivos
`.wl` navegáveis, sem precisar da IDE. **Somente leitura** por enquanto.

## Uso

Pelo VSCode: painel **WEBDEV** → **Abrir projeto WEBDEV…** → escolher o `.wwp`. O projeto é exportado
para `Documentos\WEBDEV-wl\<projeto>` e essa pasta abre como workspace, sincronizada com a IDE.

Pela linha de comando:

```bash
python -m wdsrc.export "C:\My Sites\ICRM4" out/ICRM4            # incremental (~1 s se nada mudou)
python -m wdsrc.export "C:\My Sites\ICRM4" out/ICRM4 --watch    # reexporta ao salvar na IDE
```

### Alterar código (fluxo copiar/colar)

Os `.wl` podem ser editados (por você ou pela IA). A exportação exata fica em `.wdsrc/pristine/`; a
extensão destaca as linhas alteradas e mostra, em cada trecho, a instrução para a IDE
("Na IDE: substituir as linhas 12–14 por 4 linhas · copiar"), copiando só essas linhas — assim a IDE
só registra você como autor do que realmente mudou. Os números valem aplicando de cima para baixo.
Na sincronização, blocos editados localmente são preservados até a IDE ficar igual; blocos não
editados são atualizados (`tools/test_merge.py`, `tools/test_diff.js`).

O exportador só **lê** o projeto original; não é preciso copiá-lo. A saída inclui `AGENTS.md`/`CLAUDE.md`
explicando o formato para assistentes de IA. Com `webdev.projectDir` configurado
(`.vscode/settings.json`), a extensão liga a sincronização automática ao abrir o workspace (item
"WEBDEV" na barra de status).

No VSCode, com a extensão `vscode-wlanguage` instalada (`wlanguage-webdev-0.1.0.vsix`):
painel **WEBDEV** na barra lateral, `Ctrl+Shift+O` (blocos do arquivo), `Ctrl+T` (procedures/classes do
projeto), `F12` (ir para definição). O comando **WEBDEV: Exportar projeto para .wl** roda o exportador.

## Estrutura

| Caminho | O que é |
|---|---|
| `wdsrc/zlw.py` | Descompressor "ZLW" (LZW da PC SOFT), reimplementado de `CZLWCompresseur::_dwDecompression` |
| `wdsrc/pcs.py` | Leitor do contêiner PCS: seções, strings, elementos (página/controle/classe/procedure) e slots de código |
| `wdsrc/events.py` | Nomes de tipos de controle e eventos (`?` = ainda não confirmado na IDE) |
| `wdsrc/export.py` | Gera `out/<projeto>/{Pages,Classes,...}/*.wl` + `manifest.json` |
| `vscode-wlanguage/` | Extensão do VSCode (sintaxe, explorer, outline, definição, CodeLens de autoria) |
| `tools/` | Scripts de investigação (Frida, desmontagem, dumps) |
| `samples/ICRM4/` | Cópia de trabalho do projeto (o original em `C:\My Sites\ICRM4` não é tocado) |

## Formato (resumo da engenharia reversa)

- Arquivo `PCS\0` com várias seções comprimidas. Cabeçalho do bloco (11 bytes):
  `u8 método (4 = ZLW, 0 = sem compressão) | u32 tam. comprimido (sem cabeçalho) | u32 tam. descomprimido | u16 0`.
- ZLW = LZW com códigos LSB-first, 9→16 bits; `0` = reset, `1..256` = byte−1, `257` = fim.
- Strings: `FF CE 88 F1 | u32 tamanho total | bytes | 00 | FE ED 98 E1`; string vazia = `00`.
- Elemento: `nome | 0B (0A na v21) | u32 tamanho | u64 id | u32 flags | u32 tipo | u32 nº de slots`.
- Slot de código: `u16 evento | u16 categoria | 14 | u32 ? | u32 nº linhas | (evento, categoria) | u32 linguagem (0 WL, 3 JS) | u32 flag`.
- Linha: `03 | texto | autor | u32 timestamp unix | u32 | u32` — cada linha guarda quem a escreveu e quando.
- v21: o texto da linha traz anotações da IDE entre `08` (backspace): `08 v<8 hex índice><8 hex escopo>Nome 08`
  (variável declarada), `08 X§…§ 08` (dica de parâmetro não preenchida) e `08 &<8 hex> 08` (referência a
  string, conteúdo ainda não localizado). A exportação mostra o texto limpo; o write-back recoloca as
  anotações nas linhas editadas. A v26 grava texto puro.
- Tamanho da seção de código: `u32 (4 + 11 + tam. comprimido)` no cabeçalho da parte, em qualquer ponto
  entre o bloco de código da parte anterior (ou o início do arquivo) e o bloco (normalmente `parte + 0x60`).

Cobertura medida no ICRM4: 99,95% das linhas de código (o restante são falsos positivos fora de código).
