import re

NUM = re.compile(
    r"([-+]?)\s*(\d+(?:,\d{3})*(?:\.\d*)?|\.\d+)"
    r"(?:\s*[eE]\s*([-+]?\d+)|\s*(?:×|x|\*|\\times|\\cdot)\s*10\s*\^\s*\{?\s*([-+]?\d+)\s*\}?)?"
)


def boxed(text):
    i = text.rfind("\\boxed{")
    if i < 0:
        return None
    j, depth = i + 7, 1
    while j < len(text) and depth:
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        j += 1
    return text[i + 7:j - 1]


def final(text):
    if not text:
        return None
    hits = re.findall(r"ANSWER\s*[:：]\s*\**\s*(.+)", text, re.I)
    if hits:
        return hits[-1].strip()
    return boxed(text)


def clean(s):
    s = s.replace("−", "-").replace("–", "-").replace("$", "").replace("\\,", "").replace("\\!", "")
    s = re.sub(r"\\(?:text|mathrm|operatorname)\{([^}]*)\}", r" \1 ", s)
    s = s.replace("\\left", "").replace("\\right", "")
    return s


def number(s):
    if s is None:
        return None
    s = clean(s)
    if "=" in s:
        s = s.rsplit("=", 1)[1]
    frac = re.search(r"\\d?frac\{([^}]*)\}\{([^}]*)\}", s)
    if frac:
        a, b = number(frac.group(1)), number(frac.group(2))
        if a is not None and b:
            return a / b
    ratio = re.match(r"\s*([-+]?\s*\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)(?![\d.])", s)
    if ratio and float(ratio.group(2)):
        return float(ratio.group(1).replace(" ", "")) / float(ratio.group(2))
    m = NUM.search(s)
    if not m:
        return None
    sign, body, e1, e2 = m.groups()
    try:
        x = float(body.replace(",", ""))
    except ValueError:
        return None
    e = e1 or e2
    if e:
        x *= 10 ** int(e)
    return -x if sign == "-" else x


def letter(s, n):
    if s is None:
        return None
    s = clean(s).strip().strip("*").strip()
    valid = "".join(chr(65 + i) for i in range(n))
    m = re.match(rf"\(?\s*([{valid}])\s*\)?(?:[\s.:,)]|$)", s)
    if m:
        return m.group(1)
    m = re.search(rf"\b([{valid}])\b", s)
    return m.group(1) if m else None


def grade(p, text):
    ans = final(text)
    if p["kind"] == "mc":
        pred = letter(ans, len(p["choices"]))
        return pred, pred == p["answer"]
    pred = number(ans)
    if pred is None:
        return None, False
    if p["kind"] == "int":
        return pred, abs(pred - p["answer"]) < 1e-9
    a = p["answer"]
    if p.get("absolute"):
        pred, a = abs(pred), abs(a)
    return pred, abs(pred - a) <= max(p["rtol"] * abs(a), p["atol"])
