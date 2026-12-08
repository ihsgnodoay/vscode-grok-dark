"""Render marketplace preview images for vscode-grok-dark.

The images are drawn from the theme's real color values: workbench colors come
from the 2026 Dark part of the theme, token colors from the Grok Build Dark part.
Usage: python scripts/render_preview.py
"""
import html
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME = json.load(open(os.path.join(ROOT, "themes", "vscode-grok-dark-color-theme.json"), encoding="utf-8"))
C = THEME["colors"]

# token colors exactly as defined in the theme's tokenColors / semanticTokenColors
TOK = {
    "plain": "#F5F5F5",
    "kw": "#FF9690",
    "type": "#ACCFFF",
    "fn": "#FF8750",
    "macro": "#FF8750",
    "str": "#AD90FF",
    "num": "#FFACCB",
    "com": "#F5F5F599",
    "param": "#F5F5F5",
    "lib": "#5BC6B3",
    "prop": "#F5F5F5",
}

C_KW = {"switch", "case", "return", "if", "else", "break", "default", "for", "while", "do", "continue", "goto"}
C_TYPE = {"unsigned", "char", "int", "float", "void", "double", "const", "static", "struct", "sizeof", "bool"}
C_PARAM = {"subCmd", "pData", "dataLen", "out", "outLen", "pRes", "fmt", "args"}
C_TYPE_SUFFIX = ("_t",)

TS_KW = {"import", "from", "export", "interface", "const", "return", "as", "async", "await", "new", "type", "let"}
TS_TYPE = {"Palette", "Theme", "string"}
TS_LIB = {"console"}
TS_CONST = {"GROK"}

NUM = re.compile(r"0x[0-9A-Fa-f]+|\d+\.\d+f?|\d+")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
WS = re.compile(r"\s+")
STR = re.compile(r'"(?:\\.|[^"\\])*"')


def c_tokens(src):
    out = []
    for line in src.split("\n"):
        toks, i = [], 0
        if line.lstrip().startswith("#include"):
            m = re.match(r"(\s*#include\s*)(<[^>]+>|\"[^\"]*\")(.*)", line)
            if m:
                toks += [(m.group(1), "kw"), (m.group(2), "str"), (m.group(3), "plain")]
                out.append(toks)
                continue
        if line.lstrip().startswith("#define"):
            head, _, rest = line.partition(" ")
            name = rest.strip().split()[0] if rest.strip() else ""
            toks.append((head, "kw"))
            rest = rest.replace(name, "", 1) if name else rest
            toks.append((" " + name + " ", "macro"))
            line = rest
        while i < len(line):
            ch = line[i]
            if line.startswith("//", i):
                toks.append((line[i:], "com")); i = len(line); break
            if line.startswith("/*", i):
                toks.append((line[i:], "com")); i = len(line); break
            if ch == '"':
                m = STR.match(line, i)
                if m:
                    toks.append((m.group(0), "str")); i = m.end(); continue
            m = NUM.match(line, i)
            if m and not (i > 0 and line[i - 1].isalpha()):
                toks.append((m.group(0), "num")); i = m.end(); continue
            m = IDENT.match(line, i)
            if m:
                w = m.group(0)
                rest = line[m.end():]
                nxt = re.match(r"\s*\(", rest)
                if w in C_KW:
                    k = "kw"
                elif w in C_TYPE:
                    k = "type"
                elif w in C_PARAM:
                    k = "param"
                elif re.fullmatch(r"[A-Z][A-Z0-9_]+", w):
                    k = "macro"
                elif w.endswith(C_TYPE_SUFFIX):
                    k = "type"
                elif nxt:
                    k = "fn"
                else:
                    k = "plain"
                toks.append((w, k)); i = m.end(); continue
            m = WS.match(line, i)
            if m:
                toks.append((m.group(0), "plain")); i = m.end(); continue
            toks.append((ch, "plain")); i += 1
        out.append(toks)
    return out


