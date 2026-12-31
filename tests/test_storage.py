"""Testează salvarea și încărcarea unui Chatbot."""
from pyromusa_ai import Chatbot


def test_salvare_si_incarcare(bot, tmp_path):
    bot.storage.save_on_file("salvat", str(tmp_path))

    copie = Chatbot()
    copie.storage.load_from_file(str(tmp_path), "salvat")

    assert copie.reply_at("hello robot") == "hi human"
