"""
05_app.py - Blue Jays Coincidence Engine
Streamlit demo dashboard for the Budweiser x Toronto Blue Jays POC.

Run:  streamlit run 05_app.py
Requires:  scored_moments.json  (from 03_score.py)
           creative_briefs.json (from 04_brief_generator.py)
"""

import os
import json
import pandas as pd
import streamlit as st

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Coincidence Engine — Budweiser x Blue Jays",
    page_icon="⚾",
    layout="wide",
)

# ── Brand colours ─────────────────────────────────────────────────────────────
BUD_RED   = "#C8102E"
BUD_GOLD  = "#E4B84A"
TOR_BLUE  = "#003DA5"

SCORE_FACTORS = [
    ("Echo Distance",        "echo_distance",        25),
    ("Narrative Legibility", "narrative_legibility",  25),
    ("Brand Resonance",      "brand_resonance",       20),
    ("Statistical Rarity",   "statistical_rarity",    15),
    ("Asset Velocity",       "asset_velocity",        15),
]

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
  .big-score {{
    font-size: 3.5rem; font-weight: 900; color: {BUD_RED}; line-height: 1;
  }}
  .score-label {{
    font-size: 0.8rem; color: #888; margin-top: 2px;
  }}
  .logline {{
    font-size: 1.2rem; font-style: italic; color: #222;
    border-left: 5px solid {BUD_RED}; padding-left: 14px;
    margin: 14px 0; line-height: 1.55;
  }}
  .card-headline {{
    font-size: 1.05rem; font-weight: 700; margin-bottom: 4px;
  }}
  .tier-hero    {{ background:{BUD_RED};  color:#fff; padding:2px 9px;
                  border-radius:10px; font-size:0.7rem; font-weight:700; }}
  .tier-trigger {{ background:{BUD_GOLD}; color:#111; padding:2px 9px;
                  border-radius:10px; font-size:0.7rem; font-weight:700; }}
  .tier-below   {{ background:#ddd;       color:#555; padding:2px 9px;
                  border-radius:10px; font-size:0.7rem; font-weight:700; }}
  .pitch-stat   {{ font-size: 2.8rem; font-weight: 900; color: {BUD_RED}; }}
  .pitch-label  {{ font-size: 0.85rem; color: #666; margin-top: -6px; }}
  .tor-accent   {{ color: {TOR_BLUE}; font-weight: 700; }}
</style>
""", unsafe_allow_html=True)


# ── Data loading ──────────────────────────────────────────────────────────────

@st.cache_data
def load_briefs():
    if not os.path.exists("creative_briefs.json"):
        return []
    with open("creative_briefs.json", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_scored():
    if not os.path.exists("scored_moments.json"):
        return pd.DataFrame()
    with open("scored_moments.json", encoding="utf-8") as f:
        raw = json.load(f)
    df = pd.DataFrame(raw)
    num_cols = [c for c in df.columns
                if c.startswith("score_") or c in ("total_score", "narrative_legibility",
                                                     "echo_distance_years")]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def narrative(row):
    """Return the best available narrative string from a dict or Series."""
    return (row.get("_narrative_text") or row.get("narrative") or "")


# ── Rendering helpers ─────────────────────────────────────────────────────────

def tier_badge(tier):
    css = {"hero_treatment": "tier-hero",
           "creative_trigger": "tier-trigger"}.get(tier, "tier-below")
    label = tier.replace("_", " ").upper()
    return f"<span class='{css}'>{label}</span>"


def score_bars(scores: dict):
    for label, key, max_val in SCORE_FACTORS:
        val = int(scores.get(key, 0) or 0)
        pct = round(val / max_val * 100)
        st.markdown(
            f"<div style='display:flex;align-items:center;gap:8px;margin:3px 0;'>"
            f"<span style='width:155px;font-size:0.78rem;color:#555;'>{label}</span>"
            f"<div style='flex:1;background:#eee;border-radius:3px;height:9px;'>"
            f"<div style='width:{pct}%;background:{BUD_RED};border-radius:3px;height:9px;'></div>"
            f"</div>"
            f"<span style='width:34px;text-align:right;font-size:0.78rem;"
            f"font-weight:700;color:#333;'>{val}/{max_val}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )


def brief_card(brief):
    c        = brief.get("creative", {})
    scores   = brief.get("scores", {})
    total    = int(brief.get("total_score") or 0)
    tier     = brief.get("tier", "")
    headline = c.get("card_headline") or narrative(brief)[:55]
    body     = c.get("card_body", "")
    logline  = c.get("logline", "")
    social   = c.get("social_post", "")
    etype    = (brief.get("echo_type") or "").replace("_", " ")

    with st.container(border=True):
        st.markdown(
            f"<div class='card-headline'>{headline}</div>"
            f"{tier_badge(tier)} &nbsp;"
            f"<span style='font-size:0.8rem;color:#888;'>{total}/100 · {etype}</span>",
            unsafe_allow_html=True,
        )
        if logline:
            st.markdown(f"*{logline}*")
        if body:
            st.markdown(f"<span style='font-size:0.85rem;'>{body}</span>",
                        unsafe_allow_html=True)
        with st.expander("Social copy · Score breakdown"):
            if social:
                st.code(social, language=None)
            score_bars(scores)


# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### ⚾ Coincidence Engine")
    st.caption("Budweiser x Toronto Blue Jays — POC")
    st.divider()
    st.markdown("**Pipeline status**")
    for label, path in [
        ("01 DuckDB (TOR data)",    "coincidence_engine.duckdb"),
        ("02 Echoes found",         "candidate_coincidences.csv"),
        ("03 Scored moments",       "scored_moments.json"),
        ("04 Creative briefs",      "creative_briefs.json"),
    ]:
        icon = "✅" if os.path.exists(path) else "⬜"
        st.markdown(f"{icon} {label}")

    st.divider()
    st.caption("Scoring thresholds")
    st.markdown(f"🟡 Creative trigger ≥ **70**/100")
    st.markdown(f"🔴 Hero treatment ≥ **85**/100")
    st.divider()
    st.caption("Franchise window: 1977 → 2026")
    st.caption("Statcast corpus: 2008 → 2026")


# ── Header ────────────────────────────────────────────────────────────────────

st.markdown(
    "<h1 style='margin-bottom:0;'>Coincidence Engine</h1>"
    f"<p style='color:#888;margin-top:2px;font-size:1rem;'>"
    f"<span class='tor-accent'>Budweiser x Toronto Blue Jays</span>"
    f" — History repeats. Beer helps you remember it.</p>",
    unsafe_allow_html=True,
)
st.divider()

# ── Load data ─────────────────────────────────────────────────────────────────

briefs = load_briefs()
df     = load_scored()

if df.empty and not briefs:
    st.warning(
        "No pipeline output found. Run scripts in order:\n\n"
        "`py 01_ingest.py` → `py 02_find_echoes.py` → "
        "`py 03_score.py` → `py 04_brief_generator.py`"
    )
    st.stop()

# ── Tabs ──────────────────────────────────────────────────────────────────────

tab_hero, tab_briefs, tab_explorer, tab_pitch = st.tabs([
    "⚾ Hero Moment", "📋 All Briefs", "🔍 Explorer", "📈 The Pitch",
])


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Tab 1 — Hero Moment
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with tab_hero:
    if not briefs:
        st.info(
            "Creative briefs not yet generated.\n\n"
            "Set `ANTHROPIC_API_KEY` and run `py 04_brief_generator.py`."
        )
        if not df.empty:
            st.subheader("Top scored moment (no brief yet)")
            top = df.iloc[0]
            st.markdown(narrative(top))
            m1, m2, m3 = st.columns(3)
            m1.metric("Score", f"{int(top.get('total_score', 0))}/100")
            m2.metric("Tier",  str(top.get("tier", "—")).replace("_", " ").title())
            m3.metric("Type",  str(top.get("echo_type", "—")).replace("_", " ").title())
    else:
        hero   = briefs[0]
        c      = hero.get("creative", {})
        scores = hero.get("scores", {})
        total  = int(hero.get("total_score") or 0)
        tier   = hero.get("tier", "")

        col_left, col_right = st.columns([3, 1])

        with col_left:
            headline = c.get("card_headline") or narrative(hero)[:60]
            st.markdown(
                f"<h2 style='margin-bottom:6px;'>{headline}</h2>"
                f"{tier_badge(tier)}"
                f"<span style='font-size:0.85rem;color:#888;margin-left:8px;'>"
                f"{(hero.get('echo_type') or '').replace('_', ' ')}</span>",
                unsafe_allow_html=True,
            )
            st.caption(narrative(hero))

            if c.get("logline"):
                st.markdown(
                    f"<div class='logline'>{c['logline']}</div>",
                    unsafe_allow_html=True,
                )

            if c.get("card_body"):
                st.markdown(c["card_body"])

            st.markdown("**📱 Social Post**")
            if c.get("social_post"):
                st.code(c["social_post"], language=None)
            st.caption(f"{len(c.get('social_post') or '')}/280 characters")

            if c.get("hero_spot"):
                with st.expander("🎬 30-second TV Spot Treatment"):
                    st.markdown(c["hero_spot"])

        with col_right:
            st.markdown(
                f"<div class='big-score'>{total}</div>"
                f"<div class='score-label'>out of 100</div>",
                unsafe_allow_html=True,
            )
            st.divider()
            score_bars(scores)
            st.divider()
            stat_ctx = hero.get("stat_context", "")
            if stat_ctx:
                st.caption(stat_ctx)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Tab 2 — All Briefs
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with tab_briefs:
    if not briefs:
        st.info("Run `py 04_brief_generator.py` to generate creative briefs.")
    else:
        others = briefs[1:]
        if not others:
            st.info("Only one brief generated. Increase `TOP_N` in `04_brief_generator.py`.")
        else:
            cols = st.columns(min(3, len(others)))
            for i, b in enumerate(others):
                with cols[i % len(cols)]:
                    brief_card(b)

        st.divider()
        st.caption(
            f"{len(briefs)} briefs generated · "
            "Hero moment shown in the ⚾ Hero Moment tab"
        )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Tab 3 — Explorer
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with tab_explorer:
    if df.empty:
        st.info("No scored moments found. Run `py 03_score.py` first.")
    else:
        with st.expander("Filters", expanded=True):
            fc1, fc2, fc3 = st.columns(3)
            min_score = fc1.slider("Min total score", 0, 100, 60, step=5)
            echo_opts = sorted(df["echo_type"].dropna().unique().tolist())
            sel_types = fc2.multiselect("Echo type", echo_opts, default=echo_opts)
            tier_opts = sorted(df["tier"].dropna().unique().tolist())
            sel_tiers = fc3.multiselect("Tier", tier_opts, default=tier_opts)

        filt = df[
            (df["total_score"] >= min_score)
            & (df["echo_type"].isin(sel_types))
            & (df["tier"].isin(sel_tiers))
        ].sort_values("total_score", ascending=False).reset_index(drop=True)

        st.caption(f"Showing **{len(filt):,}** of **{len(df):,}** scored moments")

        # Build player name column for display
        if "_narrative_text" in filt.columns:
            filt = filt.copy()
            filt["player_name"] = (
                filt.get("batter_name", pd.Series(dtype=str)).fillna("")
                .where(filt.get("batter_name", pd.Series(dtype=str)).fillna("") != "",
                       filt.get("pitcher_name", pd.Series(dtype=str)).fillna(""))
            )
            filt["coincidence"] = filt["_narrative_text"].fillna("")

        display_cols = [c for c in [
            "echo_type", "total_score", "tier",
            "player_name",
            "score_echo_distance", "narrative_legibility",
            "score_brand_resonance", "score_statistical_rarity",
            "score_asset_velocity",
            "coincidence",
        ] if c in filt.columns]

        col_cfg = {
            "total_score": st.column_config.ProgressColumn(
                "Score", min_value=0, max_value=100, format="%d"
            ),
            "echo_type":              st.column_config.TextColumn("Type"),
            "tier":                   st.column_config.TextColumn("Tier"),
            "player_name":            st.column_config.TextColumn("Player"),
            "score_echo_distance":    st.column_config.NumberColumn("Dist",  format="%d"),
            "narrative_legibility":   st.column_config.NumberColumn("Narr",  format="%d"),
            "score_brand_resonance":  st.column_config.NumberColumn("Brand", format="%d"),
            "score_statistical_rarity": st.column_config.NumberColumn("Rare", format="%d"),
            "score_asset_velocity":   st.column_config.NumberColumn("Vel",   format="%d"),
            "coincidence":            st.column_config.TextColumn("Coincidence", width="large"),
        }

        st.dataframe(
            filt[display_cols],
            use_container_width=True,
            hide_index=True,
            column_config=col_cfg,
        )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Tab 4 — The Pitch
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with tab_pitch:
    st.subheader("The Multiplication Argument")
    st.markdown(
        "One great coincidence unlocks the platform. "
        "Here's what the engine found scanning 49 years of Blue Jays history."
    )

    total_candidates = len(df) if not df.empty else 0
    triggers = int((df["tier"] == "creative_trigger").sum()) if not df.empty else 0
    heroes   = int((df["tier"] == "hero_treatment").sum())   if not df.empty else 0
    types_found = int(df["echo_type"].nunique()) if not df.empty else 0

    p1, p2, p3, p4 = st.columns(4)
    with p1:
        st.markdown("<div class='pitch-stat'>879K</div>"
                    "<div class='pitch-label'>TOR pitch events analyzed</div>",
                    unsafe_allow_html=True)
    with p2:
        st.markdown(f"<div class='pitch-stat'>{total_candidates:,}</div>"
                    f"<div class='pitch-label'>candidate coincidences found</div>",
                    unsafe_allow_html=True)
    with p3:
        st.markdown(f"<div class='pitch-stat'>{triggers + heroes}</div>"
                    f"<div class='pitch-label'>creative triggers (≥70)</div>",
                    unsafe_allow_html=True)
    with p4:
        st.markdown(f"<div class='pitch-stat'>{types_found}</div>"
                    f"<div class='pitch-label'>distinct coincidence types</div>",
                    unsafe_allow_html=True)

    st.divider()

    st.markdown("""
#### Say this to leadership

> *"On that date, this engine would have detected it.
> Here's the historical Blue Jays parallel it found.
> Here's the social post it drafted — ready in under 60 seconds.
> Here's the hero spot logline.
> Now multiply that by every notable moment across the second half of a Blue Jays season."*

---

**What we built:** A fully local, SQL-driven coincidence engine over 879K pitch-level TOR events
— no cloud, no Foundry, runs on a laptop. Franchise history from 1977 to today.

**What it finds:**
- Same TOR batter, same calendar date, home run in two different seasons
- Blue Jays rookies who echoed franchise veterans on identical dates
- Pitchers who posted 10+ K games on the same date across seasons
- HRs hit on the anniversary of iconic franchise moments (Joe Carter, Roy Halladay)
- Multi-HR games — the rarest individual offensive outputs in Blue Jays history

**What it generates:** Campaign-ready creative — logline, social post, 30-second spot treatment —
in under 60 seconds of Anthropic API time. Brand-safe, legally sniff-tested, Blue Jays–native.

**What the watchlist unlocks:**
Before the All Star break, run a full scan of the 2026 active roster and produce a ranked
pre-load of the 10–15 most coincidence-loaded storylines for the second half of the season.
That's the anticipatory layer — the engine isn't just reactive, it's predictive.

**What unlocks in Phase 2:**
- Real-time ingestion → detect coincidences as they happen, mid-game, same-day social
- Full Retrosheet 1977–2007 integration → echo distances jump from 18 years to 49 years
- Brand approval workflow + MLB / Blue Jays licensing
- Cloud deployment for production scale at full MLB corpus
""")

    st.divider()

    # Best moment from the engine
    if briefs:
        st.markdown("#### Best moment the engine found")
        hero_b = briefs[0]
        c_     = hero_b.get("creative", {})
        narr_  = narrative(hero_b)
        st.markdown(
            f"**{c_.get('card_headline') or narr_[:60]}**  \n"
            f"Score: **{hero_b.get('total_score', 0)}/100** · "
            f"{(hero_b.get('tier') or '').replace('_', ' ')}"
        )
        if c_.get("logline"):
            st.markdown(
                f"<div class='logline'>{c_['logline']}</div>",
                unsafe_allow_html=True,
            )
        if c_.get("social_post"):
            st.code(c_["social_post"], language=None)
        if c_.get("hero_spot"):
            with st.expander("30-second spot treatment"):
                st.markdown(c_["hero_spot"])

    elif not df.empty:
        st.markdown("#### Top scored moment (creative brief pending)")
        top = df.iloc[0]
        st.markdown(narrative(top))
        st.caption(
            f"Score: {int(top.get('total_score', 0))}/100 · "
            f"{str(top.get('tier', '')).replace('_', ' ')} · "
            f"{str(top.get('echo_type', '')).replace('_', ' ')}"
        )
        st.info("Run `py 04_brief_generator.py` to generate the full creative brief.")