def ts_tokens(src):
    out = []
    lines = src.split("\n")
    in_block = False
    for line in lines:
        toks, i = [], 0
        if in_block:
            end = line.find("*/")
            if end == -1:
                out.append([(line, "com")]); continue
            toks.append((line[: end + 2], "com")); i = end + 2; in_block = False
        while i < len(line):
            ch = line[i]
            if line.startswith("//", i):
                toks.append((line[i:], "com")); break
            if line.startswith("/*", i):
                toks.append((line[i:], "com"))
                if "*/" not in line[i + 2:]:
                    in_block = True
                break
            if ch in "\"'`":
                m = STR.match(line, i)
                if m:
                    toks.append((m.group(0), "str")); i = m.end(); continue
            m = NUM.match(line, i)
            if m and not (i > 0 and line[i - 1].isalpha()):
                toks.append((m.group(0), "num")); i = m.end(); continue
            m = IDENT.match(line, i)
            if m:
                w = m.group(0)
                rest = line[m.end():]
                prev = "".join(t for t, _ in toks).rstrip()
                if w in TS_KW:
                    k = "kw"
                elif w in TS_TYPE:
                    k = "type"
                elif w in TS_LIB:
                    k = "lib"
                elif w in TS_CONST:
                    k = "type"
                elif re.match(r"\s*\(", rest) and not re.search(r"(const|let|function)\s*$", prev):
                    k = "fn"
                elif re.match(r"\s*\??:", rest) and not re.search(r":\s*$", prev):
                    k = "prop"
                else:
                    k = "plain"
                toks.append((w, k)); i = m.end(); continue
            m = WS.match(line, i)
            if m:
                toks.append((m.group(0), "plain")); i = m.end(); continue
            toks.append((ch, "plain")); i += 1
        out.append(toks)
    return out


def esc(s):
    return html.escape(s).replace(" ", "&nbsp;")


def code_html(tokens, start):
    rows, mini = [], []
    for n, toks in enumerate(tokens):
        spans, x = [], 0.0
        segs = []
        for text, k in toks:
            style = f'color:{TOK[k]}' + (";font-style:italic" if k in ("com", "param") else "")
            spans.append(f'<span style="{style}">{esc(text) or "&nbsp;"}</span>')
            if k != "plain" or text.strip():
                segs.append((x, len(text), TOK[k]))
            x += len(text)
        ln = start + n
        cls = "ln active" if n == 14 else "ln"
        rows.append(f'<div class="cl"><span class="{cls}">{ln}</span><span class="code">{"".join(spans) or "&nbsp;"}</span></div>')
        if toks and any(t.strip() for t, _ in toks):
            bar = "".join(
                f'<i style="left:{l * 0.9:.1f}px;width:{max(w * 0.9, 2):.1f}px;background:{c}"></i>' for l, w, c in segs
            )
            mini.append(f'<div class="ml">{bar}</div>')
        else:
            mini.append('<div class="ml"></div>')
    return "".join(rows), "".join(mini)


def window(tokens, start, active_tab, breadcrumb, lang, file_title):
    vis = min(len(tokens), (840 - 16 * 2 - 34 - 35 - 22 - 5) // 22)
    H = 16 * 2 + 34 + 35 + 22 + 5 + vis * 22
    code, minimap = code_html(tokens, start)
    sb = C["sideBar.background"]
    tree = ""
    for name, kind in [("themes", "folder"), ("images", "folder"), ("icon.png", "file"), ("package.json", "json"),
                       ("README.md", "md"), ("CHANGELOG.md", "md"), (file_title, "file")]:
        sel = ' style="background:#FFFFFF22"' if name == file_title else ""
        tree += f'<div class="ti{sel}"><span class="box {"f" if kind == "folder" else "g"}"></span>{name}</div>'
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{margin:0;width:1400px;height:{H}px;background:transparent;font-family:"Segoe UI","Microsoft YaHei",sans-serif}}
.win{{position:absolute;inset:16px;border-radius:10px;overflow:hidden;background:{C["editorGroupHeader.tabsBackground"]};
  border:1px solid {C["sideBar.border"]};box-shadow:0 18px 50px rgba(0,0,0,.55);display:flex;flex-direction:column}}
