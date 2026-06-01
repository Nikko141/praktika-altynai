import json
import re
from pathlib import Path
from collections import Counter

import streamlit as st

st.set_page_config(
    page_title="Electronic Dictionary",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .stApp { background-color: #0e1117 !important; }
    section[data-testid="stMain"] { background-color: #0e1117 !important; }
    [data-testid="stMainBlockContainer"] { background-color: #0e1117 !important; }
    p, span, div, label, h1, h2, h3, h4, li { color: #e0e6f0 !important; }
    [data-testid="stProgress"] > div { background: #1e2535 !important; }
    .stTextInput input { background: #1a2035 !important; color: #e0e6f0 !important; border: 2px solid #2d3a55 !important; border-radius: 10px; padding: 10px 16px; font-size: 1rem; }
    .stTextInput input:focus { border-color: #4f8ef7 !important; box-shadow: 0 0 0 3px rgba(79,142,247,0.2); }
    [data-baseweb="tab-list"] { background: #161b2e !important; }
    [data-testid="stExpander"] { background: #161b2e !important; border-color: #2d3a55 !important; }
    [data-testid="stSidebar"] { background-color: #111827 !important; }
    [data-testid="stSidebar"] * { color: #d0d8f0 !important; }

    .word-card {
        background: #161b2e;
        border-radius: 14px;
        padding: 18px 22px;
        margin-bottom: 14px;
        border-left: 5px solid #4f8ef7;
        box-shadow: 0 2px 12px rgba(0,0,0,0.35);
        transition: box-shadow 0.2s;
    }
    .word-card:hover { box-shadow: 0 4px 20px rgba(79,142,247,0.28); }
    .word-title { font-size: 1.35rem; font-weight: 700; color: #e8eeff !important; margin: 0; }
    .word-transcription { font-size: 0.95rem; color: #6a82b0 !important; font-style: italic; margin: 2px 0 6px 0; }
    .word-translation { font-size: 1.05rem; color: #7ab4ff !important; font-weight: 600; margin: 0; }

    .word-pos {
        display: inline-block;
        background: #1e2f55;
        color: #7ab4ff !important;
        border-radius: 8px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 600;
        margin-left: 8px;
        vertical-align: middle;
    }
    .level-badge {
        display: inline-block;
        border-radius: 8px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 700;
        margin-left: 6px;
        vertical-align: middle;
    }
    .level-A2 { background: #1a3a25; color: #4ade80 !important; }
    .level-B1 { background: #3a2e0a; color: #fbbf24 !important; }
    .level-B2 { background: #3a1a0a; color: #fb923c !important; }
    .level-C1 { background: #2e1a3a; color: #c084fc !important; }

    .detail-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%);
        color: white;
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 20px;
    }
    .detail-word { font-size: 2.2rem; font-weight: 800; margin: 0; color: white !important; }
    .detail-transcription { font-size: 1.1rem; opacity: 0.85; color: #bcd !important; }
    .detail-translation { font-size: 1.25rem; font-weight: 600; margin-top: 6px; color: #93c5fd !important; }

    .section-box {
        background: #161b2e;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 14px;
        box-shadow: 0 1px 8px rgba(0,0,0,0.3);
    }
    .section-title { font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.08em; color: #6a82b0 !important; font-weight: 700; margin-bottom: 8px; }

    .nlp-chip {
        display: inline-block;
        background: #1e2f55;
        color: #7ab4ff !important;
        border-radius: 20px;
        padding: 4px 14px;
        margin: 3px 4px;
        font-size: 0.88rem;
        font-weight: 500;
    }
    .stat-block {
        text-align: center;
        background: #161b2e;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 1px 8px rgba(0,0,0,0.3);
    }
    .stat-num { font-size: 2rem; font-weight: 800; color: #4f8ef7 !important; }
    .stat-label { font-size: 0.82rem; color: #6a82b0 !important; font-weight: 600; }

    .stTabs [data-baseweb="tab"] { font-weight: 600; color: #a0b8e0 !important; }
    .stTabs [aria-selected="true"] { color: #4f8ef7 !important; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_words():
    path = Path(__file__).parent / "words.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)

words = load_words()

SUFFIXES = {
    "tion": "noun (action/process)", "sion": "noun (action/state)",
    "ment": "noun (result/state)", "ness": "noun (quality/state)",
    "ity": "noun (quality/state)", "ance": "noun (state/quality)",
    "ence": "noun (state/quality)", "er": "noun/verb (agent/comparative)",
    "or": "noun (agent)", "ist": "noun (person/belief)",
    "ism": "noun (belief/practice)", "ive": "adjective (relating to)",
    "ous": "adjective (full of)", "ful": "adjective (full of)",
    "less": "adjective (without)", "able": "adjective (capable of)",
    "ible": "adjective (capable of)", "al": "adjective (relating to)",
    "ic": "adjective (relating to)", "ical": "adjective (relating to)",
    "ly": "adverb (manner)", "ify": "verb (to make)",
    "ize": "verb (to make/become)", "ise": "verb (to make/become)",
    "ate": "verb (to perform action)", "en": "verb (to make/become)",
}

PREFIXES = {
    "un": "not / opposite", "in": "not / into", "im": "not / into",
    "re": "again / back", "pre": "before", "pro": "forward / supporting",
    "dis": "not / away", "mis": "wrongly", "over": "too much / above",
    "sub": "under / below", "trans": "across / beyond",
    "inter": "between", "com": "together / with", "con": "together / with",
    "de": "down / reverse", "ex": "out of / former", "non": "not",
    "anti": "against", "bi": "two", "tri": "three", "multi": "many",
    "semi": "half", "super": "above / beyond", "post": "after",
}


def detect_suffix(word):
    w = word.lower()
    for suf, meaning in sorted(SUFFIXES.items(), key=lambda x: -len(x[0])):
        if w.endswith(suf) and len(w) > len(suf) + 2:
            return suf, meaning
    return None, None


def detect_prefix(word):
    w = word.lower()
    for pre, meaning in sorted(PREFIXES.items(), key=lambda x: -len(x[0])):
        if w.startswith(pre) and len(w) > len(pre) + 2:
            return pre, meaning
    return None, None


def get_stem(word, prefix, suffix):
    w = word.lower()
    if prefix:
        w = w[len(prefix):]
    if suffix:
        w = w[:-len(suffix)]
    return w if w else word.lower()


def syllable_count(word):
    word = word.lower()
    count = 0
    vowels = "aeiouy"
    prev_vowel = False
    for ch in word:
        is_vowel = ch in vowels
        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel
    if word.endswith("e") and count > 1:
        count -= 1
    return max(1, count)


def word_complexity(word):
    n = len(word)
    if n <= 4:   return "Простое", "#27ae60"
    if n <= 7:   return "Среднее", "#f39c12"
    if n <= 10:  return "Сложное", "#e67e22"
    return "Очень сложное", "#c0392b"


def char_freq(word):
    return Counter(word.lower())


def search_words(query, words_list, field="all"):
    q = query.lower().strip()
    if not q:
        return words_list
    results = []
    for w in words_list:
        if (field in ("word", "all")) and q in w["word"].lower():
            results.append(w); continue
        if (field in ("translation", "all")) and q in w["translation"].lower():
            results.append(w); continue
        if (field in ("meaning", "all")) and any(q in m.lower() for m in w["meanings"]):
            results.append(w); continue
        if (field in ("synonym", "all")) and any(q in s.lower() for s in w["synonyms"]):
            results.append(w); continue
    return results


LEVEL_COLOR = {"A2": "#4ade80", "B1": "#fbbf24", "B2": "#fb923c", "C1": "#c084fc"}


def level_badge(level):
    return '<span class="level-badge level-{}">{}</span>'.format(level, level)


def pos_badge(pos):
    return '<span class="word-pos">{}</span>'.format(pos)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📖 Electronic\nDictionary")
    st.markdown("---")
    page = st.radio(
        "Навигация",
        ["📚 Словарь", "🔍 Поиск", "📊 Статистика", "🔬 NLP Анализ"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown("**Фильтры**")
    pos_options = ["Все"] + sorted(set(w["part_of_speech"] for w in words))
    sel_pos = st.selectbox("Часть речи", pos_options)
    level_options = ["Все", "A2", "B1", "B2", "C1"]
    sel_level = st.selectbox("Уровень", level_options)
    st.markdown("---")
    st.markdown("<small>Слов в базе: <b>{}</b></small>".format(len(words)), unsafe_allow_html=True)


def apply_filters(words_list):
    result = words_list
    if sel_pos != "Все":
        result = [w for w in result if sel_pos in w["part_of_speech"]]
    if sel_level != "Все":
        result = [w for w in result if w["level"] == sel_level]
    return result


# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: СЛОВАРЬ
# ═══════════════════════════════════════════════════════════════════════════════
if page == "📚 Словарь":
    st.markdown("# 📖 Электронный словарь")
    quick_q = st.text_input("🔍 Быстрый поиск...", placeholder="Введите слово или перевод")

    filtered = apply_filters(words)
    if quick_q:
        filtered = search_words(quick_q, filtered)

    st.markdown("<p style='color:#6a82b0;font-size:0.9rem'>Найдено слов: <b>{}</b></p>".format(len(filtered)), unsafe_allow_html=True)

    if not filtered:
        st.info("Ничего не найдено.")
    else:
        sort_by = st.selectbox("Сортировка", ["А–Я", "Я–А", "По уровню", "По длине"], label_visibility="collapsed")
        if sort_by == "А–Я":
            filtered = sorted(filtered, key=lambda x: x["word"])
        elif sort_by == "Я–А":
            filtered = sorted(filtered, key=lambda x: x["word"], reverse=True)
        elif sort_by == "По уровню":
            order = {"A2": 0, "B1": 1, "B2": 2, "C1": 3}
            filtered = sorted(filtered, key=lambda x: order.get(x["level"], 9))
        elif sort_by == "По длине":
            filtered = sorted(filtered, key=lambda x: len(x["word"]))

        cols = st.columns(2)
        for i, w in enumerate(filtered):
            col = cols[i % 2]
            with col:
                card_html = (
                    '<div class="word-card">'
                    '<p class="word-title">{}{}{}</p>'
                    '<p class="word-transcription">{}</p>'
                    '<p class="word-translation">{}</p>'
                    '</div>'
                ).format(w["word"], pos_badge(w["part_of_speech"]), level_badge(w["level"]),
                         w["transcription"], w["translation"])
                st.markdown(card_html, unsafe_allow_html=True)
                if st.button("Подробнее", key="detail_{}".format(w["id"])):
                    st.session_state["selected_word"] = w["id"]

        if "selected_word" in st.session_state:
            w = next((x for x in words if x["id"] == st.session_state["selected_word"]), None)
            if w:
                st.markdown("---")
                header = (
                    '<div class="detail-header">'
                    '<p class="detail-word">{} {}</p>'
                    '<p class="detail-transcription">{} | {}</p>'
                    '<p class="detail-translation">🇷🇺 {}</p>'
                    '</div>'
                ).format(w["word"], level_badge(w["level"]), w["transcription"], w["part_of_speech"], w["translation"])
                st.markdown(header, unsafe_allow_html=True)

                c1, c2 = st.columns(2)
                with c1:
                    st.markdown('<div class="section-box"><div class="section-title">📝 Значения</div>', unsafe_allow_html=True)
                    for m in w["meanings"]:
                        st.markdown("• " + m)
                    st.markdown("</div>", unsafe_allow_html=True)

                    st.markdown('<div class="section-box"><div class="section-title">💬 Примеры</div>', unsafe_allow_html=True)
                    for ex in w["examples"]:
                        st.markdown("*" + ex + "*")
                    st.markdown("</div>", unsafe_allow_html=True)

                with c2:
                    st.markdown('<div class="section-box"><div class="section-title">🔗 Синонимы</div>', unsafe_allow_html=True)
                    chips = " ".join('<span class="nlp-chip">{}</span>'.format(s) for s in w["synonyms"])
                    st.markdown(chips, unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)

                    prefix, pre_meaning = detect_prefix(w["word"])
                    suffix, suf_meaning = detect_suffix(w["word"])
                    st.markdown('<div class="section-box"><div class="section-title">🔬 Морфология</div>', unsafe_allow_html=True)
                    if prefix:
                        st.markdown("**Префикс:** `{}-` — {}".format(prefix, pre_meaning))
                    if suffix:
                        st.markdown("**Суффикс:** `-{}` — {}".format(suffix, suf_meaning))
                    if not prefix and not suffix:
                        st.markdown("Корневое слово (без аффиксов)")
                    st.markdown("**Слогов:** {}".format(syllable_count(w["word"])))
                    complexity, _ = word_complexity(w["word"])
                    st.markdown("**Сложность:** " + complexity)
                    st.markdown("</div>", unsafe_allow_html=True)

                if st.button("✖ Закрыть"):
                    del st.session_state["selected_word"]
                    st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: ПОИСК
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🔍 Поиск":
    st.markdown("# 🔍 Расширенный поиск")

    col1, col2 = st.columns([3, 1])
    with col1:
        query = st.text_input("Поисковый запрос", placeholder="Введите слово, перевод, синоним или часть значения...")
    with col2:
        search_field = st.selectbox("Искать в", ["all", "word", "translation", "meaning", "synonym"],
                                    format_func=lambda x: {"all": "Везде", "word": "Слово",
                                                           "translation": "Перевод", "meaning": "Значение",
                                                           "synonym": "Синоним"}[x])

    filtered = apply_filters(words)
    results = search_words(query, filtered, search_field)

    if query:
        st.markdown("**Результатов:** {}".format(len(results)))

    if not results and query:
        st.warning("Ничего не найдено.")
    else:
        for w in sorted(results, key=lambda x: x["word"]):
            with st.expander("**{}**  {}  —  {}  [{}]".format(w["word"], w["transcription"], w["translation"], w["level"])):
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("**Часть речи:** " + w["part_of_speech"])
                    st.markdown("**Значения:**")
                    for m in w["meanings"]:
                        st.markdown("• " + m)
                with c2:
                    st.markdown("**Примеры:**")
                    for ex in w["examples"]:
                        st.markdown("*" + ex + "*")
                    st.markdown("**Синонимы:** " + ", ".join(w["synonyms"]))

# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: СТАТИСТИКА
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Статистика":
    st.markdown("# 📊 Статистика словаря")

    total = len(words)
    pos_count = Counter(w["part_of_speech"] for w in words)
    level_count = Counter(w["level"] for w in words)
    avg_len = round(sum(len(w["word"]) for w in words) / total, 1)
    avg_syl = round(sum(syllable_count(w["word"]) for w in words) / total, 1)
    long_w = max(words, key=lambda x: len(x["word"]))

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown('<div class="stat-block"><div class="stat-num">{}</div><div class="stat-label">Всего слов</div></div>'.format(total), unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="stat-block"><div class="stat-num">{}</div><div class="stat-label">Средняя длина</div></div>'.format(avg_len), unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="stat-block"><div class="stat-num">{}</div><div class="stat-label">Ср. слогов</div></div>'.format(avg_syl), unsafe_allow_html=True)
    with c4:
        st.markdown('<div class="stat-block"><div class="stat-num">{}</div><div class="stat-label">Самое длинное</div></div>'.format(len(long_w["word"])), unsafe_allow_html=True)

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### По уровню CEFR")
        for level in ["A2", "B1", "B2", "C1"]:
            cnt = level_count.get(level, 0)
            pct = cnt / total * 100
            st.markdown("**{}** — {} слов ({:.0f}%)".format(level, cnt, pct))
            st.progress(pct / 100)

    with c2:
        st.markdown("### По части речи")
        for pos, cnt in pos_count.most_common():
            pct = cnt / total * 100
            st.markdown("**{}** — {} слов ({:.0f}%)".format(pos, cnt, pct))
            st.progress(pct / 100)

    st.markdown("---")
    st.markdown("### 📏 Распределение по длине слова")
    lengths = Counter(len(w["word"]) for w in words)
    max_cnt = max(lengths.values())
    for length in sorted(lengths):
        cnt = lengths[length]
        bar = "█" * int(cnt / max_cnt * 30)
        examples = [w["word"] for w in words if len(w["word"]) == length][:3]
        st.markdown("`{:2d} букв` {} {}  —  _{}_ ".format(length, bar, cnt, ", ".join(examples)))

    st.markdown("---")
    st.markdown("### 🔤 Самые длинные слова")
    longest = sorted(words, key=lambda x: len(x["word"]), reverse=True)[:10]
    for i, w in enumerate(longest, 1):
        st.markdown("{}. **{}** ({} букв) — {}".format(i, w["word"], len(w["word"]), w["translation"]))

# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: NLP АНАЛИЗ
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🔬 NLP Анализ":
    st.markdown("# 🔬 NLP-анализ и морфология")

    word_names = sorted([w["word"] for w in words])
    selected_name = st.selectbox("Слово", word_names)
    w = next(x for x in words if x["word"] == selected_name)

    header = (
        '<div class="detail-header">'
        '<p class="detail-word">{} {}</p>'
        '<p class="detail-transcription">{} | {}</p>'
        '<p class="detail-translation">🇷🇺 {}</p>'
        '</div>'
    ).format(w["word"], level_badge(w["level"]), w["transcription"], w["part_of_speech"], w["translation"])
    st.markdown(header, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["🔬 Морфология", "📐 Фонетика", "🔗 Связи", "📝 Контекст"])

    with tab1:
        st.markdown("### Морфологический разбор")
        prefix, pre_meaning = detect_prefix(w["word"])
        suffix, suf_meaning = detect_suffix(w["word"])
        stem = get_stem(w["word"], prefix, suffix)

        word_visual = ""
        if prefix:
            word_visual += "<span style='background:#3a1a1a;padding:3px 6px;border-radius:6px;margin:2px'>{}</span>".format(prefix)
        word_visual += "<span style='background:#1a2f4a;padding:3px 6px;border-radius:6px;margin:2px;font-weight:700'>{}</span>".format(stem)
        if suffix:
            word_visual += "<span style='background:#1a3a1a;padding:3px 6px;border-radius:6px;margin:2px'>{}</span>".format(suffix)
        st.markdown("**Разбор слова:** " + word_visual, unsafe_allow_html=True)
        st.markdown("")

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown('<div class="section-box"><div class="section-title">Префикс</div>', unsafe_allow_html=True)
            if prefix:
                st.markdown("**`{}-`**\n\n{}".format(prefix, pre_meaning))
            else:
                st.markdown("*не обнаружен*")
            st.markdown("</div>", unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="section-box"><div class="section-title">Корень</div>', unsafe_allow_html=True)
            st.markdown("**`{}`**".format(stem))
            st.markdown("</div>", unsafe_allow_html=True)
        with c3:
            st.markdown('<div class="section-box"><div class="section-title">Суффикс</div>', unsafe_allow_html=True)
            if suffix:
                st.markdown("**`-{}`**\n\n{}".format(suffix, suf_meaning))
            else:
                st.markdown("*не обнаружен*")
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### Грамматические характеристики")
        pos = w["part_of_speech"]
        st.markdown("**Часть речи:** " + pos)

        pos_info = {
            "noun": "Существительное — обозначает предмет, лицо, явление.",
            "verb": "Глагол — обозначает действие или состояние.",
            "adjective": "Прилагательное — описывает существительное.",
            "noun/verb": "Может употребляться как существительное или глагол.",
            "noun/adjective": "Может употребляться как существительное или прилагательное.",
        }
        info = next((v for k, v in pos_info.items() if k in pos.lower()), "Многофункциональная часть речи.")
        st.info(info)

        st.markdown("### Возможные словоформы")
        base = w["word"]
        forms = {}
        if "verb" in pos:
            past = base[:-1] + "d" if base.endswith("e") else base + "ed"
            ing = base[:-1] + "ing" if base.endswith("e") else base + "ing"
            forms = {"Инфинитив": "to " + base, "3 л. ед.ч.": base + "s", "Прошедшее": past, "Причастие I": ing}
        elif "noun" in pos:
            plural = base[:-1] + "ies" if base.endswith("y") else base + "s"
            forms = {"Ед. число": base, "Мн. число": plural, "Притяжательный": base + "'s"}
        elif "adjective" in pos:
            forms = {"Основная": base, "Сравнительная": "more " + base, "Превосходная": "most " + base}

        if forms:
            fcols = st.columns(len(forms))
            for i, (label, form) in enumerate(forms.items()):
                with fcols[i]:
                    st.markdown(
                        "<div style='background:#1a2035;border-radius:10px;padding:10px;text-align:center'>"
                        "<div style='font-size:0.75rem;color:#6a82b0'>{}</div>"
                        "<div style='font-weight:700;color:#7ab4ff'>{}</div>"
                        "</div>".format(label, form),
                        unsafe_allow_html=True
                    )

    with tab2:
        st.markdown("### Фонетический анализ")
        word_lower = w["word"].lower()
        syl = syllable_count(word_lower)
        complexity, comp_color = word_complexity(word_lower)
        vowels_in_word = sum(1 for ch in word_lower if ch in "aeiouy")
        freq = char_freq(word_lower)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown('<div class="stat-block"><div class="stat-num">{}</div><div class="stat-label">Букв</div></div>'.format(len(word_lower)), unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="stat-block"><div class="stat-num">{}</div><div class="stat-label">Слогов</div></div>'.format(syl), unsafe_allow_html=True)
        with c3:
            st.markdown('<div class="stat-block"><div class="stat-num">{}</div><div class="stat-label">Гласных</div></div>'.format(vowels_in_word), unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### Транскрипция (IPA)")
        st.markdown("## `{}`".format(w["transcription"]))

        st.markdown("---")
        st.markdown("### Частота букв")
        for char, cnt in sorted(freq.items(), key=lambda x: -x[1]):
            st.markdown("`{}` {} x{}".format(char, "█" * cnt, cnt))

        st.markdown("---")
        st.markdown("**Сложность:** <span style='color:{};font-weight:700'>{}</span>".format(comp_color, complexity), unsafe_allow_html=True)

    with tab3:
        st.markdown("### Синонимы и семантические связи")
        st.markdown("**Синонимы:**")
        chips_html = " ".join('<span class="nlp-chip">{}</span>'.format(s) for s in w["synonyms"])
        st.markdown(chips_html, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### Слова той же части речи")
        same_pos = [x for x in words if x["part_of_speech"] == w["part_of_speech"] and x["id"] != w["id"]]
        if same_pos:
            pcols = st.columns(3)
            for i, sw in enumerate(same_pos[:9]):
                with pcols[i % 3]:
                    st.markdown("**{}**\n\n{}".format(sw["word"], sw["translation"]))
        else:
            st.info("Нет других слов этой части речи.")

        st.markdown("---")
        st.markdown("### Слова того же уровня")
        same_level = [x for x in words if x["level"] == w["level"] and x["id"] != w["id"]]
        lcols = st.columns(4)
        for i, sw in enumerate(same_level[:8]):
            with lcols[i % 4]:
                st.markdown("**{}**".format(sw["word"]))

    with tab4:
        st.markdown("### Контекстный анализ")
        st.markdown("**Примеры употребления:**")
        for j, ex in enumerate(w["examples"], 1):
            pattern = re.compile(re.escape(w["word"]), re.IGNORECASE)
            highlighted = pattern.sub("**{}**".format(w["word"]), ex)
            st.markdown("{}. *{}*".format(j, highlighted))

        st.markdown("---")
        st.markdown("**Значения (подробно):**")
        for j, m in enumerate(w["meanings"], 1):
            st.markdown(
                "<div style='background:#1a2035;border-left:4px solid #4f8ef7;"
                "border-radius:0 10px 10px 0;padding:12px 16px;margin:8px 0;color:#e0e6f0'>"
                "<b>{}.</b> {}</div>".format(j, m),
                unsafe_allow_html=True
            )

        st.markdown("---")
        st.markdown("**Словарная статья:**")
        syns = " | ".join(w["synonyms"])
        st.markdown(
            "> **{}** [{}] *{}*\n>\n> **Перевод:** {}\n>\n> **Уровень:** {}\n>\n> {}".format(
                w["word"], w["transcription"], w["part_of_speech"],
                w["translation"], w["level"], syns
            )
        )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#6a82b0;font-size:0.82rem'>"
    "📖 Electronic Dictionary · Python + Streamlit · NLP Edition"
    "</p>",
    unsafe_allow_html=True,
)
