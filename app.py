import streamlit as st

from utils.parser import extract_text
from utils.matcher import get_match_score, safe_skill_gap
from utils.scorer import get_feedback, format_skills
from utils.extractor import extract_basic_info
from utils.resume_export import export_docx


# ─── Constants ───────────────────────────────────────────────────────────────

SAMPLE_JDS = {
    "AI Developer": "Required: Python, Machine Learning, NLP, Pandas, NumPy, REST API, Git, communication. Nice: TensorFlow, PyTorch, FastAPI, AWS.",
    "Full Stack Developer": "Required: Python, JavaScript, React, HTML, CSS, SQL, Git, Firebase, REST API, communication.",
    "Web Developer": "Required: HTML, CSS, JavaScript, Firebase, Git, GitHub, communication. Nice: React, Python.",
    "Data Analyst": "Required: Excel, SQL, Python, Pandas, Data Analysis, Power BI, communication.",
}

ROLE_PACKS = {
    "AI Developer": {
        "headline": "Student · AI / ML Enthusiast",
        "skills": "Python, Machine Learning, NLP, Pandas, NumPy, REST API, Git, Data Analysis",
        "tools": "VS Code, Jupyter, GitHub, Google Colab",
        "soft": "Communication, Problem Solving, Teamwork, Willingness to Learn",
        "summary": "Motivated student exploring AI and practical Python projects. Eager to learn, build, and contribute in an internship or fresher AI role.",
        "projects": "AI Resume Studio | Personal Project | 2026 | Built resume analyzer using Python and Streamlit.; Added skill-gap analysis and DOCX export."
    },
    "Full Stack Developer": {
        "headline": "Student · Full Stack Developer Aspirant",
        "skills": "Python, JavaScript, React, HTML, CSS, SQL, Git, Firebase, REST API",
        "tools": "VS Code, GitHub, Postman, Firebase",
        "soft": "Communication, Problem Solving, Teamwork, Time Management",
        "summary": "Student building web apps with frontend and backend tools. Looking for full-stack internship opportunities to grow through real work.",
        "projects": "College Portal | Academic Project | 2025 | Built login and dashboard features.; Used Firebase and responsive UI."
    },
    "Web Developer": {
        "headline": "Student · Web Developer",
        "skills": "HTML5, CSS3, JavaScript, Firebase, Git, GitHub",
        "tools": "VS Code, MS Office, Firebase Console",
        "soft": "Communication, Team Collaboration, Time Management",
        "summary": "Web development student with hands-on practice in HTML, CSS and JavaScript. Focused on clean UI and practical project building.",
        "projects": "Personal Portfolio | Personal Project | 2026 | Created responsive portfolio website.; Added project showcase and contact section."
    },
    "Data Analyst": {
        "headline": "Student · Data Analyst Aspirant",
        "skills": "Excel, SQL, Python, Pandas, Data Analysis, Power BI, Communication",
        "tools": "Excel, Power BI, Google Sheets",
        "soft": "Communication, Attention to Detail, Problem Solving",
        "summary": "Student interested in data analysis using Excel, SQL and Python. Seeking internship opportunities to practice dashboards and insights.",
        "projects": "Sales Insights Dashboard | Academic Project | 2025 | Cleaned sample data and built basic dashboard.; Practiced charts and KPI summary."
    },
    "General Fresher": {
        "headline": "Student · Fresher",
        "skills": "MS Office, Communication, Internet Research, Basic Computer Skills",
        "tools": "MS Word, MS Excel, PowerPoint, Google Workspace",
        "soft": "Communication, Teamwork, Time Management, Willingness to Learn",
        "summary": "Dedicated student and fresher ready to learn quickly, work hard, and contribute to team goals in an entry-level role.",
        "projects": "Academic Assignments & Presentations | College Work | 2024-2026 | Completed coursework projects and presentations.; Practiced teamwork and deadlines."
    }
}


# ─── Page Config ─────────────────────────────────────────────────────────────

st.set_page_config(page_title="AI Resume Studio", page_icon="📄", layout="wide")


# ─── CSS (Mobile-Friendly + Advanced UI) ─────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
  color-scheme: dark;
  --bg: #070b16;
  --panel: rgba(17, 25, 45, .72);
  --panel-strong: rgba(20, 30, 54, .90);
  --line: rgba(148, 178, 255, .16);
  --text: #edf3ff;
  --muted: #9aa9c6;
  --blue: #65a7ff;
  --cyan: #5de4f5;
  --violet: #a78bfa;
  --green: #5ee6b0;
  --shadow: 0 18px 55px rgba(0, 0, 0, .28);
}

html, body, [class*="css"] {
  font-family: 'DM Sans', sans-serif;
}
.stApp {
  color: var(--text);
  background:
    radial-gradient(ellipse at 12% 4%, rgba(38, 112, 255, .22), transparent 32%),
    radial-gradient(ellipse at 88% 12%, rgba(142, 78, 255, .19), transparent 30%),
    radial-gradient(ellipse at 52% 100%, rgba(31, 195, 220, .08), transparent 42%),
    linear-gradient(145deg, #070b16 0%, #0a1224 48%, #080d1b 100%);
  background-attachment: fixed;
}
[data-testid="stHeader"] { background: rgba(7, 11, 22, .72); }
[data-testid="stToolbar"] { right: 1rem; }
h1, h2, h3, h4 {
  color: #f4f7ff !important;
  font-family: 'Space Grotesk', sans-serif !important;
  letter-spacing: -.025em;
}
p, label, .stMarkdown, .stCaption { color: #dce6fb; }
small, [data-testid="stCaptionContainer"] { color: var(--muted) !important; }

/* Sidebar */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(10, 17, 34, .98), rgba(8, 13, 26, .98));
  border-right: 1px solid rgba(117, 157, 255, .18);
}
section[data-testid="stSidebar"] > div { padding-top: 1.4rem; }
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
  background: linear-gradient(90deg, #83c5ff, #b6a0ff);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent !important;
}

