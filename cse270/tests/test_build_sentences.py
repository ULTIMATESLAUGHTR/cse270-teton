import pytest
import json
import build_sentences
from build_sentences import (get_seven_letter_word, parse_json_from_file, choose_sentence_structure,
                              get_pronoun, get_article, get_word, fix_agreement, build_sentence, structures)


def test_get_seven_letter_word(monkeypatch):
    prompts = []
    monkeypatch.setattr("builtins.input", lambda prompt: prompts.append(prompt) or "seventeen")

    assert get_seven_letter_word() == "SEVENTEEN"
    assert prompts == ["Please enter a word with at least 7 letters: "]


def test_get_seven_letter_word_rejects_short_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt: "short")

    with pytest.raises(ValueError):
        get_seven_letter_word()


def test_parse_json_from_file(tmp_path):
    file_path = tmp_path / "words.json"
    expected = {"nouns": ["apple"], "verbs": ["run"]}
    file_path.write_text(json.dumps(expected), encoding="utf-8")

    assert parse_json_from_file(file_path) == expected


def test_parse_json_from_file_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        parse_json_from_file(tmp_path / "missing.json")


def test_parse_json_from_file_invalid_json(tmp_path):
    file_path = tmp_path / "invalid.json"
    file_path.write_text("{", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        parse_json_from_file(file_path)


def test_choose_sentence_structure(monkeypatch):
    selected = structures[2]
    choices = []

    def choose(options):
        choices.append(options)
        return selected

    monkeypatch.setattr(build_sentences.random, "choice", choose)

    assert choose_sentence_structure() is selected
    assert choices == [structures]


def test_get_pronoun(monkeypatch):
    monkeypatch.setattr(build_sentences.random, "choice", lambda options: options[0])

    assert get_pronoun() == "he"


def test_get_article(monkeypatch):
    monkeypatch.setattr(build_sentences.random, "choice", lambda options: options[1])

    assert get_article() == "the"


def test_get_word_uses_letter_as_zero_based_index():
    assert get_word("A", ["first", "second", "third"]) == "first"
    assert get_word("C", ["first", "second", "third"]) == "third"


def test_fix_agreement_adds_verb_s_for_he_or_she():
    sentence = ["she", "quickly", "run"]

    assert fix_agreement(sentence) is None
    assert sentence == ["she", "quickly", "runs"]


def test_fix_agreement_changes_a_to_an_before_vowel_and_keeps_a_before_consonant():
    vowel_sentence = ["a", "small", "apple"]
    consonant_sentence = ["a", "small", "pear"]

    fix_agreement(vowel_sentence)
    fix_agreement(consonant_sentence)

    assert vowel_sentence[0] == "an"
    assert consonant_sentence[0] == "a"


def test_fix_agreement_adds_s_to_verb_when_sentence_starts_with_the():
    sentence = ["the", "small", "bird", "quickly", "fly"]

    fix_agreement(sentence)

    assert sentence[-1] == "flys"


def test_fix_agreement_does_not_change_other_pronouns_or_noninitial_the():
    sentence = ["they", "quickly", "run", "the", "small", "bird"]

    fix_agreement(sentence)

    assert sentence == ["they", "quickly", "run", "the", "small", "bird"]


def test_build_sentence_uses_each_structure_part(monkeypatch):
    choice_results = iter(["he", "a", "the"])
    monkeypatch.setattr(build_sentences.random, "choice", lambda options: next(choice_results))
    data = {
        "adjectives": ["adj-a", "adj-b", "bright", "adj-d", "adj-e", "gentle", "adj-g"],
        "nouns": ["noun-a", "noun-b", "noun-c", "daisy", "noun-e", "noun-f", "orange"],
        "verbs": ["verb-a", "walk", "verb-c", "verb-d", "verb-e", "verb-f", "verb-g"],
        "adverbs": ["quickly", "adv-b", "adv-c", "adv-d", "adv-e", "adv-f", "adv-g"],
        "prepositions": ["prep-a", "prep-b", "prep-c", "prep-d", "under", "prep-f", "prep-g"],
    }
    structure = ["PRO", "ADV", "VERB", "ART", "ADJ", "NOUN", "PREP", "ART", "ADJ", "NOUN"]

    result = build_sentence("ABCDEFG", structure, data)

    assert result == "He quickly walks a bright daisy under the gentle orange"


def test_build_sentence_with_empty_structure():
    assert build_sentence("ABCDEFG", [], {}) == ""


def test_build_sentence_ignores_unrecognized_structure_part():
    assert build_sentence("ABCDEFG", ["UNKNOWN"], {}) == ""