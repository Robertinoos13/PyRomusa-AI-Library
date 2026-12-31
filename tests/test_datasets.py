"""Testează că toate dataset-urile pregătite se încarcă."""
import pytest

from pyromusa_ai import Chatbot, RealChatbot

DATASETURI = [
    ("english", "low"),
    ("english", "mid"),
    ("english", "high"),
    ("romanian", "low"),
    ("romanian", "mid"),
    ("romanian", "high"),
    ("romanian", "high quality 1"),
    ("romanian", "high quality 2"),
    ("romanian", "teacher"),
]


def incarca(bot, limba, nume, capsys):
    getattr(bot.prepared_datasets, limba).load_prepared_dataset(nume)
    # Librăria doar afișează erorile de încărcare, deci le căutăm în text.
    text = capsys.readouterr().out
    assert "ERROR" not in text, text


@pytest.mark.parametrize("limba,nume", DATASETURI)
def test_dataset_pentru_chatbot(limba, nume, capsys):
    bot = Chatbot()
    incarca(bot, limba, nume, capsys)
    assert len(bot.training_dataset) > 0


@pytest.mark.parametrize("limba,nume", DATASETURI)
def test_dataset_pentru_realchatbot(limba, nume, capsys):
    bot = RealChatbot()
    incarca(bot, limba, nume, capsys)
    assert bot.qa_pairs or bot.raw_texts or bot.training_text
