"""Colour-blind safety of the theme colours (package 67, design addendum 1, item 12): pure numbers, no Qt.

simulate(color, kind): how a colour looks with protanopia / deuteranopia / tritanopia: the matrices of Machado, Oliveira
and Fernandes 2009 (severity 1.0) on LINEAR light, clipped to the screen.
delta_e(a, b): CIEDE2000 between two #rrggbb colours (D65). About 1 = hardly seen, below ~10 = easy to mix up.
closest(theme, tokens, kind): every pair of the tokens with its distance AFTER the simulation, the closest first.
marks(schema): token -> (label key, sign): what stands beside the colour, so that colour is never the only sign.
unmarked(pairs, marks): the pairs whose two colours cannot be told apart without seeing the colour (no label or no sign,
or the same ones): must stay empty for the shipped themes (test_p67a). A close pair is REPORTED, not repainted.
"""
import math

from wp.theme import contrast as ct

NORMAL = "normal"
KINDS = {
    "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}
LOW_LINEAR = 0.0031308                 # sRGB encoding (IEC 61966-2-1)
TO_XYZ = ((0.4124564, 0.3575761, 0.1804375), (0.2126729, 0.7151522, 0.0721750), (0.0193339, 0.1191920, 0.9503041))
WHITE_D65 = (0.95047, 1.0, 1.08883)
LAB_DELTA = 6.0 / 29.0
LAB_SHIFT = 4.0 / 29.0
G7 = 25.0 ** 7                         # CIEDE2000 (Sharma, Wu, Dalal 2005)
PLACES = 1
CLOSE = 10.0                           # below this distance a pair is called close in the report
GROUPS = {"resources": ("hp", "balance", "mana", "spirit", "comfort", "pool", "temp_hp", "pain"),
          "ac": ("ac_base", "ac_armor", "ac_shield", "ac_natural", "ac_deflection", "ac_dodge", "ac_size", "ac_insight",
                 "ac_morale", "ac_luck", "ac_competence", "ac_circumstance", "ac_flat"),
          "statuses": ("status_class", "status_race", "status_item", "status_feat", "status_stance", "status_spells",
                       "status_ability", "status_quirk", "status_injury", "status_training", "status_template",
                       "status_mechanics", "status_other", "status_basic", "status_own")}


def _mul(matrix, v):
    return tuple(sum(m * x for m, x in zip(row, v)) for row in matrix)


def _linear(color):
    return tuple(ct.linear(c) for c in ct.channels(color))


def _encode(c):
    c = min(1.0, max(0.0, c))
    return ct.LOW_DIVISOR * c if c <= LOW_LINEAR else (1 + ct.GAMMA_OFFSET) * c ** (1 / ct.GAMMA) - ct.GAMMA_OFFSET


def simulate(color, kind):
    """#rrggbb as a person with this colour vision sees it ("normal" = unchanged)."""
    if kind == NORMAL:
        return color.lower()
    return ct.hex_of(_encode(c) * ct.CHANNEL_MAX for c in _mul(KINDS[kind], _linear(color)))


def lab(color):
    def f(t):
        return t ** (1 / 3) if t > LAB_DELTA ** 3 else t / (3 * LAB_DELTA ** 2) + LAB_SHIFT
    x, y, z = (f(v / w) for v, w in zip(_mul(TO_XYZ, _linear(color)), WHITE_D65))
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def ciede2000(one, two):
    """The distance of two Lab colours (the formula of the standard, weights 1)."""
    (l1, a1, b1), (l2, a2, b2) = one, two
    mean7 = ((math.hypot(a1, b1) + math.hypot(a2, b2)) / 2) ** 7
    g = (1 - math.sqrt(mean7 / (mean7 + G7))) / 2
    a1, a2 = a1 * (1 + g), a2 * (1 + g)
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    h1, h2 = (math.degrees(math.atan2(b, a)) % 360 if a or b else 0.0 for a, b in ((a1, b1), (a2, b2)))
    dh, total = h2 - h1, h1 + h2
    if not c1 * c2:
        dh, mean_h = 0.0, total
    elif abs(dh) <= 180:
        mean_h = total / 2
    else:
        dh += 360 if dh < 0 else -360
        mean_h = (total + (360 if total < 360 else -360)) / 2
    d_h = 2 * math.sqrt(c1 * c2) * math.sin(math.radians(dh / 2))
    mean_l, mean_c = (l1 + l2) / 2, (c1 + c2) / 2
    t = (1 - 0.17 * math.cos(math.radians(mean_h - 30)) + 0.24 * math.cos(math.radians(2 * mean_h))
         + 0.32 * math.cos(math.radians(3 * mean_h + 6)) - 0.20 * math.cos(math.radians(4 * mean_h - 63)))
    s_l = 1 + 0.015 * (mean_l - 50) ** 2 / math.sqrt(20 + (mean_l - 50) ** 2)
    s_c, s_h = 1 + 0.045 * mean_c, 1 + 0.015 * mean_c * t
    turn = math.radians(60 * math.exp(-(((mean_h - 275) / 25) ** 2)))
    r_t = -2 * math.sqrt(mean_c ** 7 / (mean_c ** 7 + G7)) * math.sin(turn)
    x, y, z = (l2 - l1) / s_l, (c2 - c1) / s_c, d_h / s_h
    return math.sqrt(x * x + y * y + z * z + r_t * y * z)


def delta_e(a, b):
    return ciede2000(lab(a), lab(b))


def closest(theme, tokens, kind):
    """((distance, token, token), ...), the closest pair first."""
    seen = {t: lab(simulate(theme["colors"][t], kind)) for t in tokens}
    out = [(round(ciede2000(seen[a], seen[b]), PLACES), a, b) for i, a in enumerate(tokens) for b in tokens[i + 1:]]
    return tuple(sorted(out))


def marks(schema):
    return {k: tuple(v) for k, v in schema["marks"].items()}


def unmarked(pairs, signs):
    out = []
    for _d, a, b in pairs:
        (la, sa), (lb, sb) = signs.get(a, ("", "")), signs.get(b, ("", ""))
        if not (la and lb and sa and sb) or la == lb or sa == sb:
            out.append((a, b))
    return tuple(out)
