"""Write ../ResponseToReviewers2.txt: the response letter as plain text.

The journal asks for the response in an HTML box, so it must be pasteable
without LaTeX markup. Usage: python make_response_txt.py  (from anywhere)
"""

import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "reviewreport2.tex")
OUT = os.path.join(HERE, "..", "ResponseToReviewers2.txt")
WIDTH = 78


def strip_markup(s):
    """Reduce the LaTeX of one paragraph to plain text."""
    # quotes and spacing
    s = s.replace("``", '"').replace("''", '"')
    s = s.replace("\\,", " ").replace("~", " ")
    # inline math used in the letter is simple: $T=0.1$, $B_{\mathrm{c}}$
    s = re.sub(r"\$([^$]*)\$", r"\1", s)
    s = s.replace(r"\mathrm", "").replace("_", "")
    # links: keep the display text, which already spells out the DOI or URL
    href = re.compile(r"\\href\{[^{}]*\}\{([^{}]*)\}")
    while href.search(s):
        s = href.sub(lambda m: " " + m.group(1) + " ", s)
    # one-argument text macros, innermost first. The spaces matter: without
    # them "\\Large\\textbf{Response}" collapses to "\\LargeResponse", and the
    # macro-stripping pass below would eat the word with the macro.
    pat = re.compile(
        r"\\(emph|textbf|textit|texttt|textcolor|mbox|text)\*?"
        r"(?:\{[^{}]*\})?\{([^{}]*)\}"
    )
    while pat.search(s):
        s = pat.sub(lambda m: " " + m.group(2) + " ", s)
    # leftover braces from nested groups
    s = re.sub(r"\{([^{}]*)\}", r"\1", s)
    # escaped characters
    for a, b in (
        (r"\%", "%"),
        (r"\&", "&"),
        (r"\#", "#"),
        (r"\_", "_"),
        (r"\$", "$"),
        (r"\{", "{"),
        (r"\}", "}"),
    ):
        s = s.replace(a, b)
    # spacing commands that leave nothing behind
    s = re.sub(
        r"\\(medskip|smallskip|bigskip|noindent|par|clearpage"
        r"|newpage|centering|itshape|large|Large|normalsize)\b",
        "",
        s,
    )
    s = re.sub(r"\\\\(\[[^\]]*\])?", "\n", s)
    s = re.sub(r"\\[A-Za-z]+\*?", " ", s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" ([.,;:)%])", r"\1", s)  # padding left by macros
    s = re.sub(r"\( ", "(", s)
    return s.strip()


def wrap(s, indent=""):
    out = []
    for para in s.split("\n"):
        para = para.strip()
        if not para:
            continue
        line = indent
        for word in para.split():
            if len(line) + len(word) + 1 > WIDTH and line.strip():
                out.append(line.rstrip())
                line = indent + word + " "
            else:
                line += word + " "
        out.append(line.rstrip())
    return "\n".join(out)


def main():
    src = io.open(SRC, encoding="utf-8").read()
    body = src[
        src.index(r"\begin{document}")
        + len(r"\begin{document}") : src.index(r"\end{document}")
    ]
    body = re.sub(r"(?m)^\s*%.*$", "", body)  # comment lines
    out, n = [], 0

    # front matter, before the first section
    head, _, rest = body.partition(r"\section")
    for chunk in re.split(r"\n\s*\n", head):
        txt = strip_markup(chunk)
        if txt:
            out.append(wrap(txt))
            out.append("")

    for sec in ("\\section" + rest).split(r"\section"):
        if not sec.strip():
            continue
        title, _, content = sec.partition("\n")
        title = strip_markup(title)
        out.append("=" * WIDTH)
        out.append(title.upper())
        out.append("=" * WIDTH)
        out.append("")
        n = 0
        for chunk in re.split(r"\n\s*\n", content):
            raw = chunk.strip()
            if not raw:
                continue
            if raw.startswith(r"\comment"):
                n += 1
                inner = raw[raw.index("{") + 1 : raw.rindex("}")]
                for i, part in enumerate(inner.split(r"\par\smallskip")):
                    txt = strip_markup(part)
                    if not txt:
                        continue
                    label = "Comment %d: " % n if i == 0 else ""
                    out.append(wrap(label + txt))
                    out.append("")
                continue
            lead = ""
            if raw.startswith(r"\response"):
                lead, raw = "Response: ", raw[len(r"\response") :]
            elif raw.startswith(r"\action"):
                lead, raw = "Action taken: ", raw[len(r"\action") :]
            txt = strip_markup(raw)
            if txt:
                out.append(wrap(lead + txt))
                out.append("")

    text = "\n".join(out).rstrip() + "\n"
    text = re.sub(r"\n{3,}", "\n\n", text)
    io.open(OUT, "w", encoding="utf-8").write(text)
    print("wrote", os.path.normpath(OUT), "(%d lines)" % text.count("\n"))


if __name__ == "__main__":
    main()
