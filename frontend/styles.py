"""Custom CSS for ScholarshipSaathi. Styles only cosmetic layers; Streamlit widgets keep working."""
import streamlit as st

NAVY = "#1e1b4b"
INDIGO_DARK = "#312e81"
INDIGO = "#4f46e5"
TEAL = "#0d9488"

CSS = f"""
<style>
/* No web fonts: the app makes no calls to outside services except Param 2. System fonts only. */

html, body, [class*="css"], .stMarkdown, .stTextInput, .stButton, .stSelectbox {{
  font-family: 'Inter', 'Segoe UI', 'Nirmala UI', system-ui, -apple-system, sans-serif;
}}
.stApp {{ background: #f6f7fb; }}
.block-container {{ padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1180px; }}
header[data-testid="stHeader"] {{ background: transparent; }}

/* ================= sidebar ================= */
[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, {NAVY} 0%, #26215f 60%, {INDIGO_DARK} 100%);
  border-right: none;
}}
[data-testid="stSidebar"] > div:first-child {{ padding-top: 0; }}
[data-testid="stSidebarHeader"] {{ height: 2.2rem; min-height: 0; padding: .4rem .8rem 0; margin-bottom: 0; }}
[data-testid="stSidebarUserContent"] {{ padding: 0 1rem 1.5rem; }}
[data-testid="stSidebar"] * {{ color: #e0e7ff; font-family: 'Plus Jakarta Sans', 'Inter', 'Segoe UI', sans-serif; }}
[data-testid="stSidebar"] [data-testid="stIconMaterial"], [data-testid="stSidebar"] .material-symbols-rounded {{ font-family: 'Material Symbols Rounded' !important; }}

.ss-brand {{ display: flex; align-items: center; gap: .7rem; padding: 0 .35rem 1.1rem;
  border-bottom: 1px solid rgba(255,255,255,.08); margin-bottom: 1rem; }}
.ss-logo {{ display: grid; place-items: center; width: 2.4rem; height: 2.4rem; border-radius: 12px; font-size: 1.2rem;
  background: linear-gradient(135deg, {TEAL}, {INDIGO}); box-shadow: 0 6px 16px rgba(13,148,136,.35); flex-shrink: 0; }}
.ss-brand-name {{ font-size: 1.08rem; font-weight: 800; color: #fff !important; letter-spacing: -.015em; line-height: 1.15; white-space: nowrap; }}
.ss-tagline {{ font-size: .7rem; font-weight: 500; color: #a5b4fc !important; margin-top: .2rem; line-height: 1.4; }}
.ss-nav-label {{ font-size: .68rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;
  color: #818cf8 !important; padding: 0 .6rem; margin-bottom: .35rem; }}

/* nav links: no buttons, a soft glide + accent bar on hover / active */
.st-key-ss_nav {{ gap: .95rem !important; }}
.st-key-ss_nav [data-testid="stElementContainer"], .st-key-ss_nav [data-testid="stPageLink"] {{ margin: 0 !important; }}
.st-key-ss_nav [data-testid="stPageLink"] > div {{ min-height: 0 !important; padding: 0 !important; height: auto !important; }}
.st-key-ss_nav [data-testid="stPageLink-NavLink"] {{ height: auto !important; min-height: 0 !important; line-height: 1.3; }}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(style) {{ display: none; }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {{
  position: relative; display: flex; align-items: center; gap: .7rem;
  padding: .42rem .8rem; margin: 0; border-radius: 12px; background: transparent; min-height: 0;
  transition: background .2s ease, transform .2s ease, padding-left .2s ease;
}}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]::before {{
  content: ""; position: absolute; left: 0; top: 22%; bottom: 22%; width: 3px; border-radius: 3px;
  background: #5eead4; transform: scaleY(0); transition: transform .2s ease;
}}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover {{
  background: rgba(255,255,255,.07); padding-left: 1.05rem;
}}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover::before {{ transform: scaleY(.6); }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"][aria-current="page"],
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"].active {{
  background: linear-gradient(90deg, rgba(94,234,212,.16), rgba(129,140,248,.10));
  box-shadow: inset 0 0 0 1px rgba(255,255,255,.06);
}}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"][aria-current="page"]::before {{ transform: scaleY(1); }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] p,
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] span {{ font-size: .9rem; font-weight: 600; color: #c7d2fe !important; letter-spacing: .005em; }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"][aria-current="page"] p,
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"][aria-current="page"] span {{ color: #fff !important; font-weight: 700; }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover p {{ color: #fff !important; }}
.ss-side-foot {{ margin-top: 1.6rem; padding: .9rem .8rem; border-radius: 12px; background: rgba(255,255,255,.05);
  font-size: .72rem; line-height: 1.5; color: #a5b4fc !important; }}

/* ================= hero ================= */
.ss-hero {{
  position: relative; overflow: hidden;
  background: radial-gradient(circle at 88% 10%, rgba(45,212,191,.38), transparent 42%),
              radial-gradient(circle at 70% 120%, rgba(129,140,248,.45), transparent 45%),
              linear-gradient(135deg, {NAVY} 0%, {INDIGO_DARK} 55%, {INDIGO} 100%);
  border-radius: 24px; padding: 2.4rem 2.4rem 2.1rem; color: #fff; margin-bottom: 1.3rem;
  box-shadow: 0 18px 40px rgba(30,27,75,.22);
}}
.ss-hero::after {{ content: ""; position: absolute; inset: 0;
  background-image: radial-gradient(rgba(255,255,255,.09) 1px, transparent 1px); background-size: 22px 22px;
  mask-image: linear-gradient(90deg, transparent 40%, #000); -webkit-mask-image: linear-gradient(90deg, transparent 40%, #000); }}
.ss-hero-inner {{ position: relative; z-index: 1; display: flex; gap: 2rem; align-items: center; justify-content: space-between; }}
.ss-hero h1 {{ color: #fff; font-size: 2.05rem; font-weight: 800; margin: 0 0 .55rem; line-height: 1.18; letter-spacing: -.025em; }}
.ss-hero h1 .hl {{ background: linear-gradient(90deg, #5eead4, #a5b4fc); -webkit-background-clip: text; background-clip: text; color: transparent; }}
.ss-hero p {{ color: #e0e7ff; font-size: 1.03rem; margin: 0; max-width: 640px; line-height: 1.6; }}
.ss-hero .ss-kicker {{ display:inline-flex; gap:.4rem; align-items:center; background: rgba(255,255,255,.12); color:#ccfbf1;
  padding: .28rem .8rem; border-radius: 999px; font-size: .78rem; font-weight: 600; margin-bottom: .9rem;
  border: 1px solid rgba(255,255,255,.14); }}
.ss-langs {{ display: grid; grid-template-columns: repeat(2, auto); gap: .55rem; flex-shrink: 0; }}
.ss-lang {{ background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.16); border-radius: 14px;
  padding: .55rem .9rem; font-weight: 700; font-size: 1rem; text-align: center; color: #fff;
  backdrop-filter: blur(4px); animation: ss-float 6s ease-in-out infinite; }}
.ss-lang:nth-child(2) {{ animation-delay: -1.5s; }} .ss-lang:nth-child(3) {{ animation-delay: -3s; }}
.ss-lang:nth-child(4) {{ animation-delay: -4.5s; }}
.ss-lang small {{ display:block; font-size: .64rem; font-weight: 500; color: #c7d2fe; letter-spacing: .04em; }}
@keyframes ss-float {{ 0%,100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-5px); }} }}
@media (max-width: 900px) {{ .ss-langs {{ display: none; }} .ss-hero h1 {{ font-size: 1.8rem; }} }}

/* ================= page headers ================= */
.ss-page-title {{ font-size: 1.75rem; font-weight: 800; color: {NAVY}; margin: 0 0 .25rem; letter-spacing: -.02em; }}
.ss-page-sub {{ color: #64748b; margin-bottom: 1.3rem; font-size: .98rem; }}
.ss-pagehead {{ position: relative; overflow: hidden; display: flex; align-items: center; gap: 1.1rem;
  background: radial-gradient(circle at 92% 0%, rgba(45,212,191,.35), transparent 40%),
              linear-gradient(120deg, {NAVY} 0%, {INDIGO_DARK} 60%, {INDIGO} 100%);
  border-radius: 20px; padding: 1.5rem 1.7rem; margin-bottom: 1.4rem; box-shadow: 0 14px 32px rgba(30,27,75,.18); }}
.ss-pagehead::after {{ content: ""; position: absolute; inset: 0; pointer-events: none;
  background-image: radial-gradient(rgba(255,255,255,.08) 1px, transparent 1px); background-size: 20px 20px;
  mask-image: linear-gradient(90deg, transparent 50%, #000); -webkit-mask-image: linear-gradient(90deg, transparent 50%, #000); }}
.ss-pagehead-ic {{ display: grid; place-items: center; width: 3.1rem; height: 3.1rem; border-radius: 14px; flex-shrink: 0;
  background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.18); color: #5eead4; }}
.ss-pagehead-t {{ font-family: 'Plus Jakarta Sans', 'Inter', sans-serif; color: #fff; font-size: 1.55rem; font-weight: 800; letter-spacing: -.02em; line-height: 1.2; }}
.ss-pagehead-s {{ color: #c7d2fe; font-size: .93rem; margin-top: .2rem; }}
.ss-h-sub {{ color: #64748b; font-size: .86rem; margin: -.45rem 0 .8rem; }}
.ss-h {{ font-family: 'Plus Jakarta Sans', 'Inter', sans-serif; font-size: 1.15rem; font-weight: 800; color: {NAVY}; margin: 1.4rem 0 .7rem; letter-spacing: -.01em; }}

/* ================= stat tiles ================= */
.ss-stats {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .9rem; margin-bottom: .4rem; }}
@media (max-width: 1000px) {{ .ss-stats {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
.ss-stat {{ display: flex; gap: .8rem; align-items: center; background: #fff; border: 1px solid #e8eaf3;
  border-radius: 16px; padding: .95rem 1rem; box-shadow: 0 1px 3px rgba(15,23,42,.04); min-height: 84px; min-width: 0;
  transition: transform .2s ease, box-shadow .2s ease; }}
.ss-stat > div:last-child {{ min-width: 0; }}
.ss-stat:hover {{ transform: translateY(-2px); box-shadow: 0 10px 24px rgba(49,46,129,.10); }}
.ss-stat .ic {{ display: grid; place-items: center; width: 2.5rem; height: 2.5rem; border-radius: 12px;
  background: #eef2ff; color: {INDIGO}; flex-shrink: 0; }}
.ss-stat .ic.teal {{ background: #ccfbf1; color: {TEAL}; }} .ss-stat .ic.amber {{ background: #fef3c7; color: #b45309; }}
.ss-stat .ic.rose {{ background: #ffe4e6; color: #be123c; }}
.ss-stat .v {{ font-family: 'Plus Jakarta Sans', 'Inter', sans-serif; font-size: 1.22rem; font-weight: 800; color: {NAVY};
  line-height: 1.15; white-space: nowrap; overflow: hidden; text-overflow: clip; }}
.ss-stat .l {{ font-size: .76rem; color: #64748b; margin-top: .15rem; line-height: 1.3; }}

/* ================= sources strip & steps ================= */
.ss-sources {{ display: flex; flex-wrap: wrap; align-items: center; gap: .45rem; margin: 1rem 0 .3rem; }}
.ss-sources .t {{ font-size: .75rem; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: .08em; margin-right: .3rem; }}
.ss-src {{ font-size: .78rem; font-weight: 600; color: #475569; background: #fff; border: 1px solid #e2e8f0;
  border-radius: 999px; padding: .22rem .7rem; }}
.ss-steps {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: .9rem; margin: .2rem 0 1rem; }}
.ss-step {{ background: #fff; border: 1px solid #e8eaf3; border-radius: 16px; padding: 1rem 1.1rem; }}
.ss-step .n {{ display: inline-grid; place-items: center; width: 1.7rem; height: 1.7rem; border-radius: 50%;
  background: {INDIGO}; color: #fff; font-weight: 800; font-size: .8rem; margin-bottom: .45rem; }}
.ss-step .h {{ font-weight: 700; color: {NAVY}; font-size: .95rem; }}
.ss-step .d {{ font-size: .84rem; color: #64748b; line-height: 1.5; margin-top: .15rem; }}
@media (max-width: 900px) {{ .ss-steps {{ grid-template-columns: 1fr; }} }}

/* ================= search form ================= */
[data-testid="stForm"] {{ background: #fff; border: 1px solid #e2e5f1 !important; border-radius: 20px !important;
  padding: 1.3rem 1.4rem 1.1rem !important; box-shadow: 0 10px 30px rgba(49,46,129,.08); }}
.stTextInput input {{ border-radius: 12px; font-size: 1.02rem; padding: .75rem .95rem; }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button {{
  background: linear-gradient(90deg, {INDIGO}, {TEAL}); border: none; color: #fff; font-weight: 700;
  border-radius: 12px; padding: .65rem 1rem; transition: filter .2s ease, transform .2s ease, box-shadow .2s ease; }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button:hover {{
  filter: brightness(1.08); transform: translateY(-1px); box-shadow: 0 8px 20px rgba(79,70,229,.3); color: #fff; }}

/* example chips */
.ss-ex-label {{ font-size: .8rem; color: #64748b; font-weight: 600; margin: .9rem 0 .4rem; }}
.st-key-ss_examples button {{
  background: #fff; border: 1px solid #dfe3f0; border-radius: 999px; color: {INDIGO_DARK};
  font-weight: 500; font-size: .85rem; padding: .35rem .9rem; min-height: 0;
  transition: all .2s ease; text-align: left; justify-content: flex-start; }}
.st-key-ss_examples button:hover {{ border-color: {INDIGO}; background: #eef2ff; color: {INDIGO}; transform: translateY(-1px); }}
.st-key-ss_examples button {{ height: 100%; }}
.st-key-ss_examples button p {{ white-space: normal; line-height: 1.35; }}

/* ================= banners ================= */
.ss-banner {{ border-radius: 14px; padding: .75rem 1rem; font-size: .9rem; margin: .4rem 0 1rem; border: 1px solid; }}
.ss-banner.ok {{ background: #f0fdfa; border-color: #99f6e4; color: #115e59; }}
.ss-banner.warn {{ background: #fffbeb; border-color: #fcd34d; color: #92400e; }}
.ss-banner.info {{ background: #eef2ff; border-color: #c7d2fe; color: {INDIGO_DARK}; }}

/* ================= scholarship cards ================= */
div[class*="st-key-card_"] {{
  background: #fff; border-radius: 18px !important; border: 1px solid #e6e8f2 !important;
  box-shadow: 0 1px 3px rgba(15,23,42,.04); transition: box-shadow .25s ease, transform .25s ease, border-color .25s ease;
  position: relative; overflow: hidden; padding: 1.25rem 1.35rem 1rem !important;
}}
div[class*="st-key-card_"]::before {{ content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 4px;
  background: linear-gradient(180deg, {INDIGO}, {TEAL}); opacity: 0; transition: opacity .25s ease; }}
div[class*="st-key-card_"]:hover {{ box-shadow: 0 14px 34px rgba(49,46,129,.12); border-color: #c7d2fe !important; transform: translateY(-2px); }}
div[class*="st-key-card_"]:hover::before {{ opacity: 1; }}
.ss-card-title {{ font-size: 1.14rem; font-weight: 750; color: {NAVY}; margin: 0 0 .2rem; line-height: 1.35; letter-spacing: -.01em; }}
.ss-card-auth {{ font-size: .84rem; color: #64748b; margin-bottom: .6rem; }}
.ss-card-desc {{ font-size: .93rem; color: #334155; margin: .45rem 0 .8rem; line-height: 1.6; }}
.ss-meta {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .6rem 1.2rem; padding: .75rem 1rem;
  background: #f8f9fd; border-radius: 12px; margin-bottom: .9rem; }}
@media (max-width: 900px) {{ .ss-meta {{ grid-template-columns: 1fr; }} }}
.ss-meta .m {{ display: flex; flex-direction: column; gap: .1rem; min-width: 0; }}
.ss-meta .mk {{ font-size: .68rem; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; color: #94a3b8; }}
.ss-meta .mv {{ font-size: .86rem; font-weight: 600; color: {NAVY}; }}
.ss-two {{ display: grid; grid-template-columns: 1fr 1fr; gap: .9rem; margin-bottom: .7rem; }}
@media (max-width: 900px) {{ .ss-two {{ grid-template-columns: 1fr; }} }}
.ss-box {{ border-left: 3px solid #c7d2fe; padding-left: .8rem; }}
.ss-box .k {{ font-size: .7rem; text-transform: uppercase; letter-spacing: .06em; color: {INDIGO}; font-weight: 700; margin-bottom: .25rem; }}
.ss-box .v {{ font-size: .88rem; color: #1e293b; line-height: 1.55; }}
.ss-field .k {{ font-size: .72rem; text-transform: uppercase; letter-spacing: .05em; color: #94a3b8; font-weight: 600; }}
.ss-field .v {{ font-size: .88rem; color: #1e293b; line-height: 1.45; }}
.ss-links {{ margin: .2rem 0 .6rem; }}
.ss-links a {{ font-size: .86rem; font-weight: 600; color: {INDIGO} !important; text-decoration: none; margin-right: 1.1rem;
  border-bottom: 1px solid transparent; transition: border-color .2s ease; }}
.ss-links a:hover {{ border-bottom-color: {INDIGO}; }}
.ss-score {{ float: right; background: #f0fdfa; color: {TEAL}; border: 1px solid #99f6e4; border-radius: 10px;
  padding: .25rem .6rem; font-size: .78rem; font-weight: 700; margin-left: .5rem; }}

/* card action buttons: quiet ghost style */
div[class*="st-key-card_"] .stButton button, div[class*="st-key-card_"] [data-testid="stPopover"] button {{
  background: #f6f7fb; border: 1px solid transparent; border-radius: 10px; color: {INDIGO_DARK};
  font-weight: 600; font-size: .84rem; transition: all .2s ease; }}
div[class*="st-key-card_"] .stButton button:hover, div[class*="st-key-card_"] [data-testid="stPopover"] button:hover {{
  background: #eef2ff; border-color: #c7d2fe; color: {INDIGO}; }}

/* ================= pills ================= */
.ss-pill {{ display: inline-block; padding: .16rem .65rem; border-radius: 999px; font-size: .73rem; font-weight: 600;
  margin: 0 .3rem .3rem 0; border: 1px solid transparent; white-space: nowrap; }}
.ss-pill.indigo {{ background: #eef2ff; color: {INDIGO_DARK}; border-color: #c7d2fe; }}
.ss-pill.teal {{ background: #f0fdfa; color: #115e59; border-color: #99f6e4; }}
.ss-pill.green {{ background: #f0fdf4; color: #166534; border-color: #bbf7d0; }}
.ss-pill.amber {{ background: #fffbeb; color: #92400e; border-color: #fde68a; }}
.ss-pill.red {{ background: #fef2f2; color: #991b1b; border-color: #fecaca; }}
.ss-pill.gray {{ background: #f8fafc; color: #475569; border-color: #e2e8f0; }}

/* ================= passages / detail ================= */
.ss-passage {{ border-left: 3px solid {TEAL}; background: #f8fafc; padding: .5rem .8rem; border-radius: 0 8px 8px 0;
  font-size: .87rem; color: #334155; margin-bottom: .45rem; }}
.ss-passage .sec {{ font-size: .7rem; font-weight: 700; text-transform: uppercase; color: {TEAL}; letter-spacing: .05em; }}
.ss-section-h {{ font-size: .8rem; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; color: {INDIGO}; margin: 1rem 0 .25rem; }}
.ss-disclaimer {{ background: #fffbeb; border: 1px solid #fde68a; color: #78350f; border-radius: 12px; padding: .75rem .95rem; font-size: .85rem; margin-top: 1rem; }}
.ss-empty {{ text-align: center; padding: 2.4rem 1rem; color: #64748b; background: #fff; border: 1px dashed #cbd5e1; border-radius: 18px; }}
.ss-empty .ic {{ display: none; }}
.ss-empty .t {{ font-weight: 700; color: {NAVY}; margin: .3rem 0; font-size: 1.05rem; }}

/* ================= compare table ================= */
.ss-compare {{ width: 100%; border-collapse: separate; border-spacing: 0; font-size: .88rem; background: #fff;
  border: 1px solid #e2e8f0; border-radius: 16px; overflow: hidden; }}
.ss-compare th, .ss-compare td {{ padding: .7rem .85rem; vertical-align: top; border-bottom: 1px solid #f1f5f9; text-align: left; }}
.ss-compare thead th {{ background: {NAVY}; color: #fff; font-weight: 700; }}
.ss-compare td.lbl {{ font-weight: 700; color: {INDIGO_DARK}; width: 17%; background: #f8fafc; }}
.ss-compare tr.diff td {{ background: #fefce8; }}
.ss-compare tr.diff td.lbl {{ background: #fef9c3; }}
.ss-compare a {{ color: {INDIGO}; font-weight: 600; }}

/* ================= widgets polish ================= */
.stButton > button, .stLinkButton > a {{ border-radius: 10px; font-weight: 600; }}
div[data-testid="stExpander"] details {{ border-radius: 14px; border-color: #e6e8f2; }}
/* ================= creative layer ================= */
.ss-hero {{ background-size: 160% 160%; animation: ss-mesh 18s ease-in-out infinite alternate; }}
@keyframes ss-mesh {{ 0% {{ background-position: 0% 0%; }} 100% {{ background-position: 100% 100%; }} }}
.ss-hero .ss-kicker .pulse {{ width: .5rem; height: .5rem; border-radius: 50%; background: #5eead4;
  box-shadow: 0 0 0 0 rgba(94,234,212,.7); animation: ss-pulse 1.8s infinite; }}
@keyframes ss-pulse {{ 0% {{ box-shadow: 0 0 0 0 rgba(94,234,212,.7); }} 70% {{ box-shadow: 0 0 0 9px rgba(94,234,212,0); }} 100% {{ box-shadow: 0 0 0 0 rgba(94,234,212,0); }} }}
.ss-hero-copy {{ flex: 1 1 auto; min-width: 0; }}
.ss-floats {{ position: absolute; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; }}
.ss-float {{ position: absolute; white-space: nowrap; font-weight: 700; color: rgba(255,255,255,.10);
  font-family: 'Nirmala UI', 'Segoe UI', sans-serif; animation-name: ss-floaty; animation-timing-function: ease-in-out;
  animation-iteration-count: infinite; will-change: transform, opacity; }}
.ss-float.f1 {{ color: rgba(153,246,228,.12); }} .ss-float.f2 {{ color: rgba(199,210,254,.12); }}
@keyframes ss-floaty {{
  0%   {{ transform: translate(0, 0) rotate(-2deg); opacity: .55; }}
  25%  {{ transform: translate(14px, -16px) rotate(1deg); opacity: 1; }}
  50%  {{ transform: translate(-6px, -30px) rotate(2deg); opacity: .7; }}
  75%  {{ transform: translate(-16px, -12px) rotate(-1deg); opacity: 1; }}
  100% {{ transform: translate(0, 0) rotate(-2deg); opacity: .55; }} }}
@keyframes ss-drift {{ 0%,100% {{ transform: translate(0,0) rotate(0); }} 50% {{ transform: translate(8px,-12px) rotate(6deg); }} }}
.ss-asking {{ position: relative; flex: 0 0 300px; background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.16);
  border-radius: 18px; padding: .95rem 1.1rem; backdrop-filter: blur(6px); }}
.ss-asking .cap {{ font-size: .7rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: #99f6e4; }}
.ss-rot-wrap {{ position: relative; height: 4.6rem; margin: .45rem 0 .5rem; }}
.ss-rot {{ position: absolute; inset: 0; opacity: 0; animation: ss-rot 18s infinite; color: #fff; font-weight: 600;
  font-size: 1.02rem; line-height: 1.45; background: rgba(15,23,42,.25); border-radius: 12px; padding: .55rem .75rem; }}
.ss-rot .lg {{ display: inline-block; font-size: .66rem; font-weight: 700; color: #1e1b4b; background: #5eead4;
  border-radius: 999px; padding: .05rem .5rem; margin-right: .45rem; vertical-align: 2px; }}
.ss-rot::after {{ content: "▍"; color: #5eead4; margin-left: .15rem; animation: ss-blink 1s steps(1) infinite; }}
@keyframes ss-blink {{ 50% {{ opacity: 0; }} }}
@keyframes ss-rot {{ 0% {{ opacity: 0; transform: translateY(10px); }} 3% {{ opacity: 1; transform: none; }}
  14% {{ opacity: 1; transform: none; }} 17% {{ opacity: 0; transform: translateY(-10px); }} 100% {{ opacity: 0; }} }}
.ss-arrow {{ font-size: .76rem; color: #c7d2fe; }} .ss-arrow b {{ color: #5eead4; }} .ss-arrow span {{ color: #e0e7ff; font-weight: 600; }}
@media (max-width: 1000px) {{ .ss-asking {{ display: none; }} }}


/* quick-start "describe yourself" tiles */
.st-key-ss_needs button {{ background: linear-gradient(135deg, #ffffff, #f5f3ff); border: 1px solid #e0e7ff; border-radius: 14px;
  color: #312e81; font-weight: 650; padding: .7rem .8rem; min-height: 3.1rem; justify-content: flex-start;
  transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease, background .2s ease; }}
.st-key-ss_needs button:hover {{ transform: translateY(-3px); border-color: #818cf8; color: #4f46e5;
  box-shadow: 0 10px 22px rgba(79,70,229,.16); background: linear-gradient(135deg, #eef2ff, #f0fdfa); }}
.st-key-ss_needs button [data-testid="stIconMaterial"] {{ color: #0d9488; font-size: 1.25rem; }}

/* search box: glowing focus */
[data-testid="stForm"]:focus-within {{ box-shadow: 0 0 0 3px rgba(94,234,212,.35), 0 14px 34px rgba(49,46,129,.12); }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button {{ background-size: 200% 100%;
  background-image: linear-gradient(90deg, #4f46e5, #0d9488, #4f46e5); animation: ss-shine 6s linear infinite; }}
@keyframes ss-shine {{ from {{ background-position: 0% 0; }} to {{ background-position: 200% 0; }} }}

/* cards */
div[class*="st-key-card_"] {{ animation: ss-rise .45s ease both; }}
@keyframes ss-rise {{ from {{ opacity: 0; transform: translateY(12px); }} to {{ opacity: 1; transform: none; }} }}
.ss-card-top {{ display: flex; gap: .85rem; align-items: flex-start; }}
.ss-card-head {{ min-width: 0; flex: 1; }}
.ss-avatar {{ flex-shrink: 0; display: grid; place-items: center; width: 2.7rem; height: 2.7rem; border-radius: 14px;
  background: linear-gradient(135deg, #4f46e5, #0d9488); color: #fff; font-weight: 800; font-size: .74rem; letter-spacing: .02em;
  box-shadow: 0 6px 14px rgba(79,70,229,.25); }}
.ss-card-sub {{ font-size: .9rem; color: #4338ca; font-weight: 600; margin: -.05rem 0 .15rem; }}
.ss-pills {{ margin-top: .45rem; }}
.ss-ribbon {{ position: absolute; top: 0; right: 0; background: linear-gradient(90deg, #f59e0b, #f97316); color: #fff;
  font-size: .72rem; font-weight: 800; padding: .28rem .9rem; border-bottom-left-radius: 12px; letter-spacing: .03em; z-index: 2; }}
.ss-meter {{ height: 6px; border-radius: 999px; background: #eef2ff; margin: .55rem 0 .2rem; overflow: hidden; }}
.ss-meter span {{ display: block; height: 100%; border-radius: 999px; background: linear-gradient(90deg, #0d9488, #4f46e5);
  animation: ss-grow .9s ease both; transform-origin: left; }}
@keyframes ss-grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
.ss-due {{ display: inline-flex; align-items: center; gap: .35rem; padding: .16rem .65rem; border-radius: 999px;
  font-size: .73rem; font-weight: 700; margin: 0 .3rem .3rem 0; border: 1px solid; }}
.ss-due i {{ width: .45rem; height: .45rem; border-radius: 50%; background: currentColor; }}
.ss-due.hot {{ background: #fef2f2; color: #b91c1c; border-color: #fecaca; }} .ss-due.hot i {{ animation: ss-blink 1s steps(1) infinite; }}
.ss-due.warm {{ background: #fffbeb; color: #b45309; border-color: #fde68a; }}
.ss-due.cool {{ background: #f0fdf4; color: #15803d; border-color: #bbf7d0; }}
.ss-due.past {{ background: #f8fafc; color: #64748b; border-color: #e2e8f0; }}
.ss-langtag {{ display: inline-block; font-size: .68rem; font-weight: 700; color: #6366f1; background: #eef2ff;
  border-radius: 6px; padding: .05rem .4rem; margin-right: .4rem; vertical-align: 1px; }}
.ss-links a.primary {{ background: linear-gradient(90deg, #4f46e5, #0d9488); color: #fff !important; padding: .32rem .8rem;
  border-radius: 999px; border: none; }}
.ss-links a.primary:hover {{ filter: brightness(1.08); }}
.ss-detected {{ display: inline-flex; align-items: center; gap: .45rem; font-size: .8rem; font-weight: 600; color: #115e59;
  background: #f0fdfa; border: 1px solid #99f6e4; border-radius: 999px; padding: .3rem .8rem; float: right; }}
.ss-detected .dot {{ width: .5rem; height: .5rem; border-radius: 50%; background: #14b8a6; }}

/* steps: connected timeline look */
.ss-step {{ position: relative; transition: transform .2s ease, box-shadow .2s ease; }}
.ss-step:hover {{ transform: translateY(-3px); box-shadow: 0 12px 26px rgba(49,46,129,.10); }}
.ss-step .n {{ background: linear-gradient(135deg, #4f46e5, #0d9488); }}

/* top-bar language switch (above the hero, every page) */
.st-key-ss_topbar {{ gap: .6rem !important; margin: -.6rem 0 .55rem; }}
.st-key-ss_topbar [data-testid="stElementContainer"] {{ width: auto !important; flex: 0 0 auto; }}
.ss-top-lang {{ display: inline-flex; align-items: center; gap: .35rem; font-size: .78rem; font-weight: 600; color: #64748b; white-space: nowrap; }}
.ss-top-lang .material-symbols-rounded {{ font-family: 'Material Symbols Rounded'; font-size: 1.05rem; color: #4f46e5; }}
.st-key-ss_topbar [data-testid="stButtonGroup"] {{ background: #fff; border: 1px solid #e0e3f0; border-radius: 999px; padding: 3px;
  box-shadow: 0 2px 8px rgba(49,46,129,.06); }}
.st-key-ss_topbar [data-testid="stButtonGroup"] > div {{ gap: 2px !important; flex-wrap: nowrap !important; }}
.st-key-ss_topbar button {{ border: none !important; border-radius: 999px !important; background: transparent !important;
  min-height: 1.85rem !important; padding: .15rem .85rem !important; transition: background .2s ease, color .2s ease; }}
.st-key-ss_topbar button p {{ font-size: .84rem !important; font-weight: 600; color: #475569; white-space: nowrap; }}
.st-key-ss_topbar button:hover {{ background: #eef2ff !important; }}
.st-key-ss_topbar button[kind*="Active"], .st-key-ss_topbar button[aria-checked="true"], .st-key-ss_topbar button[aria-pressed="true"] {{
  background: linear-gradient(90deg, #4f46e5, #0d9488) !important; box-shadow: 0 3px 10px rgba(79,70,229,.3); }}
.st-key-ss_topbar button[kind*="Active"] p, .st-key-ss_topbar button[aria-checked="true"] p, .st-key-ss_topbar button[aria-pressed="true"] p {{ color: #fff !important; }}
.ss-missing {{ color: #64748b; font-style: italic; }}
.ss-missing-link {{ font-style: normal; font-weight: 600; color: #4f46e5 !important; text-decoration: none; white-space: nowrap; }}
.ss-missing-link:hover {{ text-decoration: underline; }}
@media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation: none !important; transition: none !important; }}
  .ss-rot:first-child {{ opacity: 1; }} }}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
