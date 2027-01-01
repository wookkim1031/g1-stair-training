"""A small translator from a few LaTeX commands to MathML, which every browser draws itself. \\S \\A \\G \\N \\R{..} give the colours of the page."""
import re
GREEK = dict(alpha="α", beta="β", gamma="γ", delta="δ", Delta="Δ", eta="η", theta="θ", lambda_="λ", xi="ξ", rho="ρ", sigma="σ", phi="φ", omega="ω", pi="π", psi="ψ", kappa="κ", ell="ℓ")
OPS = dict(cdot="·", times="×", le="≤", ge="≥", approx="≈", to="→", partial="∂", nabla="∇", top="⊤", sim="∼", dots="…", pm="±", leftarrow="←", odot="⊙", norm="‖", inf="∞", quad=None)
COL = dict(S="state", A="act", G="ground", N="net", R="red")
FUN = {"exp", "max", "min", "clip", "tanh", "arcsin", "sin", "cos", "log", "sg"}
def math(src, display=True):
    tok = re.findall(r"\\[A-Za-z]+|\\.|[0-9]+(?:\.[0-9]+)?|\S| +", src); i = 0
    def skip():
        nonlocal i
        while i < len(tok) and not tok[i].strip(): i += 1
    def group():
        nonlocal i
        skip()
        if tok[i] == "{":
            i += 1; r = row("}"); i += 1; return r
        return atom()
    def raw():
        nonlocal i
        skip(); assert tok[i] == "{"; i += 1; s = ""
        while tok[i] != "}": s += tok[i]; i += 1
        i += 1; return s
    def atom():
        nonlocal i
        skip(); t = tok[i]; i += 1
        if t == "{": r = row("}"); i += 1; return r
        if t[0].isdigit(): return f"<mn>{t}</mn>"
        if t.isalpha(): return f"<mi>{t}</mi>"
        if t[0] == "\\":
            c = t[1:]
            if c in GREEK or c + "_" in GREEK: return f"<mi>{GREEK.get(c) or GREEK[c + '_']}</mi>"
            if c in COL: return f'<mrow style="color:var(--{COL[c]})">{group()}</mrow>'
            if c in FUN: return f'<mi mathvariant="normal">{c}</mi>' + ("<mspace width=\".17em\"/>" if c == "log" else "")
            if c == "frac": a = group(); return f"<mfrac><mrow>{a}</mrow><mrow>{group()}</mrow></mfrac>"
            if c == "hat": return f'<mover accent="true"><mrow>{group()}</mrow><mo>^</mo></mover>'
            if c == "dot": return f'<mover accent="true"><mrow>{group()}</mrow><mo>˙</mo></mover>'
            if c == "text": return f"<mtext>{raw()}</mtext>"
            if c == "sum": return '<mo largeop="true" movablelimits="false">∑</mo>'
            if c == "prod": return '<mo largeop="true" movablelimits="false">∏</mo>'
            if c == "quad": return '<mspace width="1.2em"/>'
            if c == ";": return '<mspace width=".4em"/>'
            if c == "mathcal": return f'<mi mathvariant="script">{raw()}</mi>'
            if c == ",": return '<mspace width=".25em"/>'
            if c == "left":
                skip(); a = tok[i]; i += 1; r = row("\\right"); i += 1; skip(); b = tok[i]; i += 1
                return f'<mrow><mo stretchy="true">{a}</mo>{r}<mo stretchy="true">{b}</mo></mrow>'
            if c in OPS: return f'<mo{" stretchy=\"false\"" if c == "norm" else ""}>{OPS[c]}</mo>'
            raise ValueError(t)
        if t == "-":
            k = i - 2
            while k >= 0 and not tok[k].strip(): k -= 1
            if k < 0 or tok[k] in ("=", "(", "[", ",", "{", "\\,", "\\le", "\\quad"): return '<mo form="prefix" lspace="0" rspace="0">−</mo>'
        return f'<mo{" stretchy=\"false\"" if t in "()[]|" else ""}>{"−" if t == "-" else {"<": "&lt;", ">": "&gt;"}.get(t, t)}</mo>'
    def row(end=None):
        nonlocal i
        out = []
        while True:
            skip()
            if i >= len(tok): assert end is None, src; break
            if tok[i] == end: break
            a = atom(); sub = sup = None
            while True:
                skip()
                if i < len(tok) and tok[i] == "_" and sub is None: i += 1; sub = f"<mrow>{group()}</mrow>"
                elif i < len(tok) and tok[i] == "^" and sup is None: i += 1; sup = f"<mrow>{group()}</mrow>"
                else: break
            big = "∑" in a[-12:] or "∏" in a[-12:]; a = a if a.count("<mo") + a.count("<mi") + a.count("<mn") < 2 else f"<mrow>{a}</mrow>"
            if sub and sup: a = f"<{'munderover' if big else 'msubsup'}>{a}{sub}{sup}</{'munderover' if big else 'msubsup'}>"
            elif sub: a = f"<{'munder' if big else 'msub'}>{a}{sub}</{'munder' if big else 'msub'}>"
            elif sup: a = f"<{'mover' if big else 'msup'}>{a}{sup}</{'mover' if big else 'msup'}>"
            out.append(a)
        return "".join(out)
    body = row()
    return f'<math xmlns="http://www.w3.org/1998/Math/MathML"{" display=\"block\"" if display else ""}><mrow>{body}</mrow></math>'
def fill(t):
    """$$..$$ on its own line becomes a formula in a box (parts between \\quad may wrap on a phone), $..$ a formula in the text."""
    t = re.sub(r"\$\$(.+?)\$\$", lambda m: '<div class="eq">' + "".join(f"<span>{math(p)}</span>" for p in m[1].split("\\quad")) + "</div>", t, flags=re.S)
    return re.sub(r"\$(.+?)\$", lambda m: math(m[1], False), t)
