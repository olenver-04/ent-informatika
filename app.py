"""Информатика к ЕНТ / ҰБТ-ға информатика — сайт-тренажёр внутри Streamlit.

Сайт лежит в папке site/. Streamlit показывает его во встроенном фрейме,
поэтому CSS и JS собираются в одну HTML-страницу.
"""
import re
from pathlib import Path

import streamlit as st

SITE = Path(__file__).parent / "site"

st.set_page_config(page_title="Информатика к ЕНТ", page_icon=":material/school:", layout="wide")

# Убираем шапку и отступы Streamlit: сайт занимает всё окно.
st.markdown(
    """<style>
    header[data-testid="stHeader"], footer, #MainMenu {display: none;}
    .block-container {padding: 0 !important; max-width: 100% !important;}
    iframe {height: 100vh !important; display: block;}
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_data
def build_page() -> str:
    read = lambda name: (SITE / name).read_text(encoding="utf-8")

    css = read("style.css")
    for name in ("tokens.css", "base.css"):
        css = css.replace(f'@import url("./{name}");', read(name))

    html = read("index.html")
    html = html.replace('<link rel="stylesheet" href="style.css">', f"<style>\n{css}\n</style>")
    # Скрипты встраиваем в страницу; функция в замене, чтобы \ в коде не трактовались как шаблон.
    html = re.sub(
        r'<script src="([\w.]+)"></script>',
        lambda m: "<script>\n" + read(m.group(1)) + "\n</script>",
        html,
    )
    # Во фрейме Streamlit ссылки «#раздел» иначе ведут на адрес самого приложения:
    # перехватываем их и меняем только хеш страницы.
    fix_links = """<script>
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="#"]');
  if (!a) return;
  e.preventDefault();
  location.hash = a.getAttribute('href');
});
</script>"""
    return html.replace("</head>", fix_links + "\n</head>", 1)


# Страница собрана из наших файлов в site/, это не пользовательский ввод.
st.iframe(build_page(), height=900)
