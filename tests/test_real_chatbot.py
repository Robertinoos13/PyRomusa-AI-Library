"""Testează RealChatbot (transformerul PyTorch) cu un antrenament foarte scurt."""
import pytest
import torch

from pyromusa_ai import RealChatbot


@pytest.fixture
def model():
    torch.manual_seed(0)
    bot = RealChatbot()
    bot.trainer.add_data("hello robot how are you today", "i am fine thank you very much " * 4)
    bot.trainer.start(epochs=2, use_gpu_if_is_available=False)
    return bot


def test_antrenare_si_raspuns(model):
    assert model.total_trained_epochs == 2
    assert isinstance(model.reply_at("hello", max_new_tokens=5), str)


def test_numar_de_parametri(model):
    assert model.show_number_of_parameters(with_print=False) > 0


def test_salvare_si_incarcare(model, tmp_path):
    model.storage.save_on_file("model", str(tmp_path))

    copie = RealChatbot()
    copie.storage.load_from_file("model", str(tmp_path))

    assert copie.vocabulary_size == model.vocabulary_size
    for original, incarcat in zip(model.LLMModel.parameters(), copie.LLMModel.parameters()):
        assert torch.equal(original.cpu(), incarcat.cpu())


def test_resetare(model):
    model.reset()
    assert model.total_trained_epochs == 0
    assert model.training_text == ""


def test_dataset_prea_mic_da_eroare():
    bot = RealChatbot()
    bot.trainer.add_data("a", "b")
    with pytest.raises(ValueError):
        bot.trainer.start(epochs=1)
