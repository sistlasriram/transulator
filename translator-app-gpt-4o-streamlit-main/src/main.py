import streamlit as st

from translator_utils import (
    get_language_options,
    get_required_packages,
    install_packages,
    translate,
)

st.set_page_config(
    page_title="Translator App - Offline",
    page_icon="🈶",
    layout="centered",
)

st.markdown(
    """
    <style>
        .block-container {
            max-width: 740px;
            padding-top: 4rem;
        }
        [data-testid="stTextArea"] textarea {
            min-height: 120px;
        }
        @media (max-width: 768px) {
            .block-container {
                padding-top: 2rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🈶 Translator App - Offline")
st.caption(
    "Local translation with no API fees or online request quotas. "
    "Text stays on this device; model downloads require internet."
)

try:
    language_options = get_language_options()
except Exception as exc:
    st.error(
        "Could not load the offline model catalog. Connect to the internet once, then "
        f"reload the app. Details: {exc}"
    )
    st.stop()

language_names = list(language_options)
if not language_names:
    st.error("No offline translation models are available.")
    st.stop()

english_name = next(
    (name for name, code in language_options.items() if code == "en"),
    language_names[0],
)
french_name = next(
    (name for name, code in language_options.items() if code == "fr"),
    next((name for name in language_names if name != english_name), english_name),
)

input_col, output_col = st.columns(2)
with input_col:
    input_language = st.selectbox(
        "Input Language",
        language_names,
        index=language_names.index(english_name),
    )
with output_col:
    output_languages = [name for name in language_names if name != input_language]
    output_language = st.selectbox(
        "Output Language",
        output_languages,
        index=output_languages.index(french_name)
        if french_name in output_languages
        else 0,
    )

input_text = st.text_area(
    "Type the text to be translated",
    placeholder="Enter text here...",
)

source_code = language_options[input_language]
target_code = language_options[output_language]

try:
    required_packages = get_required_packages(source_code, target_code)
except Exception as exc:
    st.error(f"Could not check offline models. Details: {exc}")
    st.stop()

if required_packages is None:
    st.warning(
        "No downloadable offline model route is available for this language pair. "
        "Choose another pair."
    )
elif required_packages:
    st.info(
        f"Download {len(required_packages)} model package(s) once to enable this pair. "
        "The first download needs internet; translation runs locally afterward."
    )
    if st.button("Download offline model(s)", type="primary"):
        with st.spinner("Downloading and installing translation models..."):
            try:
                install_packages(required_packages)
                st.success("Offline models installed. You can now translate.")
                st.rerun()
            except Exception as exc:
                st.error(f"Could not install the offline model. Details: {exc}")
else:
    if st.button("Translate", type="primary"):
        if not input_text.strip():
            st.warning("Enter some text to translate.")
        else:
            with st.spinner("Translating locally..."):
                try:
                    translated_text = translate(
                        source_code,
                        target_code,
                        input_text.strip(),
                    )
                    st.success(translated_text)
                except Exception as exc:
                    st.error(f"Offline translation failed. Details: {exc}")
