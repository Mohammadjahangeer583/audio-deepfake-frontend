"""
Multi-Layered Audio Deepfake Detection & Behavioral Intelligence Platform
Streamlit frontend (prototype ka same-to-same version)

Run:  streamlit run app.py
"""
import io
import re
import time
import wave

import numpy as np
import streamlit as st

st.set_page_config(
    page_title="Audio Deepfake Detection Platform",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ----------------------------------------------------------------------------
# 1. DATA  (yahan baad mein apne real models ka output lagana hai)
# ----------------------------------------------------------------------------
SAMPLE_NAME = "voice_note_12_nov.wav"

MODULES = [
    dict(key="deepfake", n=1, icon="mic", title="Spoken Voice Deepfake Detection",
         q="Is the voice AI-made?", short="Module 1"),
    dict(key="replay", n=2, icon="volume", title="Liveness & Replay Attack Detection",
         q="Was it played back from a speaker?", short="Module 2"),
    dict(key="tamper", n=3, icon="scissors", title="Audio Tampering & Manipulation Detection",
         q="Was it cut, spliced or edited?", short="Module 3"),
    dict(key="emotion", n=4, icon="smile", title="Speech Emotion Recognition",
         q="How does the speaker sound?", short="Module 4"),
]

RISK = {
    "low": ("#3DDC97", "rgba(61,220,151,.14)", "Low risk"),
    "medium": ("#FFB547", "rgba(255,181,71,.14)", "Medium risk"),
    "high": ("#FF5D6C", "rgba(255,93,108,.14)", "High risk"),
}


def run_analysis(audio_bytes, filename):
    """
    >>> YAHAN APNE REAL MODELS CALL KARO <<<
    Abhi ye prototype wale fixed (mock) numbers return karta hai.
    Baad mein yahan model1(audio), model2(audio)... lagao aur same dict return karo.
    """
    return {
        "file": filename,
        "duration": 12.4,
        "analyzed_on": "13 Nov 2026",
        "verdict": "Suspicious",
        "confidence": 71,
        "triggered_by": "Liveness & Replay Attack Detection",
        "summary": ("Strong signs of replay, but no clear sign of an AI-made voice. "
                    "Review the Liveness & Replay Attack Detection evidence before "
                    "trusting this recording."),
        "deepfake": {"score": 12, "risk": "low", "text": "Authenticity verdict: likely genuine voice",
                     "segments": [.30, .42, .38, .20, .16, .33, .42, .35, .17, .19, .36, .43, .31, .14]},
        "replay": {"score": 81, "risk": "high", "text": "Liveness status: likely replayed",
                   "clues": [("Room echo does not match a close microphone", 3),
                             ("Low frequencies weaker than normal speech", 3),
                             ("Speaker hum and noise floor", 2)]},
        "tamper": {"score": 35, "risk": "medium", "text": "Tampering regions: 2 found",
                   "regions": [(3.2, 3.9, "Possible splice", 58), (8.1, 8.6, "Possible copy-move", 44)]},
        "emotion": {"top": "Calm / Neutral", "top_pct": 58,
                    "groups": [("Calm / Neutral", 58), ("Positive", 11), ("Distressed", 17), ("Agitated", 14)]},
    }


# ----------------------------------------------------------------------------
# 2. STYLE
# ----------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Sora:wght@500;600;700&display=swap');

#MainMenu, header[data-testid="stHeader"], footer, [data-testid="stToolbar"],
[data-testid="stSidebar"], [data-testid="collapsedControl"] {display:none !important;}

.stApp{
  background:
    radial-gradient(800px 800px at 2% -8%, rgba(91,140,255,.10), rgba(91,140,255,0) 68%),
    #060A14;
  color:#EAF0FA; font-family:'Inter',system-ui,sans-serif;
}
.block-container{max-width:1280px !important; padding:1.2rem 2.5rem 3rem !important;}
h1,h2,h3,.dsp{font-family:'Sora',sans-serif !important; letter-spacing:-.02em; margin:0; padding:0;}
p{margin:0}

/* ---------- generic building blocks ---------- */
.glass{background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.09);border-radius:18px;box-sizing:border-box;}
.card{background:#0e131d;border:1px solid rgba(255,255,255,.09);border-radius:20px;padding:22px 24px;box-sizing:border-box;}
.muted{color:#8FA0BA}
.lbl{font-size:13px;color:#8FA0BA}
.row{display:flex;align-items:center}
.col{display:flex;flex-direction:column}
.gt{color:#8FB0FF}
.ibox{width:44px;height:44px;border-radius:12px;background:rgba(108,147,255,.12);border:1px solid rgba(108,147,255,.30);
      display:flex;align-items:center;justify-content:center;color:#5EEAD4;flex-shrink:0}
.chip{display:inline-block;padding:4px 11px;border-radius:999px;font-size:12px;font-weight:600;white-space:nowrap}
.pill{display:inline-block;padding:3px 10px;border-radius:999px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.05);font-size:11px;color:#B7C4DA;font-weight:600}
.bar{position:relative;height:8px;border-radius:4px;background:rgba(255,255,255,.08)}
.bar>div{height:8px;border-radius:4px}
.bar>i{position:absolute;top:-4px;width:1px;height:16px;background:#7C8AA3}
.big{font-family:'Sora',sans-serif;font-weight:700;letter-spacing:-.02em}
.hr{height:1px;background:rgba(255,255,255,.07)}

/* ---------- streamlit buttons ---------- */
.stButton>button{border-radius:12px;font-weight:600;font-size:15px;padding:.7rem 1.4rem;font-family:'Inter',sans-serif;transition:.15s;}
.stButton>button[kind="primary"], .stButton>button[data-testid="stBaseButton-primary"]{
  background:#6C93FF !important;color:#06101A !important;border:0 !important;}
.stButton>button[kind="primary"]:hover{filter:brightness(1.08);transform:translateY(-1px)}
.stButton>button[kind="secondary"], .stButton>button[data-testid="stBaseButton-secondary"]{
  background:rgba(255,255,255,.03) !important;color:#EAF0FA !important;border:1px solid rgba(255,255,255,.2) !important;}
.stButton>button[kind="secondary"]:hover{background:rgba(255,255,255,.08) !important}

.stMarkdown h1,.stMarkdown h2,.stMarkdown h3{padding:0 !important}
.stButton>button p{font-weight:600;font-size:15px}
.stApp .st-key-tabs .stButton>button p{font-size:12.5px;font-weight:500;white-space:nowrap}
.stApp .st-key-back .stButton>button p{font-weight:400;font-size:14px}
[data-testid="stFileUploader"] section button{background:rgba(255,255,255,.08) !important;color:#EAF0FA !important;border:1px solid rgba(255,255,255,.2) !important}
[data-testid="stFileUploader"] section button *{color:#EAF0FA !important}
.stApp [class*="st-key-view_"] .stButton>button{background:none !important;border:0 !important;color:#5EEAD4 !important;padding:.2rem 0 !important}
.stApp [class*="st-key-view_"] .stButton>button p{font-size:14px !important}
.stApp .st-key-view_emotion .stButton>button{color:#C4A8FF !important}
/* poora card clickable: transparent button card ke upar */
[class*="st-key-card_"]{position:relative}
[class*="st-key-card_"] [class*="st-key-open_"]{position:absolute;inset:0;z-index:5;margin:0;width:100% !important}
[class*="st-key-card_"] [class*="st-key-open_"] .stButton{height:100%;width:100%}
.stApp [class*="st-key-card_"] [class*="st-key-open_"] .stButton>button{width:100%;height:100%;opacity:0;cursor:pointer;border-radius:20px}
[class*="st-key-card_"]:hover .card, [class*="st-key-card_"]:hover .dashed{border-color:rgba(94,234,212,.45)}
.card, .dashed{transition:border-color .15s}
/* logo click */
.st-key-logo{position:relative}
.st-key-logo_btn{position:absolute;top:0;left:0;height:44px !important;z-index:5;margin:0}
.st-key-logo_btn .stButton{height:44px;width:100%}
.stApp .st-key-logo_btn .stButton>button{width:100%;height:44px;min-height:44px;opacity:0;cursor:pointer;padding:0}
/* back link */
.stApp .st-key-back .stButton>button{background:none !important;border:0 !important;color:#9FB0C9 !important;font-weight:400;padding:0 !important;justify-content:flex-start}
.stApp .st-key-back .stButton>button:hover{color:#fff !important}

/* module tab bar */
.st-key-tabs{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.09);border-radius:14px;padding:5px !important;}
.st-key-tabs [data-testid="stHorizontalBlock"]{gap:4px}
.stApp .st-key-tabs .stButton>button{background:none !important;border:0 !important;color:#8FA0BA !important;font-size:12.5px !important;font-weight:500;padding:.55rem .4rem !important;border-radius:9px !important;width:100%}
.stApp .st-key-tabs .stButton>button:hover{color:#fff !important;background:rgba(255,255,255,.05) !important}
.stApp [class*="st-key-tabon"] .stButton>button{background:rgba(255,255,255,.10) !important;color:#fff !important}

/* upload dropzone */
.st-key-drop{border:1.5px dashed rgba(108,147,255,.40);border-radius:22px;
  background:rgba(255,255,255,.02);padding:34px 28px 24px !important;}
[data-testid="stFileUploader"] section{background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.14);border-radius:14px;}
[data-testid="stFileUploader"] small, [data-testid="stFileUploader"] span{color:#9FB0C9 !important}
[data-testid="stFileUploader"] button{border-radius:10px}

/* final call to action */
.st-key-cta{border:1px solid rgba(255,255,255,.09);border-radius:22px;padding:70px 20px 56px !important;
  background:rgba(255,255,255,.02);position:relative;overflow:hidden}
.st-key-cta .stButton{display:flex;justify-content:center}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# 3. SMALL HELPERS
# ----------------------------------------------------------------------------
def H(html: str):
    """Markdown ko HTML ko code-block na samajhne dene ke liye saari whitespace/newlines flatten karta hai."""
    st.markdown(re.sub(r"\s*\n\s*", " ", html).strip(), unsafe_allow_html=True)


ICONS = {
    "mic": '<path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/>',
    "volume": '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/>',
    "scissors": '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><line x1="20" y1="4" x2="8.12" y2="15.88"/><line x1="14.47" y1="14.48" x2="20" y2="20"/><line x1="8.12" y1="8.12" x2="12" y2="12"/>',
    "smile": '<circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2"/><line x1="9" y1="9" x2="9.01" y2="9"/><line x1="15" y1="9" x2="15.01" y2="9"/>',
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "arrow": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "up": '<line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/>',
}


def icon(name, size=18, color="currentColor"):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def logo(size=38):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 40 40">'
            '<rect width="40" height="40" rx="11" fill="#6C93FF"/>'
            '<g stroke="#06101A" stroke-width="2.4" stroke-linecap="round">'
            '<line x1="11" y1="17" x2="11" y2="23"/><line x1="16" y1="12" x2="16" y2="28"/>'
            '<line x1="21" y1="15" x2="21" y2="25"/><line x1="26" y1="9" x2="26" y2="31"/>'
            '<line x1="31" y1="17" x2="31" y2="23"/></g></svg>')


def wave_heights(n, seed=3, lo=10, hi=38):
    rng = np.random.default_rng(seed)
    i = np.arange(n)
    base = 0.5 + 0.5 * np.sin(i * 0.37) * np.sin(i * 0.11 + 1)
    return (lo + (hi - lo) * (0.35 * base + 0.65 * rng.random(n))).astype(int)


def wave_bars(n=80, height=46, regions=(), total=12.4, hl="#FFB547", base="rgba(255,255,255,.22)", seed=3, gap=3):
    hs = wave_heights(n, seed, 12, height - 8)
    out = [f'<div style="height:{height}px;display:flex;align-items:center;gap:{gap}px">']
    for i, h in enumerate(hs):
        t = (i + .5) / n * total
        on = any(a <= t <= b for a, b in regions)
        out.append(f'<div style="flex:1;height:{h}px;border-radius:3px;background:{hl if on else base}"></div>')
    out.append("</div>")
    return "".join(out)


def score_bar(pct, color, marker=50):
    return f'<div class="bar"><div style="width:{pct}%;background:{color}"></div><i style="left:{marker}%"></i></div>'


def risk_chip(risk):
    c, bg, label = RISK[risk]
    return f'<span class="chip" style="background:{bg};color:{c}">{label}</span>'


def heatmap_svg(rows=16, cols=32, height=308, seed=7, radius_px=14):
    rng = np.random.default_rng(seed)
    g = rng.random((rows, cols))
    k = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], float)
    k /= k.sum()
    for _ in range(2):
        p = np.pad(g, 1, mode="edge")
        g = sum(k[a, b] * p[a:a + rows, b:b + cols] for a in range(3) for b in range(3))
    g = (g - g.min()) / (g.max() - g.min())
    g *= (1.25 - 0.85 * np.linspace(0, 1, rows))[:, None]
    g = np.clip(g, 0, 1)

    def color(v):
        stops = [(0, (8, 14, 40)), (.55, (44, 78, 190)), (1, (96, 205, 228))]
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if v <= b:
                t = (v - a) / (b - a)
                return "rgb(%d,%d,%d)" % tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))
        return "rgb(96,205,228)"

    cells = "".join(f'<rect x="{c}" y="{r}" width="1.02" height="1.02" fill="{color(g[r, c])}"/>'
                    for r in range(rows) for c in range(cols))
    return (f'<svg width="100%" height="{height}" viewBox="0 0 {cols} {rows}" preserveAspectRatio="none" '
            f'style="border-radius:{radius_px}px;display:block">{cells}</svg>')


def axis(labels):
    spans = "".join(f"<span>{x}</span>" for x in labels)
    return f'<div class="row muted" style="justify-content:space-between;font-size:12px;margin-top:10px">{spans}</div>'


def go(page, **kw):
    st.session_state.page = page
    for k, v in kw.items():
        st.session_state[k] = v


def logo_header(title=False, button=None):
    c1, c2 = st.columns([8, 2])
    with c1:
        txt = ""
        if title:
            txt = ('<div class="col" style="line-height:1.2"><b class="dsp" style="font-size:16px">'
                   'Multi-Layered Audio Deepfake Detection</b><span style="font-size:13px;color:#9FB0C9;font-weight:600">'
                   '&amp; Behavioral Intelligence Platform</span></div>')
        w = 400 if title else 44
        st.markdown(f"<style>.st-key-logo_btn{{width:{w}px}}</style>", unsafe_allow_html=True)
        with st.container(key="logo"):
            H(f'<div class="row" style="gap:12px">{logo()}{txt}</div>')
            st.button(" ", key="logo_btn", on_click=go, args=("home",))
    with c2:
        if button:
            st.button("Analyze audio", type="primary", key="nav_analyze", on_click=go, args=("upload",),
                      use_container_width=True)


# ----------------------------------------------------------------------------
# 4. PAGES
# ----------------------------------------------------------------------------
def page_home():
    logo_header(title=True, button=True)
    st.write("")

    # ---------- hero ----------
    left, right = st.columns([1, 1], gap="large")
    with left:
        H("""
        <div style="padding-top:34px">
          <h1 style="font-size:64px;line-height:68px;font-weight:700">Know if a voice is<br>
            <span class="gt">real, replayed or edited.</span></h1>
          <p style="margin-top:26px;font-size:18px;line-height:28px;color:#9FB0C9;max-width:520px">
            Upload a recording and get one clear report from four modules: spoken voice deepfake detection,
            liveness and replay attack detection, audio tampering detection and speech emotion recognition.
            English and Urdu.</p>
        </div>""")
        st.write("")
        st.button("Analyze audio", type="primary", key="hero_btn", on_click=go, args=("upload",))
        H(f"""
        <div class="row" style="gap:26px;margin-top:22px;font-size:14px;color:#B7C4DA;flex-wrap:wrap">
          <span class="row" style="gap:8px">{icon('globe', 16, '#5EEAD4')}English and Urdu</span>
          <span class="row" style="gap:8px">{icon('shield', 16, '#5EEAD4')}Four modules, one report</span>
          <span class="row" style="gap:8px">{icon('lock', 16, '#5EEAD4')}Audio deleted after use</span>
        </div>""")
    with right:
        # radial waveform
        rng = np.random.default_rng(11)
        n, cx, cy, r0 = 120, 250, 250, 118
        lens = 14 + 56 * (0.5 + 0.5 * np.sin(np.arange(n) * 0.21)) * (0.35 + 0.65 * rng.random(n))
        lines = ""
        for i, L in enumerate(lens):
            a = i / n * 2 * np.pi
            x1, y1 = cx + r0 * np.cos(a), cy + r0 * np.sin(a)
            x2, y2 = cx + (r0 + L) * np.cos(a), cy + (r0 + L) * np.sin(a)
            lines += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>'
        H(f"""
        <div style="position:relative;height:500px">
          <svg viewBox="0 0 500 500" width="100%" height="500" style="position:absolute;inset:0">
            <circle cx="250" cy="250" r="238" fill="none" stroke="rgba(255,255,255,.07)"/>
            <circle cx="250" cy="250" r="214" fill="none" stroke="rgba(255,255,255,.07)"/>
            <g stroke="#5BC8F5" stroke-width="2.2" stroke-linecap="round">{lines}</g>
            <circle cx="250" cy="250" r="104" fill="#0A1230" stroke="#5BC8F5" stroke-width="1.5"/>
            <polyline fill="none" stroke="#5BC8F5" stroke-width="2.4" stroke-linejoin="round"
              points="190,252 200,215 210,240 218,205 228,262 238,250 250,200 262,265 272,220 282,248 292,205 302,255 312,235"/>
          </svg>
          <div class="glass" style="position:absolute;left:0;top:70px;padding:12px 16px;background:#0c1220"><div class="lbl" style="font-size:12px">Verdict</div><div class="dsp" style="font-size:20px;font-weight:700;color:#FFB547">Suspicious</div></div>
          <div class="glass" style="position:absolute;right:-6px;top:268px;padding:12px 16px;background:#0c1220"><div class="lbl" style="font-size:12px">Edits found</div><div class="dsp" style="font-size:20px;font-weight:700;color:#5EEAD4">2 regions</div></div>
          <div class="glass" style="position:absolute;left:40px;bottom:10px;padding:12px 16px;background:#0c1220"><div class="lbl" style="font-size:12px">Replay attack</div><div class="dsp" style="font-size:20px;font-weight:700;color:#FF5D6C">81% likely</div></div>
        </div>""")

    # ---------- four modules ----------
    H("""<div style="text-align:center;margin:70px 0 36px"><h2 style="font-size:40px;font-weight:700">Four modules. One clear report.</h2>
         <p class="muted" style="font-size:17px;margin:14px auto 0;max-width:520px;line-height:26px">Every recording is examined by four modules at the same time, so a reviewer sees the whole picture.</p></div>""")

    def mini_visual(i):
        if i == 0:
            return heatmap_svg(rows=8, cols=18, height=88, seed=5, radius_px=10)
        if i == 1:
            return ('<svg width="100%" height="88" viewBox="0 0 220 88" style="background:#141a27;border-radius:10px">'
                    '<path d="M0 50 C 25 10, 45 10, 70 50 S 115 90, 140 50 S 190 10, 220 50" fill="none" stroke="#5EEAD4" stroke-width="2.4"/>'
                    '<path d="M0 58 C 25 30, 45 30, 70 60 S 115 80, 140 58 S 190 35, 220 60" fill="none" stroke="#6C93FF" stroke-width="2.4"/></svg>')
        if i == 2:
            return ('<div style="background:#141a27;border-radius:10px;padding:8px 10px">'
                    + wave_bars(34, 72, regions=[(0.38 * 12.4, 0.5 * 12.4)], seed=9, gap=2) + "</div>")
        return ('<svg width="100%" height="88" viewBox="0 0 220 88" style="background:#141a27;border-radius:10px">'
                '<g fill="none" stroke="#5EEAD4"><circle cx="110" cy="44" r="34" opacity=".35"/><circle cx="110" cy="44" r="24" opacity=".6"/>'
                '<circle cx="110" cy="44" r="13"/></g></svg>')

    cols = st.columns(4, gap="medium")
    for i, (c, m) in enumerate(zip(cols, MODULES)):
        with c:
            extra = '<div style="margin-top:16px"><span class="pill">Shown as context</span></div>' if i == 3 else ""
            H(f"""<div class="card" style="min-height:290px;padding:16px">
                   {mini_visual(i)}
                   <div class="row" style="gap:10px;margin-top:20px"><div class="ibox" style="width:38px;height:38px">{icon(m['icon'], 18)}</div>
                   <b class="dsp" style="font-size:16px;line-height:20px">{m['title']}</b></div>
                   <p class="muted" style="font-size:14px;margin-top:14px">{m['q']}</p>{extra}</div>""")

    # ---------- how it works ----------
    H('<h2 style="font-size:36px;font-weight:700;margin:90px 0 26px">How it works</h2>')
    c1, c2, c3 = st.columns(3, gap="medium")
    steps = [
        ("01", "Upload a recording", "Choose one spoken audio file in English or Urdu.",
         f'<div class="col" style="align-items:center;justify-content:center;height:100%"><div style="width:44px;height:44px;border-radius:50%;background:#6C93FF;display:flex;align-items:center;justify-content:center;color:#06101A;margin-bottom:-22px;z-index:2">{icon("up", 22)}</div>'
         f'<div class="glass" style="width:62%;padding:26px 12px 10px;background:#0c1426">{wave_bars(18, 50, base="#5BC8F5", hl="#5BC8F5", seed=2)}<div class="muted" style="font-size:11px;text-align:center;margin-top:6px">voice_note.wav</div></div></div>'),
        ("02", "Four modules run together", "Spoken voice deepfake detection, liveness and replay, tampering, and emotion are analyzed in parallel.",
         '<div class="col" style="gap:14px;padding:22px 26px;justify-content:center;height:100%">'
         + "".join(f'<div class="row" style="gap:12px"><div class="ibox" style="width:26px;height:26px;border-radius:50%">{icon(m["icon"], 12)}</div>'
                   f'<div class="bar" style="flex:1"><div style="width:{w}%;background:#6C93FF"></div></div></div>'
                   for m, w in zip(MODULES, [82, 64, 47, 71])) + "</div>"),
        ("03", "Read one report", "A risk level with confidence, the module that triggered it, and the evidence behind it.",
         '<div class="row" style="gap:26px;justify-content:center;height:100%"><div style="position:relative;width:80px;height:80px">'
         '<svg width="80" height="80" style="transform:rotate(-90deg)"><circle cx="40" cy="40" r="33" fill="none" stroke="rgba(255,255,255,.08)" stroke-width="8"/>'
         '<circle cx="40" cy="40" r="33" fill="none" stroke="#FFB547" stroke-width="8" stroke-linecap="round" stroke-dasharray="147 207"/></svg>'
         '<div class="dsp" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:17px;font-weight:700">71%</div></div>'
         '<div class="col" style="gap:8px"><b class="dsp" style="font-size:22px;color:#FFB547">Suspicious</b>'
         '<div class="row" style="gap:4px"><div style="width:42px;height:5px;border-radius:3px;background:rgba(61,220,151,.4)"></div><div style="width:42px;height:5px;border-radius:3px;background:#FFB547"></div><div style="width:42px;height:5px;border-radius:3px;background:rgba(255,93,108,.4)"></div></div></div></div>'),
    ]
    for c, (num, ttl, txt, vis) in zip((c1, c2, c3), steps):
        with c:
            H(f"""<div class="card" style="padding:0;overflow:hidden;min-height:370px">
                   <div style="height:170px;background:rgba(108,147,255,.06);border-bottom:1px solid rgba(255,255,255,.07)">{vis}</div>
                   <div style="padding:22px 26px"><div class="dsp" style="font-size:40px;font-weight:700;color:#8FB0FF">{num}</div>
                   <b class="dsp" style="font-size:21px;display:block;margin-top:8px">{ttl}</b>
                   <p class="muted" style="font-size:15px;line-height:24px;margin-top:10px">{txt}</p></div></div>""")

    # ---------- explained ----------
    st.write("")
    st.write("")
    a, b = st.columns([1, 1], gap="large")
    with a:
        checks = ["A heatmap shows where the voice check looked",
                  "Edited regions are marked on the waveform",
                  "Each module has its own score and threshold"]
        li = "".join(f'<div class="row" style="gap:12px;margin-top:14px;font-size:16px;color:#D4DDEC">'
                     f'<span style="width:26px;height:26px;border-radius:50%;background:rgba(94,234,212,.12);display:flex;align-items:center;justify-content:center;color:#5EEAD4">{icon("check", 14)}</span>{t}</div>'
                     for t in checks)
        H(f"""<div style="padding-top:50px"><h2 style="font-size:42px;line-height:48px;font-weight:700">Every result is explained, not just scored.</h2>
              <p class="muted" style="font-size:17px;line-height:27px;margin:20px 0 22px;max-width:480px">The report shows why a recording was flagged, so a reviewer can judge it with their own ears and eyes.</p>{li}</div>""")
    with b:
        mini = "".join(f'<div style="flex:1"><div class="lbl" style="font-size:12px;margin-bottom:6px">Module {i}</div>{score_bar(p, c)}</div>'
                       for i, p, c in [(1, 12, "#3DDC97"), (2, 81, "#FF5D6C"), (3, 35, "#FFB547")])
        H(f"""<div class="card" style="margin-top:30px"><div class="row" style="justify-content:space-between"><b style="font-size:15px">Evidence on the recording</b><span class="pill" style="padding:5px 14px">12.4 s</span></div>
              <div style="margin:22px 0 20px">{wave_bars(64, 70, regions=[(3.2, 3.9), (8.1, 8.6)], seed=4)}</div>
              <div class="row" style="gap:18px">{mini}</div></div>""")

    # ---------- info cards ----------
    st.write("")
    st.write("")
    i1, i2, i3 = st.columns(3, gap="medium")
    infos = [("globe", "English and Urdu", "All four modules work on both languages."),
             ("lock", "Private by design", "Audio is processed locally for the session and deleted afterwards."),
             ("shield", "Decision support", "Built for journalists and investigators. Reports are not legal evidence.")]
    for c, (ic, t, d) in zip((i1, i2, i3), infos):
        with c:
            H(f"""<div class="card" style="min-height:190px"><div class="ibox" style="width:46px;height:46px">{icon(ic, 20)}</div>
                   <b class="dsp" style="display:block;font-size:20px;margin:22px 0 10px">{t}</b>
                   <p class="muted" style="font-size:14px;line-height:21px">{d}</p></div>""")

    # ---------- CTA ----------
    st.write("")
    st.write("")
    hs = wave_heights(90, 21, 20, 140)
    bars = "".join(f'<rect x="{i * 14}" y="{80 - h / 2}" width="4" height="{h}" rx="2" fill="#2F6F95" opacity=".55"/>' for i, h in enumerate(hs))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1260" height="160" viewBox="0 0 1260 160">{bars}</svg>'
    from urllib.parse import quote
    st.markdown(
        f"<style>.st-key-cta{{background-image:url(\"data:image/svg+xml;utf8,{quote(svg)}\");"
        "background-repeat:no-repeat;background-position:center;background-size:100% auto}</style>",
        unsafe_allow_html=True)
    with st.container(key="cta"):
        H("""<div style="text-align:center;position:relative"><h2 style="font-size:40px;font-weight:700">Check a recording now</h2>
             <p style="font-size:17px;color:#B7C4DA;margin:14px 0 26px">Upload an audio file and see the full report in seconds.</p></div>""")
        _l, _m, _r = st.columns([2, 1, 2])
        with _m:
            st.button("Analyze audio", type="primary", key="cta_btn", on_click=go, args=("upload",), use_container_width=True)


# ---------------------------------------------------------------------------
def audio_duration(uploaded):
    """WAV ki length nikalta hai; baaki formats ke liye None."""
    try:
        with wave.open(io.BytesIO(uploaded.getvalue())) as w:
            return round(w.getnframes() / w.getframerate(), 1)
    except Exception:
        return None


def page_upload():
    logo_header()
    H("""<h1 style="font-size:44px;font-weight:700;margin-top:34px">Analyze an audio file</h1>
         <p class="muted" style="font-size:17px;margin:10px 0 22px">Check whether a voice is real, replayed or edited, with the evidence behind every answer.</p>""")
    left, right = st.columns([1.55, 1], gap="large")
    with left:
        with st.container(key="drop"):
            # orb
            rng = np.random.default_rng(5)
            lens = 8 + 40 * (0.3 + 0.7 * rng.random(90))
            ln = "".join(
                f'<line x1="{100 + 38 * np.cos(i / 90 * 6.283):.1f}" y1="{100 + 38 * np.sin(i / 90 * 6.283):.1f}" '
                f'x2="{100 + (38 + L) * np.cos(i / 90 * 6.283):.1f}" y2="{100 + (38 + L) * np.sin(i / 90 * 6.283):.1f}"/>'
                for i, L in enumerate(lens))
            H(f"""<div class="col" style="align-items:center;text-align:center">
                  <svg width="200" height="200" viewBox="0 0 200 200"><circle cx="100" cy="100" r="96" fill="none" stroke="rgba(255,255,255,.08)"/>
                  <circle cx="100" cy="100" r="80" fill="none" stroke="rgba(255,255,255,.08)"/><g stroke="#5BC8F5" stroke-width="1.6" stroke-linecap="round">{ln}</g>
                  <circle cx="100" cy="100" r="22" fill="#0A1230" stroke="#5BC8F5" stroke-width="1.5"/>
                  <polyline fill="none" stroke="#5BC8F5" stroke-width="1.8" points="88,100 93,92 98,108 103,90 108,106 112,100"/></svg>
                  <b class="dsp" style="font-size:22px;margin-top:14px">Drop an audio file here</b>
                  <p class="muted" style="font-size:14px;margin:10px 0 14px">Spoken audio in English or Urdu</p></div>""")
            up = st.file_uploader("Audio file", type=["wav", "mp3", "m4a", "flac", "ogg"],
                                  label_visibility="collapsed", key="uploader")
        # file row
        if up is not None:
            name, dur = up.name, audio_duration(up)
            dur_txt = f"{dur} s" if dur else "—"
        else:
            name, dur_txt = SAMPLE_NAME, "12.4 s"
        H(f"""<div class="card" style="margin-top:16px;padding:14px 22px"><div class="row" style="gap:14px">
              <div class="ibox" style="width:36px;height:36px;background:rgba(61,220,151,.1);border-color:rgba(61,220,151,.25)">{icon('mic', 16)}</div>
              <span style="flex:1;font-size:15px">{name}</span><span class="muted" style="font-size:14px">{dur_txt}</span>
              <span class="chip" style="background:rgba(61,220,151,.14);color:#3DDC97">Ready</span></div></div>""")
    with right:
        rows = ""
        for m in MODULES:
            ctx = '<span class="pill" style="display:block;width:max-content;margin:4px 0">Context only</span>' if m["n"] == 4 else ""
            rows += (f'<div class="row" style="gap:14px;margin-top:16px;align-items:flex-start"><div class="ibox" style="width:40px;height:40px">{icon(m["icon"], 17)}</div>'
                     f'<div class="col"><b style="font-size:15px;line-height:19px">{m["title"]}</b>{ctx}<span class="muted" style="font-size:13px;margin-top:2px">{m["q"]}</span></div></div>')
        H(f"""<div class="card"><b class="dsp" style="font-size:17px">Four modules run together</b>{rows}</div>
              <div class="card" style="margin-top:16px;padding:18px 22px"><div class="row" style="gap:14px;align-items:flex-start">
              <span style="color:#5EEAD4;margin-top:2px">{icon('lock', 16)}</span>
              <span style="font-size:13px;line-height:20px;color:#9FB0C9">Audio is analyzed offline, processed locally for this session and deleted afterwards.</span></div></div>""")
        st.write("")

        def start():
            if up is not None:
                st.session_state.audio_bytes, st.session_state.audio_name = up.getvalue(), up.name
                st.session_state.audio_dur = audio_duration(up)
            else:
                st.session_state.audio_bytes, st.session_state.audio_name = None, SAMPLE_NAME
                st.session_state.audio_dur = 12.4
            st.session_state.page = "analyzing"

        st.button("Analyze audio", type="primary", key="go_analyze", use_container_width=True, on_click=start)


# ---------------------------------------------------------------------------
def page_analyzing():
    name = st.session_state.get("audio_name", SAMPLE_NAME)
    dur = st.session_state.get("audio_dur") or 12.4
    logo_header()
    t1, t2, t3 = st.columns([6, 1, 1.1])
    with t1:
        H("""<h1 style="font-size:44px;font-weight:700;margin-top:26px">Analyzing your audio</h1>
             <p class="muted" style="font-size:17px;margin-top:10px">Preprocessing is done. The four modules now run in parallel, so this takes only a few seconds.</p>""")
    with t2:
        st.write("")
        st.write("")
        st.button("Cancel", key="cancel", on_click=go, args=("upload",), use_container_width=True)
    with t3:
        st.write("")
        st.write("")
        st.button("View result", type="primary", key="viewres", on_click=go, args=("result",), use_container_width=True)

    c_left, c_right = st.columns([1, 2.1], gap="large")
    ph_left, ph_right = c_left.empty(), c_right.empty()
    speeds = [1.25, 1.0, 0.8, 1.1]

    def draw(p):
        circ = 2 * np.pi * 92
        hs = wave_heights(48, 6, 14, 44)
        bars = "".join(f'<div style="flex:1;height:{h}px;border-radius:3px;background:{"#5EEAD4" if i / 48 * 100 < p else "rgba(255,255,255,.14)"}"></div>'
                       for i, h in enumerate(hs))
        with ph_left.container():
            H(f"""<div class="card col" style="align-items:center;padding:34px 28px">
              <div style="position:relative;width:210px;height:210px"><svg width="210" height="210" style="transform:rotate(-90deg)">
              
              <circle cx="105" cy="105" r="92" fill="none" stroke="rgba(255,255,255,.08)" stroke-width="12"/>
              <circle cx="105" cy="105" r="92" fill="none" stroke="#5EEAD4" stroke-width="12" stroke-linecap="round" stroke-dasharray="{circ * p / 100:.1f} {circ:.1f}"/></svg>
              <div class="dsp" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:52px;font-weight:700">{int(p)}%</div></div>
              <b style="font-size:16px;margin-top:20px">{name}</b><span class="muted" style="font-size:13px;margin-top:4px">{dur} s</span>
              <div style="display:flex;align-items:center;gap:3px;height:50px;width:100%;margin-top:22px">{bars}</div></div>""")
        rows = ""
        for m, sp in zip(MODULES, speeds):
            v = int(min(100, p * sp))
            rows += f"""<div class="hr"></div><div class="row" style="gap:16px;padding:14px 0"><div class="ibox" style="width:38px;height:38px">{icon(m['icon'], 17)}</div>
                <span style="width:240px;font-size:14px;font-weight:500;line-height:18px">{m['title']}</span>
                <div class="bar" style="flex:1;height:6px"><div style="width:{v}%;height:6px;background:#5EEAD4"></div></div>
                <span class="muted" style="width:40px;text-align:right;font-size:14px">{v}%</span></div>"""
        with ph_right.container():
            H(f"""<div class="card" style="padding:22px 28px"><div class="row" style="gap:16px;padding-bottom:14px">
                <div class="ibox" style="width:38px;height:38px;background:rgba(61,220,151,.12);border-color:rgba(61,220,151,.3);color:#3DDC97">{icon('check', 17)}</div>
                <span style="flex:1;font-size:15px;font-weight:500">Preprocessing</span>
                <span class="chip" style="background:rgba(61,220,151,.14);color:#3DDC97">Done</span></div>{rows}</div>""")

    # animation: ~6 second, phir apne aap Report page
    for p in range(0, 101, 2):
        draw(p)
        time.sleep(0.115)
    st.session_state.page = "result"
    st.rerun()


# ---------------------------------------------------------------------------
def get_result():
    if "result" not in st.session_state or st.session_state.get("result_for") != st.session_state.get("audio_name"):
        name = st.session_state.get("audio_name", SAMPLE_NAME)
        res = run_analysis(st.session_state.get("audio_bytes"), name)
        if st.session_state.get("audio_dur"):
            res["duration"] = st.session_state.audio_dur
        st.session_state.result, st.session_state.result_for = res, name
    return st.session_state.result


def page_result():
    R = get_result()
    logo_header()
    a, b = st.columns([5, 1.3])
    with a:
        H(f"""<h1 style="font-size:40px;font-weight:700;margin-top:16px">Analysis report</h1>
              <p class="muted" style="font-size:16px;margin-top:8px">{R['file']} · {R['duration']} s · analyzed {R['analyzed_on']}</p>""")
    with b:
        st.write("")
        st.button("Analyze another file", type="primary", key="another", on_click=go, args=("upload",), use_container_width=True)

    # --- verdict card
    circ = 2 * np.pi * 50
    H(f"""<div class="glass row" style="padding:26px 32px;gap:36px;margin-top:14px;border-color:rgba(255,181,71,.35);background:rgba(255,181,71,.05)">
      <div class="col" style="flex:1;gap:10px"><span class="lbl">Overall verdict</span>
        <div class="dsp" style="font-size:54px;line-height:58px;font-weight:700;color:#FFB547">{R['verdict']}</div>
        <div style="font-size:15px;line-height:23px;color:#D4C9AE;max-width:520px">{R['summary']}</div></div>
      <div class="row" style="gap:22px"><div style="position:relative;width:110px;height:110px"><svg width="110" height="110" style="transform:rotate(-90deg)">
        
        <circle cx="55" cy="55" r="50" fill="none" stroke="rgba(255,255,255,.08)" stroke-width="10"/>
        <circle cx="55" cy="55" r="50" fill="none" stroke="#FFB547" stroke-width="10" stroke-linecap="round" stroke-dasharray="{circ * R['confidence'] / 100:.1f} {circ:.1f}"/></svg>
        <div class="col" style="position:absolute;inset:0;align-items:center;justify-content:center"><div class="dsp" style="font-size:28px;font-weight:700">{R['confidence']}%</div><div class="muted" style="font-size:13px">confidence</div></div></div>
        <div class="col" style="gap:12px"><div class="col" style="gap:2px"><span class="lbl">Risk level</span><span style="font-size:15px;font-weight:600;color:#FFB547">{R['verdict']}</span></div>
        <div class="col" style="gap:2px"><span class="lbl">Triggered by</span><span style="font-size:14px;line-height:19px;font-weight:600;max-width:210px">{R['triggered_by']}</span></div></div></div>
      <div class="col" style="width:420px;gap:10px"><span class="lbl">Verdict scale</span>
        <div class="row" style="gap:5px"><div style="flex:1;height:10px;border-radius:5px;background:rgba(61,220,151,.35)"></div><div style="flex:1;height:10px;border-radius:5px;background:#FFB547"></div><div style="flex:1;height:10px;border-radius:5px;background:rgba(255,93,108,.35)"></div></div>
        <div class="row muted" style="justify-content:space-between;font-size:12px"><span>Likely Authentic</span><span style="color:#FFB547;font-weight:600">Suspicious</span><span>Likely Manipulated</span></div></div></div>""")

    # --- evidence waveform
    regs = [(a_, b_) for a_, b_, _, _ in R["tamper"]["regions"]]
    rail = "".join(f'<div style="position:absolute;left:{a_ / R["duration"] * 100:.1f}%;width:{(b_ - a_) / R["duration"] * 100:.1f}%;height:5px;border-radius:3px;background:#FFB547"></div>' for a_, b_ in regs)
    edits_txt = " and ".join(f"{a_} s" for a_, _ in regs)
    H(f"""<div class="glass col" style="padding:20px 24px;gap:12px;margin-top:18px"><div class="row" style="justify-content:space-between">
          <span style="font-size:15px;font-weight:600">Evidence on the recording</span><span class="muted" style="font-size:13px">Possible edits at {edits_txt}</span></div>
          {wave_bars(80, 46, regions=regs, total=12.4, seed=3)}
          <div style="position:relative;height:5px;border-radius:3px;background:rgba(255,255,255,.06)">{rail}</div></div>""")

    # --- three module cards
    st.write("")
    cols = st.columns(3, gap="medium")
    for c, m in zip(cols, MODULES[:3]):
        d = R[m["key"]]
        col, _, _ = RISK[d["risk"]]
        with c:
            with st.container(key=f"card_{m['key']}"):
                H(f"""<div class="card" style="min-height:240px"><div class="row" style="gap:14px;align-items:center;min-height:46px"><div class="ibox" style="width:40px;height:40px">{icon(m['icon'], 17)}</div>
                      <b style="font-size:15px;line-height:19px">{m['title']}</b></div>
                      <div class="row" style="justify-content:space-between;margin:16px 0 10px"><span class="big" style="font-size:42px;color:{col}">{d['score']}%</span>{risk_chip(d['risk'])}</div>
                      {score_bar(d['score'], col)}<p class="muted" style="font-size:13px;margin-top:14px">{d['text']}</p>
                      <p style="font-size:14px;font-weight:600;color:#5EEAD4;margin-top:16px">View evidence →</p></div>""")
                st.button(" ", key=f"open_{m['key']}", on_click=go, args=("module",), kwargs=dict(mod=m["n"] - 1))

    # --- emotion strip (poori strip clickable)
    E = R["emotion"]
    with st.container(key="card_emotion"):
        H(f"""<div class="row dashed" style="gap:14px;padding:18px 22px;border-radius:18px;border:1.5px dashed rgba(255,255,255,.15);background:rgba(255,255,255,.02);margin-top:10px">
              <div class="ibox" style="width:40px;height:40px">{icon('smile', 17)}</div><b style="font-size:15px">Speech Emotion Recognition</b><span class="pill">Context only</span>
              <span class="muted" style="font-size:14px;flex:1">Shown beside the verdict. It does not change the authenticity score.</span>
              <span style="font-size:16px;font-weight:600">{E['top']} <span class="muted" style="font-weight:400">{E['top_pct']}%</span></span>
              <span style="font-size:14px;font-weight:600;color:#C4A8FF;margin-left:10px">View →</span></div>""")
        st.button(" ", key="open_emotion", on_click=go, args=("module",), kwargs=dict(mod=3))
    H('<p class="muted" style="font-size:12.5px;margin-top:16px">Decision support for reviewers. Reports are not legal evidence.</p>')


# ---------------------------------------------------------------------------
def page_module():
    R = get_result()
    i = st.session_state.get("mod", 0)
    m = MODULES[i]
    logo_header()
    st.button("‹  Back to result", key="back", on_click=go, args=("result",))
    H(f"""<div class="row" style="gap:18px;margin:14px 0 22px"><div class="ibox" style="width:56px;height:56px;border-radius:16px">{icon(m['icon'], 24)}</div>
          <div class="col" style="gap:2px"><span class="muted" style="font-size:14px">Module {m['n']}</span>
          <h1 style="font-size:36px;font-weight:700;line-height:40px">{m['title']}</h1><span class="muted" style="font-size:16px">{m['q'] if m['key'] != 'replay' else 'Was the recording played back from a speaker?'}{' Shown as context only.' if m['key'] == 'emotion' else ''}</span></div></div>""")

    with st.container(key="tabs"):
        tcols = st.columns(4)
        for j, (c, mm) in enumerate(zip(tcols, MODULES)):
            with c:
                key = f"tabon_{j}" if j == i else f"tab_{j}"
                st.button(mm["title"], key=key, on_click=go, args=("module",), kwargs=dict(mod=j), use_container_width=True)
    st.write("")
    {0: module_deepfake, 1: module_replay, 2: module_tamper, 3: module_emotion}[i](R)


def score_panel(label, score, risk, extra=""):
    col, _, _ = RISK[risk]
    return f"""<div class="card"><span class="lbl" style="font-size:14px">{label}</span>
      <div class="row" style="justify-content:space-between;margin:10px 0 14px"><span class="big" style="font-size:56px;color:{col}">{score}%</span>{risk_chip(risk)}</div>
      {score_bar(score, col)}<div class="row muted" style="justify-content:space-between;font-size:12px;margin-top:10px"><span>0%</span><span>Decision threshold 50%</span><span>100%</span></div></div>"""


def meaning_card(text):
    return f'<div class="card" style="margin-top:16px"><b style="font-size:16px">What this means</b><p class="muted" style="font-size:15px;line-height:23px;margin-top:10px">{text}</p></div>'


def module_deepfake(R):
    d = R["deepfake"]
    L, Rt = st.columns([1.9, 1], gap="large")
    with L:
        H(f"""<div class="card" style="padding:22px 24px"><div class="row" style="justify-content:space-between"><b style="font-size:16px">Where the check looked</b>
              <span class="muted" style="font-size:13px">Brighter areas drew more attention</span></div><div style="margin-top:18px">{heatmap_svg()}</div>
              {axis(['0 s', '3 s', '6 s', '9 s', f"{R['duration']} s"])}
              <p class="muted" style="font-size:14px;margin-top:16px">Attention is weak and spread out, so no single part of the voice looks artificial.</p></div>""")
    with Rt:
        H(score_panel("Risk of an AI-made voice", d["score"], d["risk"]))
        segs = "".join(f'<div style="flex:1;height:{int(v * 120)}px;border-radius:3px;background:#34C084"></div>' for v in d["segments"])
        H(f"""<div class="card" style="margin-top:16px"><b style="font-size:16px">Score for each segment</b>
              <div style="display:flex;align-items:flex-end;gap:5px;height:62px;margin:18px 0 14px">{segs}</div>
              <p class="muted" style="font-size:13px">{len(d['segments'])} segments, all below the threshold</p></div>""")
        H(meaning_card("No strong sign of a synthetic voice. The attention is weak and spread out across the recording."))


def module_replay(R):
    d = R["replay"]
    clip = [.35, .42, .50, .62, .75, .72, .65, .56, .43, .38, .32, .25, .20]
    live = [.85, .90, .88, .80, .72, .70, .62, .58, .43, .38, .30, .28, .20]
    pairs = "".join(f'<div style="flex:1;display:flex;align-items:flex-end;gap:3px"><div style="flex:1;height:{int(a * 100)}px;background:#FF5D6C;border-radius:3px 3px 0 0"></div>'
                    f'<div style="flex:1;height:{int(b * 100)}px;background:#4A4D57;border-radius:3px 3px 0 0"></div></div>' for a, b in zip(clip, live))
    L, Rt = st.columns([1.9, 1], gap="large")
    with L:
        H(f"""<div class="card"><div class="row" style="justify-content:space-between"><b style="font-size:16px">Energy by frequency</b>
              <span class="row muted" style="gap:14px;font-size:12.5px"><span class="row" style="gap:6px"><i style="width:9px;height:9px;border-radius:2px;background:#FF5D6C;display:inline-block"></i>This clip</span>
              <span class="row" style="gap:6px"><i style="width:9px;height:9px;border-radius:2px;background:#4A4D57;display:inline-block"></i>Typical live speech</span></span></div>
              <div style="display:flex;align-items:flex-end;gap:14px;height:110px;margin-top:22px">{pairs}</div>{axis(['Low', 'Frequency', 'High'])}</div>""")
        rows = ""
        for k, (txt, lvl) in enumerate(d["clues"]):
            col, lab = ("#FF5D6C", "Strong") if lvl == 3 else ("#FFB547", "Medium")
            dashes = "".join(f'<i style="width:18px;height:5px;border-radius:3px;background:{col if n < lvl else "rgba(255,255,255,.14)"};display:inline-block"></i>' for n in range(3))
            line = '<div class="hr"></div>' if k else ""
            rows += f'{line}<div class="row" style="padding:13px 0;justify-content:space-between"><span style="font-size:15px">{txt}</span><span class="row" style="gap:14px"><span style="display:flex;gap:4px">{dashes}</span><b style="font-size:13px;color:{col};width:52px;text-align:right">{lab}</b></span></div>'
        H(f'<div class="card" style="margin-top:16px;padding-bottom:10px"><b style="font-size:16px">Clues the check found</b><div style="margin-top:6px">{rows}</div></div>')
    with Rt:
        H(score_panel("Chance the recording is a replay", d["score"], d["risk"]))
        live_pct = 100 - d["score"]
        H(f"""<div class="card" style="margin-top:16px"><span class="lbl" style="font-size:14px">Chance it was spoken live</span>
              <div class="big" style="font-size:34px;color:#C9D3E6;margin:8px 0 12px">{live_pct}%</div>{score_bar(live_pct, '#7C8AA3')}</div>""")
        H(meaning_card("This sounds like a recording played through a speaker, not a person speaking live. It is the main reason for the Suspicious verdict."))


def module_tamper(R):
    d = R["tamper"]
    dur = R["duration"]
    regs = [(a, b) for a, b, _, _ in d["regions"]]
    boxes = "".join(f'<div style="position:absolute;top:8px;bottom:8px;left:{a / dur * 100:.1f}%;width:{(b - a) / dur * 100:.1f}%;border:1px solid #FFB547;border-radius:6px;background:rgba(255,181,71,.10)"></div>' for a, b in regs)
    H(f"""<div class="card"><div class="row" style="justify-content:space-between"><b style="font-size:16px">Timeline</b>
          <span class="row muted" style="gap:14px;font-size:12.5px"><span class="row" style="gap:6px"><i style="width:9px;height:9px;border-radius:2px;background:#4A4D57;display:inline-block"></i>Untouched</span>
          <span class="row" style="gap:6px"><i style="width:9px;height:9px;border-radius:2px;background:#FFB547;display:inline-block"></i>Possible edit</span></span></div>
          <div style="position:relative;margin-top:16px;padding:12px 12px;border-radius:12px;background:rgba(255,255,255,.03)">{wave_bars(70, 120, regions=regs, total=dur, base='rgba(255,255,255,.28)', seed=3)}{boxes}</div>
          {axis(['0 s', '3 s', '6 s', '9 s', f'{dur} s'])}</div>""")
    st.write("")
    L, Rt = st.columns([1.9, 1], gap="large")
    with L:
        rows = "".join(f'<div class="hr"></div><div class="row" style="padding:16px 0"><span style="width:34%;font-size:15px">{a} s to {b} s</span><span style="flex:1;font-size:15px">{t}</span><b style="color:#FFB547;font-size:15px">{c}%</b></div>' for a, b, t, c in d["regions"])
        H(f"""<div class="card" style="padding-bottom:6px"><div class="row muted" style="font-size:13px;padding-bottom:12px"><span style="width:34%">Region</span><span style="flex:1">Type</span><span>Confidence</span></div>{rows}</div>""")
    with Rt:
        H(score_panel("Chance the audio was edited", d["score"], d["risk"]))
    H(meaning_card("Two short places may have been cut or repeated. The signs are not strong, so a person should listen to them."))


def module_emotion(R):
    E = R["emotion"]
    L, Rt = st.columns([1.9, 1], gap="large")
    with L:
        rows = ""
        for k, (name, pct) in enumerate(E["groups"]):
            top = k == 0
            fill = "#5EEAD4" if top else "rgba(150,130,200,.45)"
            line = '<div class="hr"></div>' if k else ""
            rows += (f'{line}<div class="row" style="gap:18px;padding:13px 0"><span style="width:130px;font-size:15px;{"font-weight:600;color:#fff" if top else "color:#9FB0C9"}">{name}</span>'
                     f'<div class="bar" style="flex:1;height:8px"><div style="width:{pct}%;height:8px;background:{fill}"></div></div>'
                     f'<b style="width:42px;text-align:right;font-size:15px;{"" if top else "color:#9FB0C9;font-weight:400"}">{pct}%</b></div>')
        H(f'<div class="card"><b style="font-size:16px">Tone group of the speaker</b><div style="margin-top:6px">{rows}</div></div>')
        formed = [("Calm / Neutral", "Neutral speech"), ("Positive", "Happy or excited speech"),
                  ("Distressed", "Sad speech"), ("Agitated", "Angry speech")]
        rows = "".join(f'{"<div class=hr></div>" if k else ""}<div class="row" style="padding:14px 0"><b style="width:168px;font-size:15px">{a}</b><span class="muted" style="font-size:15px">{b}</span></div>' for k, (a, b) in enumerate(formed))
        H(f'<div class="card" style="margin-top:16px"><b style="font-size:16px">How the tone groups are formed</b><div style="margin-top:6px">{rows}</div></div>')
    with Rt:
        H("""<div style="padding:22px 24px;border-radius:20px;border:1.5px dashed rgba(255,255,255,.18);background:rgba(255,255,255,.025)">
             <b style="color:#C4A8FF;font-size:16px">How to read this</b>
             <p class="muted" style="font-size:15px;line-height:24px;margin-top:10px;color:#B7C4DA">Tone is a hint for the human reviewer. A calm voice does not prove a recording is real, and an angry voice does not prove it is fake. It does not change the authenticity score.</p></div>""")


# ----------------------------------------------------------------------------
# 5. ROUTER
# ----------------------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "home"

PAGES = {"home": page_home, "upload": page_upload, "analyzing": page_analyzing,
         "result": page_result, "module": page_module}
PAGES[st.session_state.page]()
