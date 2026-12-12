"""FoodWise Guide - how long can you keep your food? (Streamlit app)"""
from __future__ import annotations

import html
from datetime import date

import streamlit as st

import foodkb
from advice import advice_for

st.set_page_config(page_title="FoodWise Guide", page_icon="🥗", layout="centered")

PLACES = {
    "pantry": ("🏠", "Pantry", "#F59E0B"),
    "fridge": ("🧊", "Fridge", "#0EA5E9"),
    "freezer": ("❄️", "Freezer", "#6366F1"),
}
POPULAR = ["Milk", "Eggs", "Chicken", "Rice", "Bread", "Cheese", "Tomatoes", "Fish"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp { font-family: 'Plus Jakarta Sans', system-ui, sans-serif; }
.stApp { background: #F4F8F3; }
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
.block-container { padding-top: 1.2rem; padding-bottom: 3rem; max-width: 760px; }
.hero { background: linear-gradient(135deg,#0F766E 0%,#16A34A 60%,#65A30D 100%); color: #fff;
  border-radius: 24px; padding: 28px 26px; box-shadow: 0 18px 40px -18px rgba(15,118,110,.55); margin-bottom: 18px; }
.hero h1 { margin: 0; font-size: 2rem; font-weight: 800; letter-spacing: -.5px; color:#fff; }
.hero p { margin: 6px 0 0; opacity: .92; font-size: 1.02rem; }
.badges { margin-top: 14px; display:flex; gap:8px; flex-wrap:wrap; }
.badge { background: rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.3); padding:4px 12px;
  border-radius: 999px; font-size: .78rem; font-weight: 600; }
.card { background:#fff; border-radius: 20px; padding: 20px 22px; border:1px solid #E5EDE3;
  box-shadow: 0 10px 28px -16px rgba(22,101,52,.25); margin: 10px 0 14px; }
.card h2 { margin:0; font-size:1.35rem; font-weight:800; color:#14352A; }
.cat { color:#5B7B6A; font-size:.85rem; font-weight:600; margin-top:2px; }
.tiles { display:grid; grid-template-columns: repeat(auto-fit,minmax(190px,1fr)); gap:12px; margin-top:14px; }
.tile { border-radius:16px; padding:14px 16px; background: var(--bg); border:1px solid var(--bd); }
.tile .t { font-weight:800; color:#14352A; font-size:.95rem; }
.row { display:flex; justify-content:space-between; gap:10px; padding:7px 0; border-top:1px dashed rgba(0,0,0,.08); font-size:.88rem; }
.row:first-of-type { border-top:none; }
.row span { color:#51695C; }
.row b { color:#14352A; text-align:right; }
.tip { font-size:.8rem; color:#51695C; background:rgba(255,255,255,.7); border-radius:10px; padding:6px 9px; margin:2px 0 6px; }
.none { color:#7C8F84; font-size:.88rem; padding-top:6px; }
.sect { font-weight:800; color:#14352A; margin:16px 0 6px; font-size:1.02rem; }
.sign { background:#FFF7ED; border:1px solid #FED7AA; color:#7C2D12; border-radius:12px; padding:8px 12px; margin:6px 0; font-size:.9rem; }
.safe { background:#ECFDF5; border:1px solid #A7F3D0; color:#065F46; border-radius:12px; padding:10px 12px; font-size:.9rem; margin-top:8px; }
.verdict { border-radius:18px; padding:18px 20px; font-weight:700; font-size:1.05rem; margin-top:10px; }
.v-ok { background:#ECFDF5; color:#065F46; border:1px solid #A7F3D0; }
.v-soon { background:#FFFBEB; color:#92400E; border:1px solid #FDE68A; }
.v-bad { background:#FEF2F2; color:#991B1B; border:1px solid #FECACA; }
.disc { color:#6B8576; font-size:.78rem; text-align:center; margin-top:26px; line-height:1.5; }
div[data-testid="stTextInput"] input { border-radius: 14px; padding: 12px 14px; font-size: 1rem; }
button[data-baseweb="tab"] { font-weight: 700; }
</style>
"""


@st.cache_data(show_spinner=False)
def get_data():
    foods, cats = foodkb.load_foods()
    return foods, sorted(set(cats.values()))


def tiles_html(food: foodkb.Food) -> str:
    out = ['<div class="tiles">']
    for key, (emoji, label, color) in PLACES.items():
        rows = food.by_place(key)
        out.append(f'<div class="tile" style="--bg:{color}12;--bd:{color}40"><div class="t">{emoji} {label}</div>')
        if not rows:
            out.append('<div class="none">No data</div>')
        for e in rows:
            out.append(f'<div class="row"><span>{html.escape(e.when)}</span><b>{html.escape(e.text)}</b></div>')
            if e.tip:
                out.append(f'<div class="tip">{html.escape(e.tip)}</div>')
        out.append("</div>")
    out.append("</div>")
    return "".join(out)


def detail_card(food: foodkb.Food) -> None:
    st.markdown(
        f'<div class="card"><h2>{html.escape(food.name)}</h2>'
        f'<div class="cat">{html.escape(food.category)}</div>{tiles_html(food)}</div>',
        unsafe_allow_html=True,
    )
    adv = advice_for(food.category)
    signs = "".join(f'<div class="sign">⚠️ {html.escape(s)}</div>' for s in adv["signs"])
    st.markdown(
        f'<div class="card"><div class="sect" style="margin-top:0">Signs it has gone bad</div>{signs}'
        f'<div class="safe">💡 {html.escape(adv["tip"])}</div></div>',
        unsafe_allow_html=True,
    )


def explorer(foods, categories) -> None:
    pick = st.pills("Popular searches", POPULAR, label_visibility="collapsed")
    c1, c2 = st.columns([3, 2])
    typed = c1.text_input("Search a food", placeholder="e.g. milk, chicken, rice, tomatoes", label_visibility="collapsed")
    cat = c2.selectbox("Category", ["All categories"] + categories, label_visibility="collapsed")
    query = typed or pick or ""
    results = foodkb.search(foods, query, None if cat == "All categories" else cat)
    if not results:
        st.info("No match yet. Try a simpler word, such as 'beef' instead of 'steak'.")
        return
    st.caption(f"{len(results)} food{'s' if len(results) != 1 else ''} found")
    shown = results[:60]
    choice = st.selectbox("Pick one", shown, format_func=lambda f: f.name, label_visibility="collapsed")
    detail_card(choice)


def checker(foods) -> None:
    st.markdown('<div class="sect" style="margin-top:4px">Is it still good?</div>', unsafe_allow_html=True)
    name_to_food = {f.name: f for f in foods}
    name = st.selectbox("Food", list(name_to_food), index=list(name_to_food).index(next((n for n in name_to_food if n.lower().startswith("milk")), list(name_to_food)[0])))
    food = name_to_food[name]
    c1, c2 = st.columns(2)
    bought = c1.date_input("Bought / opened on", value=date.today(), max_value=date.today())
    options = [e for e in food.entries if e.days_max is not None]
    if not options:
        st.info("This food has no fixed time limit in the data. Check the pack label and use your senses.")
        return
    labels = [f"{PLACES[e.place][0]} {PLACES[e.place][1]} · {e.when}: {e.text}" for e in options]
    sel = c2.selectbox("How is it stored?", labels)
    entry = options[labels.index(sel)]
    target = foodkb.use_by_date(bought, entry.days_max)
    left = foodkb.days_left(target)
    if left > 2:
        cls, msg = "v-ok", f"✅ Should be fine. Best used by {target:%d %b %Y} ({left} days left)."
    elif left >= 0:
        cls, msg = "v-soon", f"⏳ Use it soon. Best used by {target:%d %b %Y} ({left} day{'s' if left != 1 else ''} left)."
    else:
        cls, msg = "v-bad", f"🚫 Past the suggested time by {-left} day{'s' if -left != 1 else ''} ({target:%d %b %Y}). Check carefully or discard."
    st.markdown(f'<div class="verdict {cls}">{msg}</div>', unsafe_allow_html=True)
    st.caption("This uses the longest time in the range. If the pack shows a date, follow the pack.")


def about() -> None:
    st.markdown(
        """
**What is this?** A free guide that tells you how long common foods keep in the pantry, fridge and freezer.

**Where does the data come from?** Storage times come from the USDA FoodKeeper dataset (public domain, from the
U.S. Department of Agriculture Food Safety and Inspection Service). Spoilage signs and tips are general food-safety guidance.

**Good to know**
- Times are guidelines for safe quality at proper storage temperatures, not guarantees.
- The date printed on the pack always comes first.
- Pakistani, Indian and other regional foods may not be listed; similar foods usually follow the same rules.
- This app is not official advice from any government or health authority.
        """
    )


def main() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        '<div class="hero"><h1>🥗 FoodWise Guide</h1>'
        "<p>How long does your food really last? Search a food and see how long it keeps, and how to tell when it is spoiled.</p>"
        '<div class="badges"><span class="badge">Pantry · Fridge · Freezer</span>'
        '<span class="badge">650+ foods</span><span class="badge">Free to use</span></div></div>',
        unsafe_allow_html=True,
    )
    foods, categories = get_data()
    t1, t2, t3 = st.tabs(["🔎 Food guide", "📅 Is it still good?", "ℹ️ About"])
    with t1:
        explorer(foods, categories)
    with t2:
        checker(foods)
    with t3:
        about()
    st.markdown(
        '<div class="disc">Informational only. Not medical advice and not official guidance. '
        "When in doubt, throw it out.<br>Data: USDA FSIS FoodKeeper.</div>",
        unsafe_allow_html=True,
    )


main()