.title{{height:34px;display:flex;align-items:center;padding:0 0 0 10px;font-size:12px;color:{C["breadcrumb.foreground"]};flex:none}}
.dots span{{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:7px}}
.crumb{{margin-left:14px;display:flex;gap:4px;align-items:center}} .crumb b{{font-weight:400;color:{C["foreground"]}}}
.sep{{opacity:.45;margin:0 2px}}
.body{{flex:1;display:flex;min-height:0}}
.act{{width:48px;background:{C["activityBar.background"]};display:flex;flex-direction:column;align-items:center;padding-top:8px;flex:none}}
.act img{{width:32px;height:32px;border-radius:7px;margin-bottom:14px}}
.act i{{width:30px;height:34px;margin-bottom:2px;position:relative;opacity:.55}}
.act i.on{{opacity:1}} .act i.on:after{{content:"";position:absolute;left:-9px;top:4px;bottom:4px;width:2px;background:{C["focusBorder"]}}}
.act i svg{{width:24px;height:24px;fill:{C["activityBar.foreground"]}}}
.side{{width:236px;background:{sb};border-right:1px solid {C["sideBar.border"]};flex:none;color:{C["sideBar.foreground"]};font-size:13px}}
.sh{{padding:6px 16px;font-size:11px;letter-spacing:.4px;color:{C["sideBar.foreground"]};display:flex;justify-content:space-between}}
.sh.on{{color:{C["foreground"]};font-weight:600;position:relative}}
.sh.on:before{{content:"";position:absolute;left:0;top:5px;bottom:5px;width:2px;background:{C["focusBorder"]}}}
.tree{{padding:2px 0 10px 4px}}
.ti{{height:24px;line-height:24px;display:flex;align-items:center;white-space:pre;font-size:13px}}
.ti .box{{width:16px;height:16px;margin-right:6px;flex:none;border-radius:3px}}
.ti .f{{background:#C8AB6B;opacity:.85}}
.ti .g{{background:#8C8C8C;opacity:.5}} .ti:nth-child(4) .g, .ti:nth-child(5) .g{{background:#8FBFFF}}
.ti:nth-child(6) .g,.ti:nth-child(7) .g{{background:#73D697}}
.main{{flex:1;display:flex;flex-direction:column;min-width:0}}
.tabs{{height:35px;display:flex;flex:none;background:{C["editorGroupHeader.tabsBackground"]}}}
.tab{{padding:0 6px 0 12px;height:35px;display:flex;align-items:center;gap:8px;font-size:13px;color:{C["tab.inactiveForeground"]};border-right:1px solid {C["tab.border"]};position:relative}}
.tab.on{{background:{C["tab.activeBackground"]};color:{C["tab.activeForeground"]}}}
.tab.on:before{{content:"";position:absolute;left:0;right:0;top:0;height:1px;background:{C["tab.activeBorderTop"]}}}
.tab .x{{opacity:.5;font-size:16px;padding:0 2px}}
.tab .ci{{width:16px;height:16px;border-radius:3px;background:#519ABA}} .tab .ji{{width:16px;height:16px;border-radius:3px;background:#E5BA7D}}
.ed{{flex:1;display:flex;background:{C["editor.background"]};min-height:0}}
.gut{{padding-top:5px;flex:none;font-family:Consolas,"Microsoft YaHei",monospace;font-size:14px;line-height:22px}}
.cl{{height:22px;display:flex;white-space:pre}}
.ln{{width:58px;text-align:right;padding-right:24px;color:{C["editorLineNumber.foreground"]};flex:none;user-select:none}}
.ln.active{{color:{C["editorLineNumber.activeForeground"]}}}
.cl.hl .ln, .cl.hl .code{{background:{C["editor.lineHighlightBackground"]}}}
.code{{color:{TOK["plain"]};padding-right:20px}}
.mini{{width:96px;margin-left:auto;background:transparent;overflow:hidden;padding-top:5px}}
.ml{{height:4px;position:relative;margin-bottom:0}}
.ml i{{position:absolute;top:0;height:3px;opacity:.75;border-radius:1px}}
.status{{height:22px;flex:none;background:{C["statusBar.background"]};color:{C["statusBar.foreground"]};font-size:11.5px;display:flex;align-items:center;padding:0 8px;gap:14px}}
.status .r{{margin-left:auto;display:flex;gap:14px}}
</style></head><body><div class="win">
<div class="title"><div class="dots"><span style="background:#FF6161"></span><span style="background:#F9B25A"></span><span style="background:#41CB7E"></span></div>
<span class="crumb">{breadcrumb}<span class="sep">›</span><b>{active_tab}</b></span></div>
<div class="body">
<div class="act"><img src="../icon.png">
<i class="on"><svg viewBox="0 0 24 24"><path d="M4 3h6l2 2h8v2H4z M4 8h16l-2 13H6z"/></svg></i>
<i><svg viewBox="0 0 24 24"><path d="M10 2a8 8 0 1 0 4.9 14.3l5.4 5.4 1.4-1.4-5.4-5.4A8 8 0 0 0 10 2zm0 2a6 6 0 1 1 0 12 6 6 0 0 1 0-12z"/></svg></i>
<i><svg viewBox="0 0 24 24"><path d="M7 3a3 3 0 0 0-1 5.8v6.4a3 3 0 1 0 2 0V8.8A3 3 0 0 0 7 3zm10 0a3 3 0 0 0-1 5.8v6.4a3 3 0 1 0 2 0V8.8A3 3 0 0 0 17 3zm-5 5-2 2h1v2h2v-2h1z"/></svg></i>
<i><svg viewBox="0 0 24 24"><path d="M3 3h8v8H3zm10 0h8v8h-8zM3 13h8v8H3zm14-1v6h-6v-6z"/></svg></i>
</div>
<div class="side"><div class="sh on"><span>资源管理器</span><span>⋯</span></div>
<div class="ti" style="padding-left:4px;font-weight:600">VSCODE-GROK-DARK</div>
<div class="tree">{tree}</div>
<div class="sh" style="margin-top:12px"><span>大纲</span></div><div class="sh"><span>时间线</span></div></div>
<div class="main"><div class="tabs">
<div class="tab"><span class="ji"></span>vscode-grok-dark-color-theme.json<span class="x">×</span></div>
<div class="tab on"><span class="ci"></span>{active_tab}<span class="x" style="opacity:1">×</span></div>
</div>
<div class="ed"><div class="gut">{code}</div><div class="mini">{minimap}</div></div></div>
</div>
<div class="status"><span>⎇ main*</span><span>✓ 0 ⚠ 0</span><span class="r"><span>Ln {start + 14}, Col 5</span><span>Spaces: 4</span><span>UTF-8</span><span>{lang}</span><span>Prettier</span><span>⊗ Go Live</span></span></div>
</div></body></html>"""


C_SRC = '''#include <stdio.h>
#include <stdint.h>
#include "UserProgram.h"

#define BASE_SUB_CMD_SET_LAB_A0_B0  0x01

/* 协议子命令处理 */
unsigned char protocol_screen_items_deal(unsigned char subCmd, const unsigned char *pData, unsigned int dataLen,
                                         unsigned char *out, unsigned int *outLen)
{
    switch (subCmd)
    {
    case BASE_SUB_CMD_SET_LAB_A0_B0:
        break;

    default:
        return PROTOCOL_CMD_ACK_CMD_ERR;
    }

    return PROTOCOL_CMD_ACK_OK;
}

float panel_get_temperature(XP_csv_data_t *pRes)
{
    uint8_t themi_mv = 0;

    if (pRes->disp_value < 0 || pRes->disp_value > 1200)
    {
        return PROTOCOL_CMD_ACK_DATA_ERR;
    }
    themi_mv = (uint8_t)pRes->disp_value;

    return (float)((int)(themi_mv * 10.0f + 0.5f) / 10.0f);
}

void protocol_log(const char *fmt, ...)
{
    char buf[128];
    va_list args;

    va_start(args, fmt);
    vsnprintf(buf, sizeof(buf), fmt, args);
    va_end(args);

    ESP_LOGI("PROTO", "%s", buf);
}'''

TS_SRC = '''import { Theme } from "./theme";

/** 与 Grok Build Dark 一致的编辑器语法色 */
export interface Palette {
  function: string;
  type: string;
  keyword: string;
  string: string;
  number: string;
}

const GROK: Palette = {
  function: "#FF8750",
  type: "#ACCFFF",
  keyword: "#FF9690",
  string: "#AD90FF",
  number: "#FFACCB",
};

export function mergeTheme(base: Theme, grok: Palette): Theme {
  const colors = { ...base.colors };

  // 只替换代码窗口的字体颜色，工作台外观保持不变
  colors["editor.foreground"] = "#F5F5F5";
  colors["editor.background"] = base.colors["editor.background"];

  return {
    ...base,
    colors,
    tokenColors: grok.tokenColors,
    semanticTokenColors: grok.semanticTokenColors,
  } as Theme;
}'''

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


H = 840


def render(name, tokens, start, active_tab, breadcrumb, lang):
    html_path = os.path.join(ROOT, "scripts", f".{name}.html")
    png_path = os.path.join(ROOT, "images", f"{name}.png")
    global H
    vis = min(len(tokens), 752 // 22); H = 16 * 2 + 34 + 35 + 22 + 5 + vis * 22
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(window(tokens, start, active_tab, breadcrumb, lang, active_tab))
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                     f"--user-data-dir={os.path.join(ROOT, 'scripts', '.edge-profile')}",
                     "--force-device-scale-factor=2", f"--window-size=1400,{H}",
                     "--default-background-color=00000000",
                     f"--screenshot={png_path}", "file:///" + html_path.replace("\\", "/")],
                    check=True, capture_output=True, timeout=90)
    print("rendered", png_path, os.path.getsize(png_path), "bytes")


if __name__ == "__main__":
    render("preview-c", c_tokens(C_SRC), 2606, "protocol.c", "UserProgram <span class=\"sep\">›</span> source <span class=\"sep\">›</span> C", "C")
    render("preview-ts", ts_tokens(TS_SRC), 1, "theme.ts", "src <span class=\"sep\">›</span> themes", "TypeScript")
