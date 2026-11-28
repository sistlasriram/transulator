from pathlib import Path

import argostranslate.package
import argostranslate.translate


def _available_packages():
    return [
        package
        for package in argostranslate.package.get_available_packages()
        if package.type == "translate"
    ]


def get_language_options():
    names_by_code = {}
    for package in _available_packages():
        names_by_code[package.from_code] = package.from_name
        names_by_code[package.to_code] = package.to_name

    counts = {}
    for name in names_by_code.values():
        key = name.casefold()
        counts[key] = counts.get(key, 0) + 1

    options = {}
    for code, name in names_by_code.items():
        label = f"{name} ({code})" if counts[name.casefold()] > 1 else name
        options[label] = code
    return dict(sorted(options.items(), key=lambda item: item[0].casefold()))


def get_required_packages(source_code, target_code):
    if source_code == target_code:
        return []

    installed_pairs = {
        (package.from_code, package.to_code)
        for package in argostranslate.package.get_installed_packages()
    }
    if (source_code, target_code) in installed_pairs:
        return []

    available = {
        (package.from_code, package.to_code): package
        for package in _available_packages()
    }
    direct_package = available.get((source_code, target_code))
    if direct_package:
        return [direct_package]

    if source_code == "en" or target_code == "en":
        return None

    pivot_pairs = ((source_code, "en"), ("en", target_code))
    required = []
    for pair in pivot_pairs:
        if pair in installed_pairs:
            continue
        package = available.get(pair)
        if package is None:
            return None
        required.append(package)
    return required


def install_packages(packages):
    for package in packages:
        downloaded_path = package.download()
        try:
            argostranslate.package.install_from_path(downloaded_path)
        finally:
            path = Path(downloaded_path)
            if path.exists():
                path.unlink()


def translate(source_code, target_code, input_text):
    installed_languages = {
        language.code: language
        for language in argostranslate.translate.get_installed_languages()
    }
    source_language = installed_languages.get(source_code)
    target_language = installed_languages.get(target_code)
    if source_language is None or target_language is None:
        raise RuntimeError("The selected offline translation model is not installed.")

    direct_translation = source_language.get_translation(target_language)
    if direct_translation is not None:
        return direct_translation.translate(input_text)

    english = installed_languages.get("en")
    if english is None:
        raise RuntimeError("The English pivot model is not installed.")

    source_to_english = source_language.get_translation(english)
    english_to_target = english.get_translation(target_language)
    if source_to_english is None or english_to_target is None:
        raise RuntimeError("No installed offline model supports this language pair.")

    intermediate_text = source_to_english.translate(input_text)
    return english_to_target.translate(intermediate_text)
