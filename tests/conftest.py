"""Setări comune pentru toate testele. PyTest încarcă singur acest fișier."""
import random

import pytest

from pyromusa_ai import Chatbot


@pytest.fixture(autouse=True)
def mediu_curat(tmp_path, monkeypatch):
    """Fiecare test rulează într-un folder temporar, cu aceeași sămânță aleatoare."""
    monkeypatch.chdir(tmp_path)
    random.seed(0)


@pytest.fixture
def bot():
    """Un chatbot mic, deja antrenat."""
    chatbot = Chatbot()
    chatbot.trainer.add_data("hello robot", "hi human")
    chatbot.trainer.start()
    return chatbot
