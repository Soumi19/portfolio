"""Inline, self-contained artwork and interface icons."""
PATHS={
'mail':'<rect x="2.5" y="4.5" width="19" height="15" rx="3"/><path d="m3 6 9 7 9-7"/>',
'pin':'<path d="M20 10c0 5-8 12-8 12s-8-7-8-12a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.7"/>',
'grid':'<rect x="3" y="3" width="7" height="7" rx="1.4"/><rect x="14" y="3" width="7" height="7" rx="1.4"/><rect x="3" y="14" width="7" height="7" rx="1.4"/><rect x="14" y="14" width="7" height="7" rx="1.4"/>',
'file':'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6m-12 5h8m-8 4h6"/>',
'sun':'<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4m11.2 11.2L19 19M5 19l1.4-1.4M17.6 6.4 19 5"/>',
'moon':'<path d="M20.7 14A9 9 0 1 1 10 3.3c-2 7 3.7 12.7 10.7 10.7Z"/>',
'menu':'<path d="M3 6h18M3 12h18M3 18h18"/>',
'close':'<path d="m5 5 14 14M5 19 19 5"/>',
'search':'<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',
'phone':'<path d="M8 3H4c-1 0-2 1-1.8 2.5C3 14.3 9.9 21 19 22c1 .1 2-.7 2-2v-4l-5-2-2 2c-3-1.4-5-3.5-6-6l2-2Z"/>',
'copy':'<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 5V3H3v13h2"/>',
'pen':'<path d="M4 20 2 7l12-4 7 7-4 12Z M4 20l7-7M14 3l2-2 7 7-2 2"/><circle cx="12" cy="12" r="2"/>',
'chart':'<path d="M3 3v18h18M7 16v-4m6 4V7m6 9V4"/>',
'code':'<path d="m7 6-6 6 6 6M17 6l6 6-6 6M14 3l-4 18"/>',
'chat':'<path d="M21 11a9 9 0 0 1-13 8l-5 2 1.6-5.4A9 9 0 1 1 21 11Z"/><path d="M8 11h.1m3.9 0h.1m3.9 0h.1" stroke-width="2.5"/>',
'in':'<g fill="currentColor" stroke="none"><rect width="21" height="21" x="1.5" y="1.5" rx="2.2"/><path fill="var(--paper)" d="M5 9h3v10H5zm5 0h3v1.35C14 8.45 19.5 7.5 19.5 13.2V19h-3v-5c0-3.5-3.5-3.3-3.5 0v5h-3Z"/><circle fill="var(--paper)" cx="6.5" cy="6" r="1.7"/></g>',
'github':'<path fill="currentColor" stroke="none" d="M12 .8A11.48 11.48 0 0 0 8.37 23.17c.58.1.79-.24.79-.55l-.02-2.14c-3.2.69-3.87-1.36-3.87-1.36-.52-1.33-1.28-1.68-1.28-1.68-1.05-.72.08-.7.08-.7 1.15.08 1.76 1.19 1.76 1.19 1.03 1.76 2.7 1.25 3.36.95.11-.75.41-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.46.11-3.04 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.78 0c2.2-1.49 3.16-1.18 3.16-1.18.63 1.58.23 2.75.11 3.04.74.81 1.19 1.83 1.19 3.09 0 4.41-2.7 5.38-5.26 5.67.42.36.78 1.06.78 2.14l-.01 3.16c0 .31.2.66.79.55A11.48 11.48 0 0 0 12 .8Z"/>',
'medium':'<g fill="currentColor" stroke="none"><circle cx="6.6" cy="12" r="6.6"/><ellipse cx="17" cy="12" rx="3.3" ry="6.3"/><ellipse cx="22.6" cy="12" rx="1.25" ry="5.7"/></g>',
'whatsapp':'<path d="M4 17a10 10 0 1 1 3.2 3.2L2 22Z"/><path fill="currentColor" stroke="none" d="M8 6.5c-.8 0-1.8 1.4-1.8 2.6 0 3 5.1 8.6 9.1 8.1 1.6-.2 2.6-1.5 2.3-2.6l-3-1.5-1.4 1.5c-1.4-.6-3.4-2.5-3.8-3.7l1.1-1.5-1.2-2.9Z"/>'
}
def icon(name):
    return f'<svg class="ico i-{name}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" aria-hidden="true">{PATHS[name]}</svg>'

def portrait():
    # A fine line botanical drawing to frame the photograph.
    sprig='<svg class="sprig" viewBox="0 0 195 330" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><path d="M10 323C127 224 60 139 157 22"/>'
    for x,y,angle,k in [(117,82,23,.84),(102,117,-17,.93),(94,143,52,1.18),(89,176,-40,1.09),(85,205,52,1.32),(76,240,66,1.26),(50,278,79,1.06)]:
        sprig+=f'<g transform="translate({x} {y}) rotate({angle}) scale({k})"><path fill="var(--leaf)" d="M0 0Q-21-34 8-74Q19-19 0 0Z"/><path d="M0 0Q-2-40 8-74M0-16l7-14m-7 4-6-17m7 7 7-14M2-45l-3-8" stroke-width=".88"/></g>'
    sprig+='</svg>'
    return '''<div class="portrait">
    <div class="halo"></div>'''+sprig+'''
    <div class="frame"><img src="@/images/soumi-ganguly.webp" alt="Soumi Ganguly in a black blazer and glasses" width="1052" height="1080" fetchpriority="high"></div>
    <svg class="glints" viewBox="0 0 102 102" aria-hidden="true"><g fill="currentColor"><path d="M35 10Q36 46 62 48Q36 49 35 86Q32 49 7 48Q32 46 35 10Z"/><path d="M75 0Q76 18 91 19Q76 20 75 39Q73 20 61 19Q73 18 75 0Z"/></g></svg>
    <svg class="seal" viewBox="0 0 130 130" aria-hidden="true">
    <defs><path id="ring" d="M65 65m-46,0a46,46 0 1,1 92,0a46,46 0 1,1 -92,0"/></defs>
    <circle cx="65" cy="65" r="64" fill="#104e42"/><circle cx="65" cy="65" r="59" fill="none" stroke="#decb9a" stroke-width=".7"/>
    <text fill="#fffaf0" font-size="11.7" font-weight="600" letter-spacing="2.2"><textPath href="#ring" textLength="288">WRITING ✦ DATA ✦ DEVELOPMENT ✦ </textPath></text>
    <g transform="rotate(42 65 65)" stroke="#f3ce87" fill="none" stroke-width="2" stroke-linejoin="round"><path d="M54 50h22l7 17-18 26-18-26Z"/><path d="M52 49v-7h26v7Zm13 44V71"/><circle cx="65" cy="67" r="4"/></g></svg></div>'''