/* Hero and glass surfaces */
.hero {
  position: relative;
  overflow: hidden;
  isolation: isolate;
  padding: 28px 30px;
  margin: 0 0 20px;
  border: 1px solid rgba(142, 180, 255, .25);
  border-radius: 24px;
  background:
    linear-gradient(115deg, rgba(35, 83, 161, .32), rgba(83, 57, 151, .22)),
    rgba(14, 23, 43, .70);
  box-shadow: var(--shadow), inset 0 1px 0 rgba(255,255,255,.08);
  backdrop-filter: blur(22px);
}
.hero:before {
  content: "";
  position: absolute;
  z-index: -1;
  width: 280px; height: 280px;
  right: -85px; top: -160px;
  border-radius: 50%;
  background: rgba(93, 228, 245, .20);
  filter: blur(45px);
}
.hero h1 { margin: 0 0 8px; font-size: clamp(1.8rem, 3vw, 2.7rem); }
.hero p { margin: 0; color: #c4d5f4; }
.glass, .tip-item, .ats-item, [data-testid="stMetric"] {
  border: 1px solid var(--line);
  border-radius: 18px;
  background: linear-gradient(145deg, rgba(255,255,255,.075), rgba(255,255,255,.025));
  box-shadow: 0 12px 35px rgba(0,0,0,.14), inset 0 1px 0 rgba(255,255,255,.045);
  backdrop-filter: blur(18px);
}
.glass { padding: 18px 20px; margin-bottom: 14px; }
.friendly {
  padding: 14px 17px;
  margin-bottom: 16px;
  border: 1px solid rgba(94, 230, 176, .22);
  border-radius: 16px;
  background: linear-gradient(110deg, rgba(24, 170, 125, .13), rgba(36, 109, 140, .08));
}
.section-title {
  margin: 14px 0 10px;
  padding-bottom: 8px;
  color: #eaf2ff;
  font: 700 1.08rem 'Space Grotesk', sans-serif;
  border-bottom: 1px solid rgba(112, 161, 255, .22);
}
.hint { color: #9fcaff; font-size: .88rem; margin-bottom: 8px; }

/* Liquid-glass buttons: subtle animated highlight, not a heavy script effect */
.stButton > button, .stDownloadButton > button {
  position: relative;
  overflow: hidden;
  min-height: 44px;
  border: 1px solid rgba(173, 207, 255, .42) !important;
  border-radius: 14px !important;
  color: #fff !important;
  font-weight: 700 !important;
  letter-spacing: .01em;
  background: linear-gradient(115deg, rgba(41, 111, 230, .96), rgba(102, 88, 226, .94)) !important;
  box-shadow: 0 8px 24px rgba(47, 107, 230, .26), inset 0 1px 0 rgba(255,255,255,.32) !important;
  transition: transform .2s ease, box-shadow .2s ease, filter .2s ease !important;
}
.stButton > button:before, .stDownloadButton > button:before {
  content: "";
  position: absolute;
  top: -80%; left: -45%;
  width: 35%; height: 260%;
  transform: rotate(24deg);
  background: linear-gradient(90deg, transparent, rgba(255,255,255,.28), transparent);
  transition: left .55s ease;
  pointer-events: none;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  transform: translateY(-2px);
  filter: brightness(1.10);
  box-shadow: 0 12px 32px rgba(65, 125, 255, .38), 0 0 0 1px rgba(135, 185, 255, .12) !important;
}
.stButton > button:hover:before, .stDownloadButton > button:hover:before { left: 125%; }
.stButton > button:active, .stDownloadButton > button:active { transform: translateY(0) scale(.985); }

/* Inputs */
.stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] > div,
.stMultiSelect [data-baseweb="select"] > div {
  color: var(--text) !important;
  background: rgba(8, 15, 30, .72) !important;
  border-color: rgba(137, 169, 235, .25) !important;
  border-radius: 12px !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
  border-color: rgba(93, 174, 255, .8) !important;
  box-shadow: 0 0 0 3px rgba(68, 145, 255, .14) !important;
}
[data-testid="stFileUploader"] section {
  border: 1px dashed rgba(116, 169, 255, .48) !important;
  border-radius: 16px !important;
  background: rgba(40, 91, 165, .09) !important;
}
[data-testid="stFileUploader"] section:hover { border-color: var(--cyan) !important; }

/* Results and status */
div[data-testid="stMetric"] { padding: 14px 16px; }
[data-testid="stMetricValue"] { color: #f4f7ff !important; font-family: 'Space Grotesk', sans-serif; }
.stProgress > div > div { height: 10px !important; border-radius: 99px; }
.stProgress [data-testid="stProgressBar"] { background: linear-gradient(90deg, #55c8ff, #9b83ff) !important; }
.skill-chip {
  display: inline-block; padding: 6px 12px; margin: 4px;
  border-radius: 999px; font-size: 12px; font-weight: 700;
  white-space: nowrap; border: 1px solid transparent;
}
.chip-ok { background: rgba(43, 204, 139, .13); color: #70f0bd; border-color: rgba(43,204,139,.3); }
.chip-missing { background: rgba(255, 91, 115, .12); color: #ff9aaa; border-color: rgba(255,91,115,.28); }
.chip-extra { background: rgba(83, 151, 255, .13); color: #9ac5ff; border-color: rgba(83,151,255,.3); }
.chip-tip { background: rgba(250, 204, 21, .12); color: #ffe28a; border-color: rgba(250,204,21,.25); }
.tip-item { padding: 12px 14px; margin-bottom: 9px; }
.tip-badge {
  display: inline-block; margin-right: 8px; padding: 3px 9px;
  border-radius: 99px; color: #ffe28a;
  background: rgba(250,204,21,.12); border: 1px solid rgba(250,204,21,.25);
  font-size: 11px; font-weight: 800;
}
.ats-item { display:flex; align-items:center; justify-content:space-between; padding:10px 13px; margin-bottom:8px; }
.ats-pass { color:#70f0bd; } .ats-fail { color:#ff9aaa; }
.score-circle {
  width: 128px; height: 128px; border-radius: 50%;
  border: 8px solid rgba(255,255,255,.12);
  display:flex; align-items:center; justify-content:center;
  margin: 12px auto; position:relative;
  background: radial-gradient(circle, rgba(79,137,255,.13), transparent 68%);
  box-shadow: 0 0 35px rgba(73,135,255,.13), inset 0 0 25px rgba(73,135,255,.08);
}
.score-circle .score-text { font: 700 1.7rem 'Space Grotesk', sans-serif; color:#f8fbff; }

/* Tabs */
button[data-baseweb="tab"] { color: #aebcda !important; }
button[data-baseweb="tab"][aria-selected="true"] {
  color: #eaf3ff !important;
  border-bottom-color: #6caeff !important;
}
hr { border-color: rgba(140, 171, 230, .15) !important; }
@media (max-width: 768px) {
  .stApp { padding: .35rem !important; }
  .hero { padding: 20px 18px !important; border-radius: 18px; }
  .glass { padding: 13px 14px !important; }
  .stButton > button, .stDownloadButton > button { width: 100%; }
  .skill-chip { font-size: 11px; padding: 5px 9px; margin: 3px; }
}
@media (prefers-reduced-motion: reduce) {
  *, *:before, *:after { animation-duration: .01ms !important; transition-duration: .01ms !important; }
}

/* Sidebar layout refinement (V2) */
.sidebar-brand {
  display: flex; align-items: center; gap: 12px;
  padding: 8px 2px 22px; margin-bottom: 18px;
  border-bottom: 1px solid rgba(140,171,230,.16);
}
.brand-mark {
  display: grid; place-items: center; width: 42px; height: 42px;
  border-radius: 14px; color: white; font-size: 22px;
  background: linear-gradient(135deg, #36a8ff, #8067f5);
  box-shadow: 0 0 24px rgba(74,132,255,.35), inset 0 1px 0 rgba(255,255,255,.35);
}
.brand-title { color: #f4f7ff; font: 700 1.02rem 'Space Grotesk', sans-serif; }
.brand-subtitle { color: #8fa6cb; font-size: .58rem; letter-spacing: .11em; margin-top: 3px; }
.sidebar-label { color: #7f96bd; font-size: .68rem; font-weight: 800; letter-spacing: .14em; margin: 8px 0 10px; }
.sidebar-divider { height: 1px; background: rgba(140,171,230,.15); margin: 18px 0; }
.sidebar-foot {
  margin-top: 22px; padding: 13px; border-radius: 13px;
  color: #a9bddf; font-size: .78rem;
  border: 1px solid rgba(115,158,255,.18);
  background: linear-gradient(135deg, rgba(56,117,220,.12), rgba(132,93,220,.10));
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
  border-radius: 11px; padding: 8px 10px; margin: 3px 0;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
  background: rgba(112,158,255,.12);
}


/* ── V3 Liquid Glass Experience ───────────────────────────────────────── */
@keyframes ambientDrift {
  0%,100% { transform: translate3d(0,0,0) scale(1); opacity:.65; }
  50% { transform: translate3d(18px,-12px,0) scale(1.08); opacity:1; }
}
@keyframes glassSweep {
  0% { transform: translateX(-160%) skewX(-18deg); }
  100% { transform: translateX(360%) skewX(-18deg); }
}
@keyframes softPulse {
  0%,100% { box-shadow: 0 0 0 0 rgba(89,166,255,0); }
  50% { box-shadow: 0 0 28px 2px rgba(89,166,255,.13); }
}
.stApp:before {
  content:""; position:fixed; z-index:0; pointer-events:none;
  width:38vw; height:38vw; left:22vw; top:12vh; border-radius:50%;
  background:radial-gradient(circle,rgba(53,139,255,.10),transparent 68%);
  filter:blur(24px); animation:ambientDrift 13s ease-in-out infinite;
}
.stApp:after {
  content:""; position:fixed; z-index:0; pointer-events:none;
  width:34vw; height:34vw; right:-8vw; bottom:-12vh; border-radius:50%;
  background:radial-gradient(circle,rgba(157,94,255,.11),transparent 68%);
  filter:blur(28px); animation:ambientDrift 16s ease-in-out infinite reverse;
}
[data-testid="stAppViewContainer"] > .main,
[data-testid="stSidebar"] { position:relative; z-index:1; }
[data-testid="stMainBlockContainer"] { padding-top:2.1rem; padding-bottom:3rem; max-width:1500px; }
.hero {
  border-color:rgba(166,203,255,.30);
  background:
    radial-gradient(ellipse at 92% 0%,rgba(99,208,255,.18),transparent 34%),
    linear-gradient(118deg,rgba(37,91,170,.30),rgba(95,65,166,.23)),
    rgba(13,22,42,.66);
  box-shadow:0 22px 65px rgba(0,0,0,.24),inset 0 1px 0 rgba(255,255,255,.14),inset 0 -1px 0 rgba(255,255,255,.035);
}
.glass, .tip-item, .ats-item, [data-testid="stMetric"],
[data-testid="stVerticalBlockBorderWrapper"] {
  backdrop-filter:blur(24px) saturate(145%);
  -webkit-backdrop-filter:blur(24px) saturate(145%);
}
.stButton > button, .stDownloadButton > button {
  isolation:isolate;
  background:
    linear-gradient(135deg,rgba(255,255,255,.19),rgba(255,255,255,.035) 42%,rgba(105,144,255,.13)),
    linear-gradient(115deg,rgba(31,104,214,.90),rgba(101,75,204,.88)) !important;
  border:1px solid rgba(195,220,255,.52) !important;
  box-shadow:0 10px 28px rgba(48,112,235,.25),inset 0 1px 0 rgba(255,255,255,.38),inset 0 -1px 0 rgba(255,255,255,.08) !important;
}
.stButton > button:after, .stDownloadButton > button:after {
  content:""; position:absolute; z-index:-1; inset:1px; border-radius:12px;
  background:linear-gradient(115deg,rgba(255,255,255,.13),transparent 38%,rgba(255,255,255,.04));
  pointer-events:none;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  transform:translateY(-3px);
  border-color:rgba(157,220,255,.85) !important;
  box-shadow:0 14px 36px rgba(58,133,255,.34),0 0 22px rgba(91,183,255,.16),inset 0 1px 0 rgba(255,255,255,.48) !important;
}
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible {
  outline:2px solid #76d9ff !important; outline-offset:3px;
}
[data-testid="stFileUploader"] section {
  background:
    linear-gradient(135deg,rgba(68,132,225,.12),rgba(141,99,225,.08)),
    rgba(12,22,42,.48) !important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.08),0 12px 32px rgba(0,0,0,.12);
  transition:border-color .2s ease,box-shadow .2s ease,transform .2s ease;
}
[data-testid="stFileUploader"] section:hover {
  transform:translateY(-2px);
  box-shadow:0 0 0 3px rgba(89,166,255,.08),0 12px 34px rgba(28,109,219,.16);
}
section[data-testid="stSidebar"] {
  background:
    radial-gradient(ellipse at 0% 0%,rgba(57,127,225,.12),transparent 42%),
    linear-gradient(180deg,rgba(8,15,30,.98),rgba(7,12,24,.98));
  box-shadow:12px 0 42px rgba(0,0,0,.16);
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
  border:1px solid transparent; transition:all .18s ease;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
  border-color:rgba(112,174,255,.30);
  background:linear-gradient(100deg,rgba(54,132,235,.20),rgba(126,91,220,.12));
  box-shadow:inset 0 1px 0 rgba(255,255,255,.08),0 5px 18px rgba(0,0,0,.12);
}
[data-testid="stTabs"] [data-baseweb="tab-list"] { gap:10px; }
button[data-baseweb="tab"] {
  border-radius:10px 10px 0 0; transition:color .18s ease,background .18s ease;
}
button[data-baseweb="tab"]:hover { background:rgba(107,160,255,.08); }
.metric-note { color:#91a8cc; font-size:.78rem; margin-top:-8px; }
.dashboard-card {
  min-height:130px; padding:19px 20px; border-radius:18px;
  border:1px solid rgba(145,181,255,.20);
  background:linear-gradient(145deg,rgba(255,255,255,.075),rgba(255,255,255,.025));
  box-shadow:0 14px 34px rgba(0,0,0,.15),inset 0 1px 0 rgba(255,255,255,.07);
  backdrop-filter:blur(20px); animation:softPulse 7s ease-in-out infinite;
}
.dashboard-kicker { color:#9eb4d8; font-size:.72rem; font-weight:800; letter-spacing:.13em; text-transform:uppercase; }
.dashboard-value { color:#f4f7ff; font:700 2rem 'Space Grotesk',sans-serif; margin-top:10px; }
.dashboard-desc { color:#9eafd0; font-size:.82rem; margin-top:3px; }
@media(max-width:768px) {
 [data-testid="stMainBlockContainer"] { padding:1rem .8rem 2rem; }
 .dashboard-card { min-height:110px; }
}


/* V4 spectrum atmosphere + page / interaction motion */
@keyframes spectrumFlow {
  0% { background-position: 0% 50%, 100% 0%, 50% 100%, 0% 50%; }
  50% { background-position: 100% 50%, 0% 100%, 100% 0%, 100% 50%; }
  100% { background-position: 0% 50%, 100% 0%, 50% 100%, 0% 50%; }
}
@keyframes pageEnter {
  from { opacity: 0; transform: translateY(12px); filter: blur(3px); }
  to { opacity: 1; transform: translateY(0); filter: blur(0); }
}
@keyframes rainbowEdge {
  0%,100% { border-color: rgba(97,190,255,.52); }
  33% { border-color: rgba(190,122,255,.58); }
  66% { border-color: rgba(83,235,199,.52); }
}
@keyframes orbFloat {
  0%,100% { transform: translate3d(0,0,0) scale(1); }
  50% { transform: translate3d(24px,-30px,0) scale(1.12); }
}
.stApp {
  background-image:
    radial-gradient(ellipse at 12% 8%, rgba(38,150,255,.20), transparent 30%),
    radial-gradient(ellipse at 88% 14%, rgba(184,83,255,.17), transparent 30%),
    radial-gradient(ellipse at 52% 92%, rgba(37,220,185,.12), transparent 34%),
    linear-gradient(135deg,#070b16 0%,#10152b 48%,#090f20 100%) !important;
  background-size: 160% 160%, 170% 170%, 180% 180%, 220% 220%;
  animation: spectrumFlow 28s ease-in-out infinite;
}
[data-testid="stMainBlockContainer"] { animation: pageEnter .42s cubic-bezier(.2,.7,.2,1) both; }
.hero { animation: pageEnter .5s ease both, rainbowEdge 12s linear infinite; }
.dashboard-card { animation: pageEnter .55s ease both, softPulse 7s ease-in-out infinite; }
.stButton > button, .stDownloadButton > button {
  background:
    linear-gradient(120deg,rgba(255,255,255,.20),rgba(255,255,255,.025) 38%,rgba(255,255,255,.10)),
    linear-gradient(110deg,rgba(23,133,218,.86),rgba(112,76,207,.88) 52%,rgba(22,164,145,.76)) !important;
  background-size: 180% 180%;
  transition: transform .22s cubic-bezier(.2,.8,.2,1), box-shadow .22s ease,
              border-color .22s ease, background-position .5s ease !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  transform: translateY(-3px) scale(1.012);
  background-position: 100% 50%;
  border-color: rgba(185,240,255,.88) !important;
  box-shadow: 0 14px 36px rgba(36,155,225,.25),
              0 0 26px rgba(171,105,255,.22),
              0 0 0 1px rgba(255,255,255,.10) inset !important;
}
.glass, .tip-item, .ats-item, .dashboard-card {
  border-color: rgba(150,190,255,.22);
  background:
    linear-gradient(135deg,rgba(255,255,255,.085),rgba(255,255,255,.018)),
    rgba(14,22,42,.40);
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
  border-color: rgba(170,142,255,.42);
  background: linear-gradient(100deg,rgba(41,153,222,.20),rgba(161,89,221,.19),rgba(38,190,158,.10));
}
.review-note {
  padding: 13px 15px; border-radius: 14px; margin: 8px 0;
  border: 1px solid rgba(255,190,110,.24);
  background: linear-gradient(120deg,rgba(255,183,77,.10),rgba(175,112,255,.07));
  color: #ffe5bd;
}
@media (prefers-reduced-motion: reduce) {
  .stApp, [data-testid="stMainBlockContainer"], .hero, .dashboard-card {
    animation: none !important;
  }
}


/* ── V5: Monochrome Silver Glass theme ─────────────────────────────────── */
:root {
  color-scheme: light;
  --bg: #e9eaec;
  --panel: rgba(255,255,255,.42);
  --panel-strong: rgba(248,249,250,.76);
  --line: rgba(35,38,42,.14);
  --text: #17191c;
  --muted: #62666c;
  --blue: #777d84;
  --cyan: #aeb4ba;
  --violet: #8e949a;
  --green: #555b61;
  --shadow: 0 18px 50px rgba(20,24,28,.10);
}
html, body, [class*="css"] { color: #17191c !important; }
.stApp {
  color: #17191c !important;
  background:
    radial-gradient(ellipse at 10% 5%, rgba(255,255,255,.92), transparent 36%),
    radial-gradient(ellipse at 88% 16%, rgba(190,194,199,.45), transparent 34%),
    radial-gradient(ellipse at 55% 100%, rgba(255,255,255,.68), transparent 42%),
    linear-gradient(145deg,#e5e7e9 0%,#d9dcdf 48%,#eef0f1 100%) !important;
  background-size: 160% 160%, 170% 170%, 180% 180%, 220% 220%;
  animation: silverFlow 32s ease-in-out infinite;
}
@keyframes silverFlow {
  0%,100% { background-position: 0% 40%,100% 0%,50% 100%,0% 50%; }
  50% { background-position: 100% 60%,0% 100%,100% 0%,100% 50%; }
}
[data-testid="stHeader"] { background: rgba(238,240,242,.48) !important; }
[data-testid="stToolbar"] { color: #17191c !important; }
h1,h2,h3,h4,h5,h6 { color:#17191c !important; }
p,label,.stMarkdown,.stCaption,
[data-testid="stWidgetLabel"], [data-testid="stMarkdownContainer"] {
  color:#25282c !important;
}
small,[data-testid="stCaptionContainer"] { color:#62666c !important; }
[data-testid="stMainBlockContainer"] {
  animation: pageEnter .42s cubic-bezier(.2,.7,.2,1) both;
}
section[data-testid="stSidebar"] {
  background: rgba(235,237,239,.60) !important;
  border-right: 1px solid rgba(35,38,42,.13) !important;
  box-shadow: 12px 0 38px rgba(25,28,32,.07) !important;
  backdrop-filter: blur(30px) saturate(125%) !important;
  -webkit-backdrop-filter: blur(30px) saturate(125%) !important;
}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3,
.brand-title { color:#17191c !important; }
.brand-mark {
  color:#17191c !important;
  background: linear-gradient(145deg,rgba(255,255,255,.94),rgba(190,194,198,.72)) !important;
  border:1px solid rgba(30,34,38,.15);
  box-shadow:0 8px 22px rgba(25,28,32,.12),inset 0 1px 0 #fff !important;
}
.brand-subtitle,.sidebar-label { color:#646970 !important; }
.sidebar-divider { background:rgba(30,34,38,.13) !important; }
.sidebar-foot {
  color:#34383d !important;
  border:1px solid rgba(40,44,48,.14) !important;
  background:rgba(255,255,255,.34) !important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.75);
  backdrop-filter:blur(18px);
}
/* Navigation options become individual boxed glass controls */
section[data-testid="stSidebar"] [data-testid="stRadio"] > div {
  gap:8px !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
  display:flex !important;
  align-items:center !important;
  min-height:43px;
  padding:9px 12px !important;
  margin:5px 0 !important;
  border:1px solid rgba(40,44,48,.13) !important;
  border-radius:13px !important;
  color:#202327 !important;
  background:rgba(255,255,255,.34) !important;
  box-shadow:0 5px 15px rgba(20,24,28,.045),inset 0 1px 0 rgba(255,255,255,.78);
  backdrop-filter:blur(16px);
  transition:transform .2s ease,background .2s ease,border-color .2s ease,box-shadow .2s ease !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
  transform:translateX(4px);
  border-color:rgba(30,34,38,.28) !important;
  background:rgba(255,255,255,.72) !important;
  box-shadow:0 9px 22px rgba(20,24,28,.09),inset 0 1px 0 #fff !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
  color:#111315 !important;
  border-color:rgba(25,28,32,.30) !important;
  background:linear-gradient(120deg,rgba(255,255,255,.92),rgba(202,206,210,.58)) !important;
  box-shadow:0 8px 22px rgba(20,24,28,.10),inset 0 1px 0 #fff, inset 0 0 0 1px rgba(255,255,255,.4) !important;
}
.hero {
  border:1px solid rgba(35,38,42,.16) !important;
  background:
    linear-gradient(125deg,rgba(255,255,255,.72),rgba(222,225,228,.35)),
    rgba(255,255,255,.24) !important;
  box-shadow:0 22px 55px rgba(20,24,28,.09),inset 0 1px 0 rgba(255,255,255,.95) !important;
  backdrop-filter:blur(28px) saturate(130%) !important;
}
.hero p { color:#555b61 !important; }
.hero:before {
  background:rgba(255,255,255,.62) !important;
  filter:blur(55px) !important;
}
.glass,.tip-item,.ats-item,[data-testid="stMetric"],
[data-testid="stVerticalBlockBorderWrapper"],.dashboard-card {
  color:#202327 !important;
  border:1px solid rgba(35,38,42,.13) !important;
  background:linear-gradient(135deg,rgba(255,255,255,.68),rgba(255,255,255,.20)) !important;
  box-shadow:0 12px 32px rgba(20,24,28,.065),inset 0 1px 0 rgba(255,255,255,.9) !important;
  backdrop-filter:blur(24px) saturate(130%) !important;
  -webkit-backdrop-filter:blur(24px) saturate(130%) !important;
}
.section-title { color:#202327 !important; border-bottom-color:rgba(35,38,42,.16) !important; }
.dashboard-kicker,.dashboard-desc,.metric-note { color:#666c72 !important; }
.dashboard-value,[data-testid="stMetricValue"],
[data-testid="stMetricLabel"] { color:#17191c !important; }
.friendly {
  color:#272b2f !important;
  border-color:rgba(35,38,42,.13) !important;
  background:rgba(255,255,255,.42) !important;
}
.hint { color:#62676d !important; }
/* Monochrome liquid-glass action buttons */
.stButton > button,.stDownloadButton > button {
  color:#17191c !important;
  border:1px solid rgba(35,38,42,.22) !important;
  border-radius:13px !important;
  background:
    linear-gradient(120deg,rgba(255,255,255,.92),rgba(225,228,231,.58) 48%,rgba(255,255,255,.72)) !important;
  box-shadow:0 8px 22px rgba(20,24,28,.09),
             inset 0 1px 0 rgba(255,255,255,.98),
             inset 0 -1px 0 rgba(30,34,38,.05) !important;
  text-shadow:none !important;
}
.stButton > button:before,.stDownloadButton > button:before {
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.96),transparent) !important;
}
.stButton > button:hover,.stDownloadButton > button:hover {
  color:#08090a !important;
  transform:translateY(-3px) scale(1.012) !important;
  border-color:rgba(25,28,32,.38) !important;
  background:linear-gradient(120deg,rgba(255,255,255,.98),rgba(205,209,213,.72),rgba(255,255,255,.92)) !important;
  box-shadow:0 14px 30px rgba(20,24,28,.15),
             0 0 0 1px rgba(255,255,255,.78) inset,
             0 0 20px rgba(255,255,255,.45) !important;
}
.stButton > button:focus-visible,.stDownloadButton > button:focus-visible {
  outline:2px solid #555b61 !important; outline-offset:3px;
}
.stButton > button:active,.stDownloadButton > button:active {
  transform:translateY(0) scale(.985) !important;
}
.stTextInput input,.stTextArea textarea,
.stSelectbox [data-baseweb="select"] > div,
.stMultiSelect [data-baseweb="select"] > div {
  color:#17191c !important;
  background:rgba(255,255,255,.58) !important;
  border:1px solid rgba(35,38,42,.18) !important;
  border-radius:12px !important;
  box-shadow:inset 0 1px 2px rgba(20,24,28,.035);
}
.stTextInput input::placeholder,.stTextArea textarea::placeholder { color:#777d83 !important; }
.stTextInput input:focus,.stTextArea textarea:focus {
  border-color:rgba(35,38,42,.48) !important;
  box-shadow:0 0 0 3px rgba(35,38,42,.08) !important;
}
[data-testid="stFileUploader"] section {
  color:#202327 !important;
  border:1px dashed rgba(35,38,42,.30) !important;
  background:rgba(255,255,255,.38) !important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.9),0 10px 25px rgba(20,24,28,.05) !important;
}
[data-testid="stFileUploader"] section:hover {
  transform:translateY(-2px);
  border-color:rgba(25,28,32,.52) !important;
  box-shadow:0 0 0 3px rgba(35,38,42,.055),0 13px 28px rgba(20,24,28,.09) !important;
}
button[data-baseweb="tab"] { color:#666c72 !important; }
button[data-baseweb="tab"][aria-selected="true"] {
  color:#17191c !important;
  border-bottom-color:#292d31 !important;
}
button[data-baseweb="tab"]:hover { background:rgba(255,255,255,.42) !important; }
.stProgress > div > div { background:#b7bdc2 !important; }
.stProgress [data-testid="stProgressBar"] { background:linear-gradient(90deg,#454b51,#aeb4ba) !important; }
.score-circle {
  background:radial-gradient(circle,rgba(255,255,255,.78),transparent 70%) !important;
  box-shadow:0 0 30px rgba(30,34,38,.08),inset 0 0 22px rgba(255,255,255,.65) !important;
}
.score-circle .score-text { color:#17191c !important; }
.chip-extra { background:rgba(100,106,112,.10) !important;color:#34393e !important;border-color:rgba(50,55,60,.20) !important; }
.chip-ok { background:rgba(90,130,110,.10) !important;color:#345644 !important;border-color:rgba(70,110,90,.22) !important; }
.chip-missing { background:rgba(160,90,90,.09) !important;color:#754343 !important;border-color:rgba(140,75,75,.20) !important; }
.chip-tip { background:rgba(130,120,80,.10) !important;color:#665b32 !important;border-color:rgba(130,120,80,.20) !important; }
.review-note {
  color:#373b40 !important;
  border-color:rgba(50,54,58,.16) !important;
  background:rgba(255,255,255,.42) !important;
}
hr { border-color:rgba(35,38,42,.14) !important; }

</style>
""", unsafe_allow_html=True)


# ─── Advanced Analyzer Helpers ───────────────────────────────────────────────

def _ats_checks(text: str) -> list[dict]:
    import re
    checks = []
    lower = text.lower()
    checks.append({
        "label": "Has email address",
        "pass": bool(re.search(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)),
    })
    checks.append({
        "label": "Has phone number",
        "pass": bool(re.search(r"\d{10,}", text)),
    })
    checks.append({
        "label": "Has experience section",
        "pass": any(k in lower for k in ["experience", "work history", "employment"]),
    })
    checks.append({
        "label": "Has education section",
        "pass": any(k in lower for k in ["education", "school", "college", "university"]),
    })
    checks.append({
        "label": "Has projects section",
        "pass": any(k in lower for k in ["projects", "project", "portfolio"]),
    })
    checks.append({
        "label": "Resume length sufficient (400+ chars)",
        "pass": len(text) >= 400,
    })
    checks.append({
        "label": "No generic placeholder text",
        "pass": "your name" not in lower and "you@email.com" not in lower,
    })
    return checks


def _keyword_density(resume_text: str, jd_text: str) -> list[dict]:
    jd_keywords = [
        "python", "javascript", "react", "html", "css", "sql", "excel",
        "aws", "docker", "git", "communication", "machine learning",
        "data analysis", "rest api", "firebase", "java", "c++",
    ]
    lower = resume_text.lower()
    results = []
    for kw in jd_keywords:
        if kw in jd_text.lower():
            results.append({
                "keyword": kw,
                "found": kw in lower,
            })
    return results


# ─── Sidebar ─────────────────────────────────────────────────────────────────

def _show_sidebar():
    # Render navigation and quick stats inside Streamlit's real sidebar.
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="brand-mark">✦</div>
                <div>
                    <div class="brand-title">AI Resume Studio</div>
                    <div class="brand-subtitle">SMARTER RESUMES. BETTER CAREERS.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div class='sidebar-label'>WORKSPACE</div>", unsafe_allow_html=True)
        page = st.radio(
            "Navigation",
            ["Dashboard", "Analyze Resume", "Make Resume", "Writing Review", "About"],
            index=0,
            key="sidebar_page",
            label_visibility="collapsed",
        )
        st.markdown("<div class='sidebar-divider'></div>", unsafe_allow_html=True)
        st.markdown("<div class='sidebar-label'>QUICK STATS</div>", unsafe_allow_html=True)
        if st.session_state.get("done"):
            st.metric("Last Score", f"{st.session_state['score']}%")
            st.metric("Skills Matched", len(st.session_state.get("matched", [])))
            st.metric("Missing Skills", len(st.session_state.get("missing", [])))
        else:
            st.caption("Your analysis statistics will appear here.")
        st.markdown("<div class='sidebar-foot'>✧ &nbsp; Build a resume that reflects your real skills.</div>", unsafe_allow_html=True)
    return page


# ─── Analyze Tab ─────────────────────────────────────────────────────────────

def _show_analyze_tab():
    st.markdown('<div class="hero"><h1>Resume Analyzer</h1>'
                '<p>Upload resume + job description. Get score, skills and simple improvement tips.</p></div>',
                unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["Analyze", "Improvements", "Extracted Text", "ATS Check"])

    with tab1:
        left, right = st.columns([1.2, 1])

        with left:
            uploaded = st.file_uploader("Upload Resume (PDF/DOCX)", type=["pdf", "docx"])
            jd_choice = st.selectbox("Sample JD", ["Custom"] + list(SAMPLE_JDS.keys()))
            if jd_choice != "Custom":
                st.session_state["jd"] = SAMPLE_JDS[jd_choice]
            jd = st.text_area("Job Description",
                              value=st.session_state.get("jd", SAMPLE_JDS["Web Developer"]),
                              height=150)
            st.session_state["jd"] = jd

            c1, c2 = st.columns(2)
            analyze = c1.button("Analyze Now", use_container_width=True)
            clear = c2.button("Clear All", use_container_width=True)

            if clear:
                for k in ["done", "text", "score", "matched", "missing", "extra", "info",
                          "feedback", "tips"]:
                    st.session_state.pop(k, None)
                st.rerun()

            if analyze:
                if not uploaded:
                    st.warning("Please upload a resume.")
                elif not jd.strip():
                    st.warning("Please paste a job description.")
                else:
                    with st.spinner("Analyzing resume..."):
                        try:
                            text = extract_text(uploaded)
                        except (ValueError, RuntimeError) as exc:
                            st.error(f"Could not read this resume: {exc}")
                            st.stop()

                        if not text.strip():
                            st.error("No readable text was found. If this is a scanned PDF, use an OCR-enabled PDF or upload a DOCX file.")
                            st.stop()

                        score = get_match_score(text, jd)
                        matched, missing, extra = safe_skill_gap(text, jd)
                        info = extract_basic_info(text)
                        feedback = get_feedback(score, missing)
                        tips = suggest_improvements(score, missing, info, text)

                        st.session_state.update(
                            done=True, text=text, score=score, matched=matched,
                            missing=missing, extra=extra, info=info,
                            feedback=feedback, tips=tips
                        )
                        history = st.session_state.setdefault("history", [])
                        history.insert(0, {
                            "file": getattr(uploaded, "name", "Resume"),
                            "score": int(score),
                            "matched": len(matched),
                            "missing": len(missing),
                            "timestamp": __import__("datetime").datetime.now().strftime("%d %b %Y, %I:%M %p"),
                        })
                        del history[10:]
                    st.rerun()

            if st.session_state.get("done"):
                info = st.session_state["info"]
                c1, c2, c3 = st.columns(3)
                c1.markdown(f"<div class='glass'><b>Name</b><br>{info.get('name')}</div>",
                            unsafe_allow_html=True)
                c2.markdown(f"<div class='glass'><b>Email</b><br>{info.get('email')}</div>",
                            unsafe_allow_html=True)
                c3.markdown(f"<div class='glass'><b>Phone</b><br>{info.get('phone')}</div>",
                            unsafe_allow_html=True)

                s1, s2, s3 = st.columns(3)
                with s1:
                    st.markdown("**Matched Skills**")
                    st.markdown("".join(
                        f"<span class='skill-chip chip-ok'>{s}</span>"
                        for s in st.session_state["matched"]) or "None", unsafe_allow_html=True)
                with s2:
                    st.markdown("**Missing Skills**")
                    st.markdown("".join(
                        f"<span class='skill-chip chip-missing'>{s}</span>"
                        for s in st.session_state["missing"]) or "None", unsafe_allow_html=True)
                with s3:
                    st.markdown("**Extra Skills**")
                    st.markdown("".join(
                        f"<span class='skill-chip chip-extra'>{s}</span>"
                        for s in st.session_state["extra"][:6]) or "None", unsafe_allow_html=True)

                st.write(st.session_state["feedback"]["message"])

        with right:
            st.markdown('<div class="section-title">Match Score</div>', unsafe_allow_html=True)
            if st.session_state.get("done"):
                score = st.session_state["score"]
                st.metric("Score", f"{score}%")
                st.progress(min(score / 100, 1.0))

                color = "#4ade80" if score >= 75 else "#fde047" if score >= 50 else "#f87171"
                st.markdown(f"""
                <div class="score-circle" style="border-color: {color};">
                  <div class="score-text" style="color: {color};">{score}%</div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown('<div class="section-title">Skills Breakdown</div>', unsafe_allow_html=True)
                cols = st.columns(3)
                with cols[0]:
                    st.write("Matched")
                    for skill in st.session_state["matched"][:6]:
                        st.markdown(f"<span class='skill-chip chip-ok'>{skill}</span><br>",
                                    unsafe_allow_html=True)
                with cols[1]:
                    st.write("Missing")
                    for skill in st.session_state["missing"]:
                        st.markdown(f"<span class='skill-chip chip-missing'>{skill}</span><br>",
                                    unsafe_allow_html=True)
                with cols[2]:
                    st.write("Extra")
                    for skill in st.session_state["extra"][:6]:
                        st.markdown(f"<span class='skill-chip chip-extra'>{skill}</span><br>",
                                    unsafe_allow_html=True)

                st.write(st.session_state["feedback"]["message"])

                st.markdown('<div class="section-title">Keyword Density (from JD)</div>', unsafe_allow_html=True)
                kd = _keyword_density(st.session_state.get("text", ""), st.session_state["jd"])
                for item in kd:
                    chip = "chip-ok" if item["found"] else "chip-missing"
                    st.markdown(f"<span class='skill-chip {chip}'>{item['keyword']}</span>",
                                unsafe_allow_html=True)
            else:
                st.info("Upload a resume and click Analyze Now")

    with tab2:
        if not st.session_state.get("done"):
            st.info("Analyze first to get personalized tips.")
        else:
            st.markdown('<div class="section-title">Improvement Tips</div>', unsafe_allow_html=True)
            for i, tip in enumerate(st.session_state.get("tips", []), 1):
                st.markdown(f"""
                <div class="tip-item">
                  <span class="tip-badge">Tip {i}</span>
                  {tip}
                </div>
                """, unsafe_allow_html=True)

    with tab3:
        if st.session_state.get("text"):
            st.text_area("Extracted Text", st.session_state["text"], height=300)
        else:
            st.info("No text yet.")

    with tab4:
        if not st.session_state.get("done"):
            st.info("Analyze first to run ATS compliance check.")
        else:
            st.markdown('<div class="section-title">ATS Compatibility Check</div>', unsafe_allow_html=True)
            st.write("These checks help your resume pass automated screening systems.")
            checks = _ats_checks(st.session_state.get("text", ""))
            for check in checks:
                icon = "✅" if check["pass"] else "❌"
                cls = "ats-pass" if check["pass"] else "ats-fail"
                st.markdown(f"""
                <div class="ats-item">
                  <span>{icon} {check['label']}</span>
                  <span class="{cls}">{'PASS' if check['pass'] else 'FAIL'}</span>
                </div>
                """, unsafe_allow_html=True)
            st.markdown("---")
            st.write("**Tips:** Use standard section headings (Experience, Education, Skills), avoid tables/images, and keep formatting simple.")


# ─── Make Resume Tab ─────────────────────────────────────────────────────────

def _show_make_resume_tab():
    st.markdown('<div class="hero"><h1>Make Resume</h1>'
                '<p>Built for every student — not only top colleges. Honest skills + clear projects are enough.</p></div>',
                unsafe_allow_html=True)
    st.markdown('<div class="friendly"><b>You belong here.</b> School student, college student, fresher, '
                'career switcher — use Auto mode or fill manually.</div>', unsafe_allow_html=True)

    mode = st.radio("Choose mode", ["Auto from Job / Request", "Fill Manually"], horizontal=True)

    st.markdown("#### Common details")
    d1, d2, d3, d4 = st.columns(4)
    name = d1.text_input("Your Name", "Your Name")
    email = d2.text_input("Email", "you@email.com")
    phone = d3.text_input("Phone", "+91 9000000000")
    location = d4.text_input("Location", "Your City")

    style = st.selectbox(
        "Resume Format",
        ["modern", "minimal", "classic"],
        format_func=lambda x: {
            "modern": "Modern (blue headings)",
            "minimal": "Minimal (clean gray)",
            "classic": "Classic (formal black)"
        }[x]
    )

    photo = st.file_uploader("Optional Photo (JPG/PNG)", type=["jpg", "jpeg", "png"])
    photo_bytes = photo.read() if photo is not None else None

    if mode == "Auto from Job / Request":
        st.markdown("#### Auto Create")
        st.markdown('<div class="hint">Examples:<br>• I want an AI developer resume<br>'
                    '• I want resume for this job: [paste full JD]</div>', unsafe_allow_html=True)
        request_text = st.text_area(
            "Write your request or paste job description",
            placeholder="I want resume for this job:\nWe are hiring a Web Developer Intern. Required: HTML, CSS, JavaScript, Git...",
            height=160)
        if st.button("Create Resume Automatically", use_container_width=True):
            if not request_text.strip():
                st.warning("Please type a request or paste a job description.")
            else:
                data = auto_from_job(request_text, name, email, phone, location, style)
                st.session_state["generated_data"] = data
                st.session_state["photo_bytes"] = photo_bytes
                st.success(f"Auto resume created for: {data['role']} ({style} format)")
    else:
        role = st.selectbox("Target Role", list(ROLE_PACKS.keys()))

        if st.button("Load Template for This Role", use_container_width=True):
            pack = ROLE_PACKS[role]
            st.session_state["m_summary"] = pack["summary"]
            st.session_state["m_skills"] = pack["skills"]
            st.session_state["m_tools"] = pack["tools"]
            st.session_state["m_soft"] = pack["soft"]
            st.session_state["m_projects"] = pack["projects"]
            st.session_state["m_headline"] = pack["headline"]
            st.rerun()

        headline = st.text_input("Headline",
                                 st.session_state.get("m_headline", ROLE_PACKS[role]["headline"]))
        summary = st.text_area("Objective",
                               st.session_state.get("m_summary", ROLE_PACKS[role]["summary"]),
                               height=80)
        skills = st.text_input("Technical Skills",
                               st.session_state.get("m_skills", ROLE_PACKS[role]["skills"]))
        tools = st.text_input("Tools",
                              st.session_state.get("m_tools", ROLE_PACKS[role]["tools"]))
        soft_skills = st.text_input("Soft Skills",
                                    st.session_state.get("m_soft", ROLE_PACKS[role]["soft"]))
        languages = st.text_input("Languages", "English, Hindi")
        linkedin = st.text_input("LinkedIn (optional)", "")
        github = st.text_input("GitHub (optional)", "")
        portfolio = st.text_input("Portfolio (optional)", "")
        experience = st.text_area("Experience (optional for freshers)",
            "Student / Fresher | College & Personal Work | Present | Completed coursework and practical assignments.; Learning by building small projects.")
        projects = st.text_area("Projects",
            st.session_state.get("m_projects", ROLE_PACKS[role]["projects"]), height=100)
        education = st.text_area("Education",
            "Your Course | Your School/College | Year | Stream / key subjects", height=70)
        achievements = st.text_area("Achievements / Certificates",
            "Any certificate\nAny competition / volunteer work", height=70)
        availability = st.text_input("Availability", "Immediate — internship / full-time / part-time")
        interests = st.text_input("Interests", "Learning, teamwork, technology")
        references = st.text_input("References", "Available on request")

        if st.button("Generate Resume from Form", use_container_width=True):
            st.session_state["generated_data"] = {
                "name": name, "email": email, "phone": phone, "location": location,
                "headline": headline, "role": role, "style": style,
                "linkedin": linkedin, "github": github, "portfolio": portfolio,
                "summary": summary, "skills": skills, "tools": tools, "soft_skills": soft_skills,
                "languages": languages, "experience": experience, "projects": projects,
                "education": education, "achievements": achievements,
                "availability": availability, "interests": interests, "references": references
            }
            st.session_state["photo_bytes"] = photo_bytes
            st.success("Manual resume generated")


    if st.session_state.get("generated_data"):
        g = st.session_state["generated_data"]
        g["style"] = style
        st.markdown('<div class="section-title">Download Your Resume</div>', unsafe_allow_html=True)
        st.write(f"Role: **{g.get('role')}** · Format: **{style}** · Photo: "
                 f"**{'Yes' if st.session_state.get('photo_bytes') else 'No'}**")
        st.download_button(
            "Download DOCX",
            data=export_docx(g, st.session_state.get("photo_bytes")),
            file_name=f"{name.replace(' ', '_').lower()}_resume.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True
        )
        st.caption("Open in Word/Google Docs if you want tiny spacing edits.")

    st.markdown("---")
    st.caption("AI Resume Studio | For every student | Archit sharma")




# ─── Dashboard ───────────────────────────────────────────────────────────────

def _show_dashboard_tab():
    history = st.session_state.get("history", [])
    st.markdown(
        '<div class="hero"><h1>Welcome to your workspace</h1>'
        '<p>Your resume command center. Analyze, improve and prepare for your next opportunity.</p></div>',
        unsafe_allow_html=True,
    )
    total = len(history)
    latest = history[0]["score"] if history else 0
    average = round(sum(item["score"] for item in history) / total) if total else 0
    matched_total = sum(item["matched"] for item in history)
    c1, c2, c3, c4 = st.columns(4)
    metrics = [
        ("ANALYSES", str(total), "Resume checks in this session"),
        ("LATEST ATS MATCH", f"{latest}%" if total else "—", "Most recent analysis"),
        ("AVERAGE MATCH", f"{average}%" if total else "—", "Across this session"),
        ("SKILLS MATCHED", str(matched_total), "Matched skill occurrences"),
    ]
    for col, (label, value, desc) in zip((c1, c2, c3, c4), metrics):
        col.markdown(
            f'<div class="dashboard-card"><div class="dashboard-kicker">{label}</div>'
            f'<div class="dashboard-value">{value}</div><div class="dashboard-desc">{desc}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-title">Workspace</div>', unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        st.markdown(
            '<div class="glass"><h3>✦ Resume Analyzer</h3>'
            '<p>Compare your resume with a job description, identify skill gaps and get actionable feedback.</p></div>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            '<div class="glass"><h3>✧ Resume Builder</h3>'
            '<p>Create a structured fresher resume with role-based starting points and editable details.</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-title">Recent analysis</div>', unsafe_allow_html=True)
    if history:
        for item in history[:5]:
            score = item["score"]
            color = "#65e6b4" if score >= 75 else "#ffd479" if score >= 50 else "#ff91a4"
            st.markdown(
                f'<div class="ats-item"><span><b>{item["file"]}</b><br>'
                f'<small>{item["timestamp"]} · {item["matched"]} matched · {item["missing"]} missing</small></span>'
                f'<strong style="color:{color}">{score}%</strong></div>',
                unsafe_allow_html=True,
            )
    else:
        st.info("Your recent resume analyses will appear here after your first analysis.")
    st.caption("Session history is temporary and clears when the Streamlit session resets.")


# ─── About Tab ───────────────────────────────────────────────────────────────

def _show_about_tab():
    st.markdown('<div class="hero"><h1>About</h1>'
                '<p>Made for every student — simple, honest, practical resume help.</p></div>',
                unsafe_allow_html=True)
    st.markdown('<div class="friendly"><b>Features:</b></div>', unsafe_allow_html=True)
    st.write("• Auto mode — create resumes from job descriptions instantly")
    st.write("• Manual mode — fill in your details and pick a format")
    st.write("• Analyzer — match score, skill gap, and improvement tips")
    st.write("• ATS check — see if your resume passes automated screening")
    st.write("• DOCX export — download and edit in Word or Google Docs")
    st.write("• Optional photo and 3 professional formats")
    st.markdown("---")
    st.caption("AI Resume Studio | For every student | Archit sharma")



# ─── Writing Review (responsible authorship support) ──────────────────────────

def _writing_signals(text: str) -> dict:
    """Flag generic writing patterns only; this is not an AI-authorship detector."""
    content = (text or "").strip()
    lower = content.lower()
    generic_phrases = [
        "results-driven", "passionate professional", "dynamic individual",
        "proven track record", "highly motivated", "team player",
        "leverage my skills", "synergy", "detail-oriented professional",
        "excellent communication skills", "hardworking and dedicated",
    ]
    matches = [phrase for phrase in generic_phrases if phrase in lower]
    words = re.findall(r"[a-zA-Z][a-zA-Z'-]*", lower)
    word_counts = {}
    for word in words:
        if len(word) > 4:
            word_counts[word] = word_counts.get(word, 0) + 1
    repeated = sorted(
        [(word, count) for word, count in word_counts.items() if count >= 4],
        key=lambda item: (-item[1], item[0])
    )[:6]
    sentences = [part.strip() for part in re.split(r"[.!?]+", content) if part.strip()]
    evidence_terms = ["built", "created", "developed", "tested", "improved",
                      "measured", "reduced", "increased", "designed", "implemented"]
    evidence_count = sum(1 for sentence in sentences
                         if any(term in sentence.lower() for term in evidence_terms))
    return {
        "characters": len(content),
        "words": len(words),
        "sentences": len(sentences),
        "generic_phrases": matches,
        "repeated_words": repeated,
        "evidence_sentences": evidence_count,
    }


def _show_writing_review_tab():
    st.markdown(
        '<div class="hero"><h1>Writing Review</h1>'
        '<p>Make resume content clearer, more specific and genuinely yours.</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="review-note"><b>Important:</b> No tool can reliably determine whether text was written by AI. '
        'This review checks generic phrases, repetition and lack of concrete evidence; it does not assign an AI score '
        'or promise to bypass AI detectors.</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-title">1 · Review your resume text</div>', unsafe_allow_html=True)
    resume_text = st.text_area(
        "Paste your summary, experience or project section",
        height=210,
        placeholder="Paste the resume section you want to improve...",
        key="writing_review_input",
    )
    if st.button("Review writing quality", key="review_writing_btn", use_container_width=True):
        if not resume_text.strip():
            st.warning("Paste a resume section first.")
        else:
            st.session_state["writing_review_result"] = _writing_signals(resume_text)

    result = st.session_state.get("writing_review_result")
    if result:
        st.markdown('<div class="section-title">Writing quality signals</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        c1.metric("Words", result["words"])
        c2.metric("Sentences", result["sentences"])
        c3.metric("Specific action sentences", result["evidence_sentences"])
        if result["generic_phrases"]:
            st.warning("Consider replacing these broad phrases with specific evidence:")
            for phrase in result["generic_phrases"]:
                st.write(f"• {phrase}")
        else:
            st.success("No common generic phrases were found in this short phrase check.")
        if result["repeated_words"]:
            st.write("Frequently repeated words:")
            st.write(", ".join(f"{word} ({count})" for word, count in result["repeated_words"]))
        st.caption("These are editing signals, not proof of AI authorship. Human and AI-written text can share these patterns.")

    st.markdown('<div class="section-title">2 · Build a more personal, evidence-based project bullet</div>',
                unsafe_allow_html=True)
    st.caption("Use details that are true. Do not add invented metrics, skills or responsibilities.")
    role = st.text_input("Target role", placeholder="e.g. Python Developer Intern", key="auth_role")
    project = st.text_input("Project or experience", placeholder="e.g. Grocery Go Android app", key="auth_project")
    contribution = st.text_area("What did you personally do?", placeholder="Describe the task you completed.", key="auth_contribution")
    tools_used = st.text_input("Tools / technologies actually used", placeholder="e.g. Kotlin, Jetpack Compose, SQLite", key="auth_tools")
    outcome = st.text_input("Outcome or evidence (optional)", placeholder="e.g. Added product search and category filtering", key="auth_outcome")

    if st.button("Create an evidence-based draft", key="auth_draft_btn", use_container_width=True):
        missing = [label for label, value in [
            ("target role", role), ("project", project),
            ("your contribution", contribution), ("tools used", tools_used)
        ] if not value.strip()]
        if missing:
            st.warning("Please add: " + ", ".join(missing) + ".")
        else:
            draft = f"{project.strip()}: {contribution.strip()} using {tools_used.strip()}."
            if outcome.strip():
                draft += f" {outcome.strip()}."
            st.session_state["authentic_draft"] = draft

    if st.session_state.get("authentic_draft"):
        st.text_area("Editable draft — verify every detail before using", value=st.session_state["authentic_draft"],
                     height=120, key="auth_draft_output")
        st.caption("This draft is based only on the facts you entered. Edit it to match your actual contribution and voice.")


# ─── Helper functions ────────────────────────────────────────────────────────

import re


def detect_role_from_text(text: str) -> str:
    t = (text or "").lower()
    if any(k in t for k in ["machine learning", "ai developer", "nlp", "deep learning", "data scientist"]):
        return "AI Developer"
    if any(k in t for k in ["full stack", "fullstack", "react", "node.js", "frontend", "backend"]):
        return "Full Stack Developer"
    if any(k in t for k in ["data analyst", "power bi", "excel", "sql analyst"]):
        return "Data Analyst"
    if any(k in t for k in ["web developer", "html", "css", "javascript", "website"]):
        return "Web Developer"
    return "General Fresher"


def auto_from_job(job_text, name, email, phone, location, style):
    role = detect_role_from_text(job_text)
    pack = ROLE_PACKS[role]
    base_skills = [s.strip() for s in pack["skills"].split(",")]
    job_l = job_text.lower()
    extra = []
    for skill in ["python", "java", "javascript", "react", "html", "css", "sql", "excel",
                  "firebase", "git", "docker", "aws", "pandas", "machine learning", "communication"]:
        if skill in job_l and skill not in ",".join(base_skills).lower():
            extra.append("SQL" if skill == "sql" else skill.title())
    skills = ", ".join(base_skills + extra[:6])
    return {
        "name": name, "email": email, "phone": phone, "location": location,
        "headline": pack["headline"], "role": role, "style": style,
        "linkedin": "LinkedIn", "github": "GitHub", "portfolio": "",
        "summary": pack["summary"] + " This resume is tailored toward the provided job description.",
        "skills": skills, "tools": pack["tools"], "soft_skills": pack["soft"],
        "languages": "English, Hindi",
        "experience": "Student / Fresher | Academic & Personal Work | Present | "
                      "Focused on learning by building practical projects.; Ready for internship responsibilities.",
        "projects": pack["projects"],
        "education": "Your Degree | Your College / School | Year | Add your stream and key subjects",
        "achievements": "Academic coursework completed\nCertificates (add if any)\nProjects completed",
        "availability": "Immediate — internship / full-time / part-time / remote",
        "interests": "Learning, projects, teamwork",
        "references": "Available on request"
    }


def suggest_improvements(score, missing, basic_info, resume_text):
    tips = []
    if basic_info.get("email") in ["", "Not found", None]:
        tips.append("Add a clear email at the top.")
    if basic_info.get("phone") in ["", "Not found", None]:
        tips.append("Add your phone number.")
    if missing:
        tips.append("If you know these, add them: " + ", ".join(missing[:5]) + ".")
    if score < 55:
        tips.append("Rewrite objective for this exact job.")
        tips.append("Add 2 project points with tools you used.")
    else:
        tips.append("Good start. Keep skills matched to the JD.")
    if len(resume_text or "") < 450:
        tips.append("Add a bit more detail in projects/education.")
    out = []
    for t in tips:
        if t not in out:
            out.append(t)
    return out[:7]


# ─── Main ────────────────────────────────────────────────────────────────────


if "history" not in st.session_state:
    st.session_state["history"] = []

page = _show_sidebar()

if page == "Dashboard":
    _show_dashboard_tab()
elif page == "Analyze Resume":
    _show_analyze_tab()
elif page == "Make Resume":
    _show_make_resume_tab()
elif page == "Writing Review":
    _show_writing_review_tab()
else:
    _show_about_tab()
