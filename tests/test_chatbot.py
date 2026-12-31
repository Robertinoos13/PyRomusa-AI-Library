"""Testează clasa Chatbot: răspunsuri, motoare, cenzură, memorie."""
import sys
import types

import pytest

from pyromusa_ai import Chatbot

MOTOARE = ["modern", "stable", "optimized", "chaos", "unsmarty"]


@pytest.mark.parametrize("motor", MOTOARE)
def test_fiecare_motor_raspunde(bot, motor):
    raspuns = bot.reply_at("hello robot", engine_name=motor)
    assert raspuns.lower() == "hi human"


@pytest.mark.parametrize("motor", MOTOARE)
def test_mesajul_gol_nu_strica_nimic(bot, motor):
    assert isinstance(bot.reply_at("", engine_name=motor), str)


@pytest.mark.parametrize("motor", MOTOARE)
def test_cuvintele_cenzurate(bot, motor):
    raspuns = bot.reply_at("hello robot", engine_name=motor, censored_words={"human": "***"})
    assert "***" in raspuns
    assert "human" not in raspuns.lower()


def test_memoria_si_resetarea(bot):
    bot.reply_at("hello robot")
    assert len(bot.conversation_history) == 1
    bot.reset()
    assert bot.conversation_history == []
    assert bot.training_dataset == []


def test_fara_memorie(bot):
    bot.reply_at("hello robot", with_memory=False)
    assert bot.conversation_history == []


def test_debug_si_thinking_impreuna_dau_eroare(bot):
    from pyromusa_ai.errors import SameNotAllowedError

    with pytest.raises(SameNotAllowedError):
        bot.reply_at("hello robot", show_debug=True, show_thinking=True)


def test_raspuns_audio_fara_sunet_real(bot, monkeypatch):
    # Înlocuim pyrospeak cu o versiune falsă: serverul GitHub nu are boxe.
    spuse = []
    fals = types.ModuleType("pyrospeak")
    fals.speak = lambda **setari: spuse.append(setari["text_to_procces"])
    monkeypatch.setitem(sys.modules, "pyrospeak", fals)

    text = bot.reply_with_audio("hello robot")
    assert spuse == [text]


def test_numele_chatbotului():
    assert Chatbot(chatbot_name="Romusa").chatbot_name == "Romusa"
