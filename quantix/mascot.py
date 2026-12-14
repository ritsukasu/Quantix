import reflex as rx

_SVG = """<svg class="qb" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 260" role="img" aria-label="Qubie, the Quantix parcel mascot, waving and holding a heart">
  <ellipse class="qb-shadow" cx="130" cy="242" rx="70" ry="9" fill="#0a0a0a" opacity=".1"/>
  <g class="qb-spark qb-s1" fill="#ffd54a"><path d="M42 58l4 10 10 4-10 4-4 10-4-10-10-4 10-4z"/></g>
  <g class="qb-spark qb-s2" fill="#ffd54a"><path d="M222 74l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/></g>
  <g class="qb-spark qb-s3" fill="#14c777"><path d="M226 196l3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/></g>
  <g class="qb-spark qb-s4" fill="#14c777"><path d="M34 190l2.5 6 6 2.5-6 2.5-2.5 6-2.5-6-6-2.5 6-2.5z"/></g>
  <g class="qb-body"><g transform="rotate(-6 130 150)">
    <ellipse cx="97" cy="222" rx="17" ry="10" fill="#0a0a0a"/><ellipse cx="163" cy="222" rx="17" ry="10" fill="#0a0a0a"/>
    <path d="M130 70V50" stroke="#0a0a0a" stroke-width="6" stroke-linecap="round"/>
    <circle cx="130" cy="38" r="13" fill="#14c777" stroke="#0a0a0a" stroke-width="5"/>
    <path d="M124 32l12 12M136 32l-12 12" stroke="#fff" stroke-width="4" stroke-linecap="round"/>
    <g class="qb-arm"><path d="M62 150C44 138 36 120 34 100" fill="none" stroke="#0a0a0a" stroke-width="7" stroke-linecap="round"/>
    <circle cx="33" cy="90" r="11" fill="#fff" stroke="#0a0a0a" stroke-width="5"/></g>
    <path d="M198 154c14 4 22 4 28-2" fill="none" stroke="#0a0a0a" stroke-width="7" stroke-linecap="round"/>
    <path class="qb-heart" d="M232 128c-5-9-19-4-15 6 2 5 15 13 15 13s13-8 15-13c4-10-10-15-15-6z" fill="#14c777" stroke="#0a0a0a" stroke-width="5" stroke-linejoin="round" transform="translate(-9 6)"/>
    <rect x="58" y="70" width="144" height="150" rx="36" fill="#fff" stroke="#0a0a0a" stroke-width="7"/>
    <path d="M58 106h144" stroke="#0a0a0a" stroke-width="6"/>
    <rect x="112" y="70" width="36" height="36" fill="#14c777" stroke="#0a0a0a" stroke-width="6"/>
    <g class="qb-eye"><ellipse cx="97" cy="150" rx="15" ry="19" fill="#0a0a0a"/><circle cx="102" cy="142" r="6" fill="#fff"/><circle cx="92" cy="157" r="3" fill="#fff"/></g>
    <g class="qb-eye"><ellipse cx="163" cy="150" rx="15" ry="19" fill="#0a0a0a"/><circle cx="168" cy="142" r="6" fill="#fff"/><circle cx="158" cy="157" r="3" fill="#fff"/></g>
    <ellipse cx="76" cy="178" rx="11" ry="7" fill="#ff8fa3" opacity=".75"/><ellipse cx="184" cy="178" rx="11" ry="7" fill="#ff8fa3" opacity=".75"/>
    <path d="M116 176q7 10 14 0q7 10 14 0" fill="none" stroke="#0a0a0a" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  </g></g>
</svg>"""


def qubie(extra: str = "") -> rx.Component:
    return rx.box(
        rx.html(_SVG), class_name=f"qubie {extra}".strip(), aria_hidden="false"
    )


_INNER = _SVG.split(">", 1)[1].rsplit("</svg>", 1)[0]

_PROPS = """
  <g class="qb-prop qb-p1" stroke="#0a0a0a" stroke-width="5" stroke-linejoin="round">
    <rect x="6" y="196" width="92" height="48" rx="10" fill="#fff"/>
    <rect x="42" y="196" width="20" height="48" fill="#14c777"/>
    <rect x="22" y="154" width="60" height="42" rx="9" fill="#fff"/>
    <rect x="42" y="154" width="20" height="42" fill="#14c777"/>
  </g>
  <g class="qb-prop qb-p2" stroke="#0a0a0a" stroke-width="5" stroke-linejoin="round">
    <path d="M356 54h66a12 12 0 0 1 12 12v30a12 12 0 0 1-12 12h-40l-16 14v-14h-10a12 12 0 0 1-12-12V66a12 12 0 0 1 12-12z" fill="#fff"/>
    <circle cx="372" cy="81" r="4" fill="#0a0a0a" stroke="none"/><circle cx="389" cy="81" r="4" fill="#0a0a0a" stroke="none"/><circle cx="406" cy="81" r="4" fill="#0a0a0a" stroke="none"/>
  </g>
  <g class="qb-prop qb-p3">
    <circle cx="392" cy="176" r="26" fill="#14c777" stroke="#0a0a0a" stroke-width="5"/>
    <path d="M380 177l9 9 16-18" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
"""

_SCENE = (
    '<svg class="qb qb-scene" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 260" role="img" '
    'aria-label="Qubie waving beside parcels, a chat bubble and a confirmed tick">'
    + _PROPS
    + '<svg x="90" y="0" width="260" height="260" viewBox="0 0 260 260" overflow="visible">'
    + _INNER
    + "</svg></svg>"
)


def qubie_scene(extra: str = "") -> rx.Component:
    return rx.box(
        rx.html(_SCENE), class_name=f"qubie {extra}".strip(), aria_hidden="false"
    )
