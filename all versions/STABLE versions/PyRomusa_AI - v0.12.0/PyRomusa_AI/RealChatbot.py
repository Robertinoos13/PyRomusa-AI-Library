import re
import unicodedata
from datetime import datetime
import time
import difflib
import importlib
import random
from types import SimpleNamespace
from . import __version__

from typing import TYPE_CHECKING, Iterable, Union

if TYPE_CHECKING:
    import argostranslate.package
    import argostranslate.translate

class RealChatbot:
    def __init__(
        self,
        chatbot_name: str = "Chatbot",
        chatbot_description: str = "This chatbot does not yet have a description.",
        d_model: int = 32,
        num_heads: int = 2,
        num_layers: int = 2,
        max_len: int = 512,
        dropout: float = 0.1,
        block_size: int = 64,
        tokenizer_type: str = "semiwords-level"
    ):
        """
        Initializes the RealChatbot PyTorch transformer model with specified architecture hyperparameters.

        Args:
            chatbot_name (str, optional): Name of the chatbot. Defaults to "Chatbot".
            chatbot_description (str, optional): Description of the model.
            d_model (int, optional): Embedding dimension size. Defaults to 32.
            num_heads (int, optional): Number of attention heads. Defaults to 2.
            num_layers (int, optional): Number of transformer blocks. Defaults to 2.
            max_len (int, optional): Maximum sequence length. Defaults to 512.
            dropout (float, optional): Dropout probability. Defaults to 0.1.
            block_size (int, optional): Context block size. Defaults to 64.
            tokenizer_type (str, optional): Tokenizer type ('char-level', 'word-level', or 'semiwords-level'). Defaults to "semiwords-level".

        Raises:
            ImportError: If PyTorch is not installed.
        """
        try:
            import torch
            import torch.nn as nn
            import torch.nn.functional as F
        except ImportError as exc:
            raise ImportError("PyTorch is required to use RealChatbot. Install it with 'pip install torch'.") from exc

        self.torch = torch
        self.nn = nn
        self.F = F

        self.chatbot_name = chatbot_name
        self.chatbot_description = chatbot_description
        self.block_size = block_size
        self.created_on = datetime.now().strftime("%Y/%m/%d")
        self.created_on_version = __version__
        
        self.d_model = d_model
        self.num_heads = num_heads
        self.num_layers = num_layers
        self.max_len = max_len
        self.dropout = dropout

        # Tokeni speciali ca unități atomice (accesibili ca bot.SPECIAL_TOKENS)
        self.SPECIAL_TOKENS = (
            "<example_type=Q&A>",
            "<END_QA>",
            "<example_type=RAW>",
            "<END_RAW>"
        )

        # Listă locală și temporală pentru răspunsurile banate de utilizator în sesiunea curentă
        self.banned_replies_by_the_user = []

        self.vocabulary = set()
        self.vocabulary_size = max(1, len(self.vocabulary))
        self.char_to_index = {char: index for index, char in enumerate(self.vocabulary)}
        self.index_to_char = {index: char for index, char in enumerate(self.vocabulary)}

        self.qa_pairs  = []
        self.raw_texts = []
        self.training_text = ""
        self.tokenizer_type = tokenizer_type
        self.final_loss = 0
        self.total_trained_epochs = 0
        self.last_used_datetime = datetime.now().strftime("%Y/%m/%d")

        self.device = self.torch.device("cuda" if self.torch.cuda.is_available() else "cpu")

        self.MultiHeadAttention = self._build_multi_head_attention_class()(
            d_model=d_model, num_heads=num_heads, dropout=dropout
        )
        self.FeedForward = self._build_feed_forward_class()(
            d_model=d_model, dropout=dropout
        )
        self.TransformerBlock = self._build_transformer_block_class()(
            d_model=d_model, num_heads=num_heads, dropout=dropout, max_len=max_len
        )

        self.trainer           = self.Train(self)
        self.prepared_datasets = self.Datasets(self)
        self.storage           = self.Storage(self)
        self.utils             = self.Utils(self)

    def _tokenize(self, text: str):
        """
        Tokenizes input text based on the configured tokenizer type (character-level, word-level, or semiwords-level),
        ensuring special tokens are extracted cleanly as atomic units.

        Args:
            text (str): Input text to tokenize.

        Returns:
            list: List of character, word, or semi-word tokens.
        """
        if not text:
            return []

        # Izolarea tokenilor speciali ca unități atomice
        special_escaped = [re.escape(tok) for tok in self.SPECIAL_TOKENS]
        special_pattern = "|".join(special_escaped)
        
        parts = re.split(f"({special_pattern})", text) if special_pattern else [text]
        tokens = []

        for part in parts:
            if not part:
                continue
            if part in self.SPECIAL_TOKENS:
                tokens.append(part)
            else:
                if self.tokenizer_type.lower() in ("word-level", "words-level", "w", "word-tokenizer"):
                    tokens.extend(re.findall(r"\w+|[^\w\s]|\s+", part, flags=re.UNICODE))
                elif self.tokenizer_type.lower() in ("char-level", "chars-level", "c", "char-tokenizer"):
                    tokens.extend(list(part))
                else:
                    # Fallback implicit pe semiwords-level
                    # Tokenizer inteligent bazat pe regex pentru sub-cuvinte (semiwords)
                    tokens.extend(re.findall(r"[a-zA-ZșțăîâȘȚĂÎÂ0-9]{1,3}|\w+|[^\w\s]|\s+", part, flags=re.UNICODE))
                
        return tokens
    
    def _build_multi_head_attention_class(self):
        """
        Builds and returns a PyTorch MultiHeadAttention PyTorch module class.

        Returns:
            nn.Module: The Multi-Head Attention neural network module class.
        """
        nn = self.nn
        torch = self.torch
        F = self.F

        class _MultiHeadAttention(nn.Module):
            def __init__(self, d_model, num_heads, dropout=0.1, max_len=512):
                super().__init__()
                self.num_heads = num_heads
                self.d_head = d_model // num_heads
                self.W_q = nn.Linear(d_model, d_model, bias=False)
                self.W_k = nn.Linear(d_model, d_model, bias=False)
                self.W_v = nn.Linear(d_model, d_model, bias=False)
                self.W_o = nn.Linear(d_model, d_model, bias=False)
                self.attn_dropout = nn.Dropout(dropout)
                self.register_buffer("mask", torch.tril(torch.ones(max_len, max_len)))

            def forward(self, x):
                B, T, C = x.shape
                Q = self.W_q(x).view(B, T, self.num_heads, self.d_head).transpose(1, 2)
                K = self.W_k(x).view(B, T, self.num_heads, self.d_head).transpose(1, 2)
                V = self.W_v(x).view(B, T, self.num_heads, self.d_head).transpose(1, 2)
                scores = Q @ K.transpose(-2, -1) / (self.d_head ** 0.5)
                scores = scores.masked_fill(self.mask[:T, :T] == 0, float("-inf"))
                weights = self.attn_dropout(F.softmax(scores, dim=-1))
                out = weights @ V
                return self.W_o(out.transpose(1, 2).contiguous().view(B, T, C))

        return _MultiHeadAttention

    def _build_feed_forward_class(self):
        """
        Builds and returns a FeedForward neural network module class.

        Returns:
            nn.Module: The FeedForward neural network module class.
        """
        nn = self.nn

        class _FeedForward(nn.Module):
            def __init__(self, d_model, dropout=0.1):
                super().__init__()
                self.net = nn.Sequential(
                    nn.Linear(d_model, 4 * d_model),
                    nn.ReLU(),
                    nn.Dropout(dropout),
                    nn.Linear(4 * d_model, d_model),
                )

            def forward(self, x):
                return self.net(x)

        return _FeedForward

    def _build_transformer_block_class(self):
        """
        Builds and returns a Transformer block module combining attention, feed-forward, and layer normalization.

        Returns:
            nn.Module: The Transformer block module class.
        """
        nn = self.nn
        MultiHeadAttention = self._build_multi_head_attention_class()
        FeedForward = self._build_feed_forward_class()

        class _TransformerBlock(nn.Module):
            def __init__(self, d_model, num_heads, dropout=0.1, max_len=512):
                super().__init__()
                self.attention = MultiHeadAttention(d_model, num_heads, dropout, max_len)
                self.ffn = FeedForward(d_model, dropout)
                self.ln1 = nn.LayerNorm(d_model)
                self.ln2 = nn.LayerNorm(d_model)
                self.dropout = nn.Dropout(dropout)

            def forward(self, x):
                x = x + self.dropout(self.attention(self.ln1(x)))
                x = x + self.dropout(self.ffn(self.ln2(x)))
                return x

        return _TransformerBlock

    def _build_llm_model_class(self):
        """
        Builds and returns the complete autoregressive LLM model class incorporating embeddings and stacked transformer blocks.

        Returns:
            nn.Module: The LLM PyTorch module class.
        """
        nn = self.nn
        torch = self.torch
        F = self.F
        TransformerBlock = self._build_transformer_block_class()

        class _LLMModel(nn.Module):
            def __init__(self, vocab_size, d_model, num_heads, num_layers, dropout=0.1, max_len=512):
                super().__init__()
                self.embedding = nn.Embedding(vocab_size, d_model)
                self.pos_enc = nn.Embedding(max_len, d_model)
                self.drop_emb = nn.Dropout(dropout)
                self.blocks = nn.Sequential(
                    *[TransformerBlock(d_model, num_heads, dropout, max_len) for _ in range(num_layers)]
                )
                self.ln_final = nn.LayerNorm(d_model)
                self.lm_head = nn.Linear(d_model, vocab_size, bias=False)

            def forward(self, x):
                B, T = x.shape
                x = self.drop_emb(self.embedding(x) + self.pos_enc(torch.arange(T, device=x.device)))
                return self.lm_head(self.ln_final(self.blocks(x)))

            def generate(self, start_tokens, max_new_tokens=100, stop_token=None, temperature=1.0, top_k=None, top_p=1.0):
                self.eval()
                tokens = start_tokens
                safe_temp = temperature if temperature > 0 else 1e-8

                for _ in range(max_new_tokens):
                    tokens_cond = tokens[:, -self.pos_enc.num_embeddings:]
                    logits = self(tokens_cond)[:, -1, :] / safe_temp

                    # 1. Filtrare top_k
                    if top_k is not None and top_k > 0:
                        k = min(int(top_k), logits.size(-1))
                        top_k_values, _ = torch.topk(logits, k, dim=-1)
                        kth_value = top_k_values[:, -1].unsqueeze(-1)
                        logits = torch.where(
                            logits < kth_value,
                            torch.full_like(logits, float("-inf")),
                            logits,
                        )

                    # 2. Filtrare top_p (nucleus sampling)
                    if top_p is not None and 0.0 < top_p < 1.0:
                        sorted_logits, sorted_indices = torch.sort(logits, descending=True, dim=-1)
                        sorted_probs = F.softmax(sorted_logits, dim=-1)
                        cumulative_probs = torch.cumsum(sorted_probs, dim=-1)

                        # Păstrăm primul token care depășește pragul top_p, eliminând restul cozii
                        sorted_indices_to_remove = cumulative_probs > top_p
                        sorted_indices_to_remove[:, 1:] = sorted_indices_to_remove[:, :-1].clone()
                        sorted_indices_to_remove[:, 0] = False

                        indices_to_remove = sorted_indices_to_remove.scatter(
                            dim=-1, index=sorted_indices, src=sorted_indices_to_remove
                        )
                        logits = logits.masked_fill(indices_to_remove, float("-inf"))

                    scores = F.softmax(logits, dim=-1)
                    next_tok = torch.multinomial(scores, 1)
                    tokens = torch.cat([tokens, next_tok], dim=1)

                    if stop_token is not None and next_tok.item() == stop_token:
                        break

                return tokens

        return _LLMModel

    def _strip_diacritics_for_censorship(self, text):
        """ 
        Normalize text for case-insensitive, diacritic-insensitive word matching. Converts the input to a string, applies Unicode NFKD normalization, removes combining characters, and converts the result to lowercase. 
        
        Args: 
            text (str): The input value to normalize. 
            
        Returns: 
            str: The normalized text with combining characters removed and all letters converted to lowercase. 
        """
        return ''.join(
            ch for ch in unicodedata.normalize('NFKD', str(text))
            if not unicodedata.combining(ch)
        ).lower()

    def _apply_censored_words(self, text, censored_words=None):
        """ 
        Replace whole words matching a censorship dictionary. Matches words case-insensitively and without diacritic distinctions, while preserving the original text's punctuation, whitespace, and uncensored words. Replacement values of None are treated as empty strings. If the censorship dictionary is missing or invalid, the original text is returned unchanged, except that None is converted to an empty string. 
        
        Args: 
            text: The input text to process. 
            censored_words (dict, optional): A mapping of words to their replacement strings. Matching ignores case and diacritics. 
        
        Returns: 
            str: The processed text with matching words replaced. 
        """
        value = "" if text is None else str(text)
        if not censored_words:
            return value

        normalized_map = {}
        try:
            for bad_word, replacement in dict(censored_words).items():
                normalized_bad = self._strip_diacritics_for_censorship(bad_word).strip()
                if not normalized_bad:
                    continue
                normalized_map[normalized_bad] = "" if replacement is None else str(replacement)
        except Exception:
            return value

        if not normalized_map:
            return value

        parts = re.findall(r"\w+|[^\w]+", value, flags=re.UNICODE)
        if not parts:
            return value

        censored_parts = []
        for part in parts:
            if re.fullmatch(r"\w+", part, flags=re.UNICODE):
                normalized_part = self._strip_diacritics_for_censorship(part)
                censored_parts.append(normalized_map.get(normalized_part, part))
            else:
                censored_parts.append(part)

        return "".join(censored_parts)

    def _load_argostranslate_runtime(self):
        """
        Load the necessary modules from the argostranslate library
        """
        if "argostranslate" not in globals():
            globals()["argostranslate"] = importlib.import_module("argostranslate")
        if not hasattr(globals()["argostranslate"], "package"):
            globals()["argostranslate"].package = importlib.import_module("argostranslate.package")
        if not hasattr(globals()["argostranslate"], "translate"):
            globals()["argostranslate"].translate = importlib.import_module("argostranslate.translate")

    def _ensure_argos_package(self, from_code: str, to_code: str, index_updated: bool = False) -> bool:
        """
        Ensures that the Argos Translate package for the pair (from_code -> to_code) is installed. 
        Returns True if the package is available/installed, otherwise False.
        """
        self._load_argostranslate_runtime()

        if not from_code or not to_code or from_code == to_code:
            return True

        installed_packages = argostranslate.package.get_installed_packages()
        if any(pkg.from_code == from_code and pkg.to_code == to_code for pkg in installed_packages):
            return True

        if not index_updated:
            argostranslate.package.update_package_index()

        available_packages = argostranslate.package.get_available_packages()
        package_to_install = next(
            (pkg for pkg in available_packages if pkg.from_code == from_code and pkg.to_code == to_code),
            None
        )

        if package_to_install is None:
            return False

        download_path = package_to_install.download()
        argostranslate.package.install_from_path(download_path)
        return True

    def _single_generation_step(self, 
            prompt: str, 
            max_new_tokens: int, 
            temperature: float, 
            auto_write_prompt_on_default_QA_formating: bool, 
            censored_words: dict, 
            translate_mode=False,
            prompt_language="en",
            translate_input_in="en",
            translate_output_in="es",
            top_k: int=None,
            top_p: float=0.9,
            auto_fallback_if_token: bool=True):
        """
        Executes a single generation attempt for the given prompt.

        Args:
            prompt (str): Input prompt.
            max_new_tokens (int): Max tokens to generate.
            temperature (float): Sampling temperature.
            auto_write_prompt_on_default_QA_formating (bool): Whether to wrap prompt in Q&A format.
            censored_words (dict): Words to censor.
            translate_mode (bool, optional): Enable translation mode so that the chatbot can understand you or speak directly in your language, if available. Make sure to adjust the `prompt_language`/`translate_input_in`/`translate_output_in` parameters accordingly, based on your needs. Defaults to False.
            prompt_language (str, optional): Specify the language in which the prompt is written. This is necessary so that the translator knows the source language of the prompt, allowing it to be translated into the language set in the `translate_input_in` parameter. Defaults to 'en'
            translate_input_in (str, optional): Configure the translator to translate your prompt into a specific language, so that the chatbot can understand you even if you don't speak its language. Defaults to 'en'
            translate_output_in (str, optional): Configure the translator to translate the chatbot's response into a specific language, so that you can understand what the chatbot is saying, even if the chatbot does not know your language. Defaults to 'es'
            auto_fallback_if_token (bool, optional): Returns a fallback message in the event that the tokenizer system encounters a token belonging to the chatbot's dataset structure. You can find out which tokens trigger this by running the code `print(bot.SPECIAL_TOKENS)`. Defaults to True

        Returns:
            str: The generated text response.
        """
        if auto_fallback_if_token == True:

            prompt_tokens = self._tokenize(prompt)
        
            if any(token in self.SPECIAL_TOKENS for token in prompt_tokens):
                return random.choice([
                    "I'm sorry, but I cannot answer that.", 
                    "Can you provide more context so I can understand what this is about?", 
                    "This prompt contains a token from my dataset, and as long as it is present, I cannot provide a direct response.", 
                    "Your prompt seems a bit odd to me. Could you rephrase it?",
                    "Please rephrase your prompt, but use normal words, no tokens.",
                    "I am not permitted to respond to prompts containing such content using tokens. Please use only common words.",
                    " "
                ])
            
        if translate_mode:
            argostranslate.package.update_package_index()
            self._ensure_argos_package(prompt_language, translate_input_in, index_updated=True)
            self._ensure_argos_package(translate_input_in, translate_output_in, index_updated=True)

        if auto_write_prompt_on_default_QA_formating:
            prompt = f"<example_type=Q&A>\nQ: {prompt}\nA:"

        if translate_mode and prompt_language != translate_input_in:
            prompt = argostranslate.translate.translate(prompt, prompt_language, translate_input_in)

        prompt_tokens = self._tokenize(prompt)
        
        input_indices = [self.char_to_index[tok] for tok in prompt_tokens if tok in self.char_to_index]

        if not input_indices:
            input_indices = [0]

        input_tensor = self.torch.tensor([input_indices], dtype=self.torch.long).to(self.device)

        with self.torch.no_grad():
            generated_tokens = self.LLMModel.generate(
                start_tokens=input_tensor,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_k=top_k,
                top_p=top_p,
            )

        generated_indices = generated_tokens[0].tolist()
        output_text = "".join([self.index_to_char.get(idx, "") for idx in generated_indices])

        end_token = "<END_QA>"
        if end_token in output_text:
            output_text = output_text.split(end_token)[0]

        answer_marker = "A:"
        if answer_marker in output_text:
            output_text = output_text.split(answer_marker, 1)[1]

        output_text = self._apply_censored_words(output_text, censored_words=censored_words)
        if translate_mode and translate_input_in != translate_output_in:
            output_text = argostranslate.translate.translate(output_text, translate_input_in, translate_output_in)

        return output_text.strip()


    def reply_at(
        self, 
        prompt: str, 
        max_new_tokens: int = 150, 
        temperature: float = 0.8, 
        auto_write_prompt_on_default_QA_formating: bool = True, 
        censored_words: dict = {},
        feedback_mode: bool = False,
        max_allowed_similarity_procent_with_banned_replies: float = 0.8,
        max_attempts_to_regenerate_in_feedback_mode: int = 3,
        show_total_time_of_generating_when_ends: bool = False,
        translate_mode = False,
        prompt_language = "en",
        translate_input_in = "en",
        translate_output_in = "es",
        top_k: int = None,
        top_p: float = 0.9,
        auto_fallback_if_token: bool = True
    ):
        """
        Generates a response from the trained transformer model given a prompt, 
        with optional interactive user feedback mode and similarity filtering against banned replies.

        Args:
            prompt (str): The input prompt from the user.
            max_new_tokens (int, optional): Maximum new tokens to generate. Defaults to 150.
            temperature (float, optional): Sampling temperature. Defaults to 0.8.
            auto_write_prompt_on_default_QA_formating (bool, optional): Whether to wrap prompt in Q&A format. Defaults to True.
            censored_words (dict, optional): Dictionary of words to censor. Defaults to {}.
            feedback_mode (bool, optional): Enables interactive y/n feedback loop. Defaults to False.
            max_allowed_similarity_procent_with_banned_replies (float, optional): Max similarity threshold with banned replies. Defaults to 0.8.
            max_attempts_to_regenerate_in_feedback_mode (int, optional): Max regeneration attempts in feedback mode. Defaults to 3.
            show_total_time_of_generating_when_ends (bool, optional): Displays the total number of seconds spent generating a response. Does not work if feedback_mode=True. Defaults to False.
            translate_mode (bool, optional): Enable translation mode so that the chatbot can understand you or speak directly in your language, if available. Make sure to adjust the `prompt_language`/`translate_input_in`/`translate_output_in` parameters accordingly, based on your needs. Defaults to False.
            prompt_language (str, optional): Specify the language in which the prompt is written. This is necessary so that the translator knows the source language of the prompt, allowing it to be translated into the language set in the `translate_input_in` parameter. Defaults to 'en'.
            translate_input_in (str, optional): Configure the translator to translate your prompt into a specific language, so that the chatbot can understand you even if you don't speak its language. Defaults to 'en'.
            translate_output_in (str, optional): Configure the translator to translate the chatbot's response into a specific language, so that you can understand what the chatbot is saying, even if the chatbot does not know your language. Defaults to 'es'.
            top_k (int, optional): Number of highest-probability tokens to keep before filtering. Set to None to disable. Defaults to None.
            top_p (float, optional): Cumulative probability threshold (nucleus sampling) for keeping top tokens. Defaults to 0.9.
            auto_fallback_if_token (bool, optional): Returns a fallback message in the event that the tokenizer system encounters a token belonging to the chatbot's dataset structure. You can find out which tokens trigger this by running the code `print(bot.SPECIAL_TOKENS)`. Defaults to True

        Returns:
            str: The generated response text.
        """
        if not hasattr(self, 'LLMModel') or self.LLMModel is None:
            print("WARNING: The model has not been trained yet. Run 'bot.trainer.start()' first.")
            return ""

        timer_start = time.perf_counter()

        self.LLMModel.eval()
        self.last_used_datetime = datetime.now().strftime("%Y/%m/%d")

        generated_responses_pool = []

        for attempt in range(max_attempts_to_regenerate_in_feedback_mode):
            output_text = self._single_generation_step(
                prompt=prompt,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                auto_write_prompt_on_default_QA_formating=auto_write_prompt_on_default_QA_formating,
                censored_words=censored_words,
                translate_mode=translate_mode,
                prompt_language=prompt_language,
                translate_input_in=translate_input_in,
                translate_output_in=translate_output_in,
                top_k=top_k,
                top_p=top_p,
                auto_fallback_if_token=auto_fallback_if_token
            )

            generated_responses_pool.append(output_text)

            max_sim = 0.0
            if self.banned_replies_by_the_user:
                similarities = [
                    difflib.SequenceMatcher(None, output_text, banned).ratio()
                    for banned in self.banned_replies_by_the_user
                ]
                max_sim = max(similarities) if similarities else 0.0

            if feedback_mode:
                if max_sim >= max_allowed_similarity_procent_with_banned_replies:
                    continue

                print(output_text)
                user_feedback = input("Does this answer seem correct to you? (y/n) \n>>> ").strip().lower()

                if user_feedback in ("", "y", "yes"):
                    return output_text
                elif user_feedback in ("n", "no"):
                    self.banned_replies_by_the_user.append(output_text)
            else:
                if show_total_time_of_generating_when_ends is True:
                    timer_end = time.perf_counter()
                    print(f"[TIMER] Response generated successfully. The generation process took {timer_end - timer_start:.3f} seconds.")

                return output_text

        if generated_responses_pool:
            if self.banned_replies_by_the_user:
                scored_responses = []
                for resp in generated_responses_pool:
                    sims = [
                        difflib.SequenceMatcher(None, resp, banned).ratio()
                        for banned in self.banned_replies_by_the_user
                    ]
                    max_score = max(sims) if sims else 0.0
                    scored_responses.append((resp, max_score))

                best_response = min(scored_responses, key=lambda x: x[1])[0]
                return best_response
            else:
                return generated_responses_pool[-1]

        return ""

    def reply_with_audio(self, 
                        prompt: str, 
                        max_new_tokens: int = 150, 
                        temperature: float = 0.8, 
                        auto_write_prompt_on_default_QA_formating: bool = True, 
                        censored_words: dict = {},
                        feedback_mode: bool = False,
                        max_allowed_similarity_procent_with_banned_replies: float = 0.8,
                        max_attempts_to_regenerate_in_feedback_mode: int = 3,
                        show_total_time_of_generating_when_ends: bool = False,
                        translate_mode = False,
                        prompt_language = "en",
                        translate_input_in = "en",
                        translate_output_in = "es",
                        top_k: int = None,
                        top_p: float = 0.9,
                        auto_fallback_if_token: bool = True,
                        
                        audio_engine="gTTS", audio_language='en', elevenlabs_voice_id="21m00Tcm4TlvDq8ikWAM", elevenlabs_api_key="", elevenlabs_model_id="eleven_multilingual_v2"
                        ):
        """
        Generates a text reply and converts it to speech using external audio synthesis engines.
        
        Args:
            prompt (str): The input prompt for the chatbot.
            audio_engine (str, optional): TTS engine name. Defaults to "gTTS".
            audio_language (str, optional): Language code for audio. Defaults to 'en'.
            elevenlabs_voice_id (str, optional): Voice ID for ElevenLabs.
            elevenlabs_api_key (str, optional): API key for ElevenLabs.
            elevenlabs_model_id (str, optional): Model ID for ElevenLabs.
            (Plus all parameters accepted by reply_at).
        
        Returns:
            str: The generated text response that was spoken.
        """

        from pyrospeak import speak

        text = self.reply_at(
            prompt=prompt, 
            max_new_tokens=max_new_tokens, 
            temperature=temperature, 
            auto_write_prompt_on_default_QA_formating=auto_write_prompt_on_default_QA_formating, 
            censored_words=censored_words,
            feedback_mode=feedback_mode,
            max_allowed_similarity_procent_with_banned_replies=max_allowed_similarity_procent_with_banned_replies,
            max_attempts_to_regenerate_in_feedback_mode=max_attempts_to_regenerate_in_feedback_mode,
            show_total_time_of_generating_when_ends=show_total_time_of_generating_when_ends,
            translate_mode=translate_mode,
            prompt_language=prompt_language,
            translate_input_in=translate_input_in,
            translate_output_in=translate_output_in,
            top_k=top_k,
            top_p=top_p,
            auto_fallback_if_token=auto_fallback_if_token
        )

        speak(text_to_procces=text, engine=audio_engine, language=audio_language, elevenlabs_voice_id=elevenlabs_voice_id, elevenlabs_api_key=elevenlabs_api_key, elevenlabs_model_id=elevenlabs_model_id)

        return text

    def show_number_of_parameters(self, with_print: bool=True):
        """
        Calculates and prints or returns the total number of parameters in the LLM model.
        If the model hasn't been built/trained yet, builds a temporary model with current
        architecture settings to estimate the parameter count without requiring `trainer.start()`.

        (Calling the `trainer.start()` function remains important, because after training, 
        the number of parameters changes due to modifications to the existing vocabulary—with the total number of parameters generally increasing.)

        Args:
            with_print (bool, optional): Whether to print to console. Defaults to True.

        Returns:
            int or str: Parameter count if with_print is False, else string.
        """
        if hasattr(self, "LLMModel") and self.LLMModel is not None:
            model = self.LLMModel
        else:
            model = self._build_llm_model_class()(
                vocab_size=self.vocabulary_size,
                d_model=self.d_model,
                num_heads=self.num_heads,
                num_layers=self.num_layers,
                max_len=self.max_len,
                dropout=self.dropout,
            )

        num_parameters = sum(p.numel() for p in model.parameters())
        if with_print:
            print(num_parameters)
        else:
            return num_parameters
        

    def show_current_training_text(self, with_print: bool=True):
        """
        Prints or returns the current raw training text corpus.

        Args:
            with_print (bool, optional): Whether to print to console. Defaults to True.

        Returns:
            str: Training text corpus if with_print is False.
        """
        if with_print:
            print(self.training_text)
        else:
            return self.training_text

    def reset(self):
        """
        Resets the RealChatbot architecture, weights, vocabulary, and training history to default states.
        """
        self.chatbot_name = "Chatbot"
        self.chatbot_description = "This chatbot does not yet have a description."
        self.block_size = 64
        self.created_on = datetime.now().strftime("%Y/%m/%d")
                
        self.d_model = 32
        self.num_heads = 2
        self.num_layers = 2
        self.max_len = 512
        self.dropout = 0.1

        self.SPECIAL_TOKENS = (
            "<example_type=Q&A>",
            "<END_QA>",
            "<example_type=RAW>",
            "<END_RAW>"
        )
        self.banned_replies_by_the_user = []
        
        self.vocabulary = set()
        self.vocabulary_size = max(1, len(self.vocabulary))
        self.char_to_index = {char: index for index, char in enumerate(self.vocabulary)}
        self.index_to_char = {index: char for index, char in enumerate(self.vocabulary)}
        
        self.qa_pairs  = [] 
        self.raw_texts = []
        self.training_text = ""
        self.tokenizer_type = "char-level"
        self.final_loss = 0
        self.total_trained_epochs = 0
        self.last_used_datetime = datetime.now().strftime("%Y/%m/%d")

        self.LLMModel = self._build_llm_model_class()(
                        vocab_size=self.vocabulary_size,
                        d_model=self.d_model,
                        num_heads=self.num_heads,
                        num_layers=self.num_layers,
                        max_len=self.max_len,
                        dropout=self.dropout,
                    )

        for module in self.LLMModel.modules():
            if hasattr(module, "reset_parameters"):
                module.reset_parameters()

    def show_basic_specs(self):
        """
        Displays comprehensive specifications, architecture details, training status, and dataset metrics in the console.
        """
        new_text = ""
        temp_training_text_detected = self.training_text

        if len(self.qa_pairs) >= 1:
            new_text = " ".join(f"<example_type=Q&A>\nQ: {p['q']}\nA: {p['a']}\n<END_QA>\n" for p in self.qa_pairs)

        if len(self.raw_texts) >= 1:
            new_text = " " + " ".join(f"<example_type=RAW>\n{p}\n<END_RAW>" for p in self.raw_texts)
        
            if new_text:
                if temp_training_text_detected:
                    temp_training_text_detected += "\n" + new_text
                else:
                    temp_training_text_detected = new_text

        total_words_detected = len(temp_training_text_detected.split())
        total_chars_detected = len(temp_training_text_detected)

        print("\nIDENTITY:")
        print(f"chatbot name:        {self.chatbot_name}")
        print(f"chatbot description: {self.chatbot_description}")
        print(f"created on:          {self.created_on}")
        print(f"last used:           {self.last_used_datetime}")

        print("\nARHITECTURE:")
        print(f"d_model:        {self.d_model}")
        print(f"num_heads:      {self.num_heads}")
        print(f"num_layers:     {self.num_layers}")
        print(f"max_len:        {self.max_len}")
        print(f"block_size:     {self.block_size}")
        print(f"dropout:        {self.dropout}")
        print(f"tokenizer_type: {self.tokenizer_type}")
        print(f"parameters:     {self.show_number_of_parameters(with_print=False)}")

        print("\nTRAINING PROCESS:")
        print(f"training status:      {'TRAINED' if self.total_trained_epochs > 0 else 'UNTRAINED'}")
        print(f"final loss:           {self.final_loss}")
        print(f"total epochs trained: {self.total_trained_epochs}")

        print("\nTRAINING EXAMPLES INFO:")
        print(f"total different tokens (understood by the chatbot): {len(self.vocabulary)}")
        print(f"total Q&A examples (loaded this session):           {len(self.qa_pairs)}")
        print(f"total chars (learned):                              {len(self.training_text)}")
        print(f"total words (learned):                              {len(self.training_text.split())}")
        print(f"total chars (learned + loaded):                     {total_chars_detected}")
        print(f"total words (learned + loaded):                     {total_words_detected}")
        try:
            print(f"average chars per word (learned):                   {len(self.training_text) / len(self.training_text.split()):.2f}")
        except ZeroDivisionError:
            print(f"average chars per word (learned):                   0")

        try:
            print(f"average chars per word (learned + loaded):          {len(temp_training_text_detected) / len(temp_training_text_detected.split()):.2f}")
        except ZeroDivisionError:
            print(f"average chars per word (learned + loaded):          0")

        print(f"total different chars (learned):                    {len(set(self.training_text))}")
        print(f"total different words (learned):                    {len(set(self.training_text.split()))}")
        print(f"total different chars (learned + loaded):           {len(set(temp_training_text_detected))}")
        print(f"total different words (learned + loaded):           {len(set(temp_training_text_detected.split()))}")
        print("\n")

    class Storage:
        def __init__(self, parent):
            """
            Initializes Storage with a reference to the parent RealChatbot.

            Args:
                parent (RealChatbot): The parent transformer chatbot instance.
            """
            self.parent = parent

        def save_on_file(self, file_name: str="my_chatbot", file_location: str=""):
            """
            Saves model weights, vocabulary mappings, and configuration to a PyTorch checkpoint file.

            Args:
                file_name (str, optional): Name of the checkpoint file. Defaults to "my_chatbot".
                file_location (str, optional): Directory folder path. Defaults to "".
            """
            import os
            file_name = f"{file_name}.pt"
            file_path = os.path.join(file_location, file_name) if file_location else file_name

            self.parent.torch.save(
                {
                    "model": self.parent.LLMModel.state_dict() if self.parent.LLMModel is not None else None,
                    "chatbot_name": self.parent.chatbot_name,
                    "chatbot_description": self.parent.chatbot_description,
                    "char_to_index": self.parent.char_to_index,
                    "index_to_char": self.parent.index_to_char,
                    "vocabulary": list(self.parent.vocabulary),
                    "vocab_size": self.parent.vocabulary_size,
                    "d_model": self.parent.d_model,
                    "num_heads": self.parent.num_heads,
                    "num_layers": self.parent.num_layers,
                    "max_len": self.parent.max_len,
                    "dropout": self.parent.dropout,
                    "created_on": self.parent.created_on,
                    "created_on_version": self.parent.created_on_version,
                    "total_trained_epochs": self.parent.total_trained_epochs,
                    "final_loss": self.parent.final_loss,
                    "last_used_datetime": self.parent.last_used_datetime,
                    "tokenizer_type": self.parent.tokenizer_type,
                    "qa_pairs": self.parent.qa_pairs,
                    "raw_texts": self.parent.raw_texts,
                    "training_text": self.parent.training_text,
                }, file_path
            )

        def load_from_file(self, file_name: str="my_chatbot", file_location: str=""):
            """
            Loads model weights, vocabulary, and training state from a PyTorch checkpoint file.

            Args:
                file_name (str, optional): Name of the checkpoint file. Defaults to "my_chatbot".
                file_location (str, optional): Directory folder path. Defaults to "".

            Raises:
                FileNotFoundError: If the checkpoint file is not found.
            """
            import os
            file_name = f"{file_name}.pt"
            file_path = os.path.join(file_location, file_name) if file_location else file_name

            if not os.path.exists(file_path):
                raise FileNotFoundError(f"The file '{file_path}' not found. Check the path!")

            device = getattr(self.parent, 'device', 'cuda' if self.parent.torch.cuda.is_available() else 'cpu')
            ckpt = self.parent.torch.load(file_path, map_location=device, weights_only=False)

            self.parent.char_to_index        = ckpt.get("char_to_index", self.parent.char_to_index)
            self.parent.index_to_char        = ckpt.get("index_to_char", self.parent.index_to_char)
            self.parent.chatbot_name         = ckpt.get("chatbot_name", self.parent.chatbot_name)
            self.parent.chatbot_description  = ckpt.get("chatbot_description", self.parent.chatbot_description)
            self.parent.vocabulary           = set(ckpt.get("vocabulary", self.parent.vocabulary))
            self.parent.vocabulary_size      = ckpt.get("vocab_size", self.parent.vocabulary_size)
            self.parent.d_model              = ckpt.get("d_model", self.parent.d_model)
            self.parent.num_heads            = ckpt.get("num_heads", self.parent.num_heads)
            self.parent.num_layers           = ckpt.get("num_layers", self.parent.num_layers)
            self.parent.max_len              = ckpt.get("max_len", self.parent.max_len)
            self.parent.dropout              = ckpt.get("dropout", self.parent.dropout)
            self.parent.created_on           = ckpt.get("created_on", getattr(self.parent, "created_on", datetime.now().strftime("%Y/%m/%d")))
            self.parent.created_on_version   = ckpt.get("created_on_version", getattr(self.parent, "created_on_version", __version__))
            self.parent.final_loss           = ckpt.get("final_loss", getattr(self.parent, "final_loss", 0))
            self.parent.total_trained_epochs = ckpt.get("total_trained_epochs", getattr(self.parent, "total_trained_epochs", 0))
            self.parent.last_used_datetime   = ckpt.get("last_used_datetime", getattr(self.parent, "last_used_datetime", datetime.now().strftime("%Y/%m/%d")))
            self.parent.tokenizer_type       = ckpt.get("tokenizer_type", getattr(self.parent, "tokenizer_type", datetime.now().strftime("%Y/%m/%d")))
            
            self.parent.qa_pairs             = ckpt.get("qa_pairs", [])
            self.parent.raw_texts            = ckpt.get("raw_texts", [])
            self.parent.training_text        = ckpt.get("training_text", "")
            self.parent.vocabulary_size      = len(self.parent.char_to_index)

            self.parent.LLMModel = self.parent._build_llm_model_class()(
                vocab_size=self.parent.vocabulary_size,
                d_model=self.parent.d_model,
                num_heads=self.parent.num_heads,
                num_layers=self.parent.num_layers,
                max_len=self.parent.max_len,
                dropout=self.parent.dropout,
            )
            if ckpt["model"] is not None:
                self.parent.LLMModel.load_state_dict(ckpt["model"])

            self.parent.LLMModel.to(device)

    class Train:
        def __init__(self, parent):
            """
            Initializes Train helper with a reference to the parent RealChatbot.

            Args:
                parent (RealChatbot): The parent transformer chatbot instance.
            """
            self.parent = parent

        def add_data(self, training_input_example, training_output_example: str=" ", example_type="qa", **kwargs):
            """
            Adds a Q&A pair or a raw text as a training example.

            Args:
                training_input_example (str): Question or input text.
                training_output_example (str, optional): Answer or output text.
                example_type (str, optional): Specify the type of training example. "qa" or "raw" is accepted. Defaults to "qa".
            """
            if example_type.lower() in ("qa", "question-answer", "qa-example", "qa example", "q&a"):
                qa_example = {"q": training_input_example, "a": training_output_example}
                self.parent.qa_pairs.append(qa_example)
            elif example_type.lower() in ("raw", "raw-text", "raw text", "brute", "brute-text", "brute text"):
                self.parent.raw_texts.append(training_input_example)

        def create_personalized_dataset(self, dataset_text_content: str=""):
            """
            Sets a custom raw text string as the training dataset corpus.

            Args:
                dataset_text_content (str, optional): Raw training text. Defaults to "".
            """
            self.parent.training_text = dataset_text_content

        def start(
            self, 
            epochs: int=10, 
            show_loss_every_x_epochs: int=1, 
            show_loss_process: bool=True, 
            use_gpu_if_is_available: bool=True, 
            learn_rate: float=1e-3, 
            min_learn_rate: float=1e-5, 
            batch_size: int=32, 
            ask_to_stop_every_x_epochs: int=0, 
            auto_checkpoint_every_x_epochs: int=0, 
            checkpoint_file_name: str="my_chatbot_checkpoint", 
            checkpoint_file_location: str="",
            fine_tune_only_new_data: bool=True,
            freeze_base_layers: bool=None,
            show_suplimentary_info_in_console: bool=False,
            show_total_time_of_training_when_ends: bool=False,
            weight_decay: float=0.0,
            optimizer_type: str="adamw",
            show_graph_loss: bool=True,
            show_eval_loss: bool=False,
            eval_split: float=0.9
        ):
            """
            Executes the training loop, updating vocabulary, building tensors, optimizing weights, and applying learning rate decay.

            Args:
                epochs (int, optional): Number of training epochs. Defaults to 10.
                show_loss_every_x_epochs (int, optional): Frequency of printing training loss. Defaults to 1.
                show_loss_process (bool, optional): Whether to display loss progress. Defaults to True.
                use_gpu_if_is_available (bool, optional): Whether to utilize CUDA GPU if available. Defaults to True.
                learn_rate (float, optional): Initial learning rate. Defaults to 1e-3.
                min_learn_rate (float, optional): Minimum learning rate for scheduler. Defaults to 1e-5.
                batch_size (int, optional): Training batch size. Defaults to 32.
                ask_to_stop_every_x_epochs (int, optional): Prompt user to continue training periodically. Defaults to 0.
                auto_checkpoint_every_x_epochs (int, optional): Auto-save checkpoint frequency. Defaults to 0.
                checkpoint_file_name (str, optional): Checkpoint filename. Defaults to "my_chatbot_checkpoint".
                checkpoint_file_location (str, optional): Checkpoint directory location. Defaults to "".
                fine_tune_only_new_data (bool, optional): Speed optimization to train only on new data. Defaults to True.
                freeze_base_layers (bool, optional): Whether to freeze transformer base layers during fine-tuning. Defaults to None.
                show_suplimentary_info_in_console (bool, optional): Print supplementary info logs. Defaults to False.
                show_total_time_of_training_when_ends (bool, optional): Shows total training time in seconds. Defaults to False.
                weight_decay (float, optional): Weight decay coefficient. Defaults to 0.0.
                optimizer_type (str, optional): Optimizer type ('adamw', 'adam', 'radam' or 'adafactor'). Defaults to "adamw".
                show_graph_loss (bool, optional): Display a graph of the loss process at the end of the training.
                show_eval_loss (bool, optional): Whether to display validation loss progress. `show_loss_process` needs to be True to work. Defaults to False.
                eval_split (float, optional): The percentage of the training data used to calculate the validation loss. Defaults to 0.9
            """
            is_pretrained = hasattr(self.parent, 'LLMModel') and self.parent.LLMModel is not None and len(self.parent.char_to_index) > 0
            
            new_text = ""
            if len(self.parent.qa_pairs) >= 1:
                new_text = " ".join(f"<example_type=Q&A>\nQ: {p['q']}\nA: {p['a']}\n<END_QA>\n" for p in self.parent.qa_pairs)

            if len(self.parent.raw_texts) >= 1 and len(self.parent.qa_pairs) == 0:
                new_text = " ".join(f"<example_type=RAW>\n{p}\n<END_RAW>\n" for p in self.parent.raw_texts)
            elif len(self.parent.raw_texts) >= 1:
                new_text += " " + " ".join(f"<example_type=RAW>\n{p}\n<END_RAW>\n" for p in self.parent.raw_texts)

            if new_text:
                if self.parent.training_text:
                    self.parent.training_text += "\n" + new_text
                else:
                    self.parent.training_text = new_text
                self.parent.qa_pairs = []  
                self.parent.raw_texts = []

            if freeze_base_layers is None:
                if not is_pretrained:
                    freeze_base_layers = False
                else:
                    total_len = len(self.parent.training_text)
                    new_len = len(new_text)
                    ratio = new_len / max(1, total_len)
                    freeze_base_layers = ratio < 0.3

            if show_suplimentary_info_in_console == True:
                print(f"INFO: Auto-selected freeze_base_layers = {freeze_base_layers}")

            all_tokens = self.parent._tokenize(self.parent.training_text)
            new_vocab = sorted(list(set(all_tokens)))

            if set(new_vocab) != self.parent.vocabulary or not is_pretrained:
                self.parent.vocabulary = new_vocab
                self.parent.vocabulary_size = len(self.parent.vocabulary)
                self.parent.char_to_index = {token: index for index, token in enumerate(self.parent.vocabulary)}
                self.parent.index_to_char = {index: token for index, token in enumerate(self.parent.vocabulary)}

                old_model = getattr(self.parent, 'LLMModel', None)
                self.parent.LLMModel = self.parent._build_llm_model_class()(
                    vocab_size=self.parent.vocabulary_size,
                    d_model=self.parent.d_model,
                    num_heads=self.parent.num_heads,
                    num_layers=self.parent.num_layers,
                    max_len=self.parent.max_len,
                    dropout=self.parent.dropout,
                )

                if old_model is not None:
                    with self.parent.torch.no_grad():
                        old_vocab_size = old_model.embedding.weight.shape[0]
                        self.parent.LLMModel.embedding.weight[:old_vocab_size] = old_model.embedding.weight
                        self.parent.LLMModel.lm_head.weight[:old_vocab_size] = old_model.lm_head.weight
                        self.parent.LLMModel.blocks.load_state_dict(old_model.blocks.state_dict())

            if is_pretrained and new_text and fine_tune_only_new_data:
                tokens_for_training = self.parent._tokenize(new_text)
            else:
                tokens_for_training = all_tokens

            training_tensor_data = self.parent.torch.tensor(
                [self.parent.char_to_index[t] for t in tokens_for_training], 
                dtype=self.parent.torch.long
            )

            try:
                train_x = self.parent.torch.stack([training_tensor_data[i:i+self.parent.block_size] for i in range(len(training_tensor_data)-self.parent.block_size)])
                train_y = self.parent.torch.stack([training_tensor_data[i+1:i+self.parent.block_size+1] for i in range(len(training_tensor_data)-self.parent.block_size)])
            except Exception as e:
                if len(training_tensor_data) <= self.parent.block_size:
                    raise ValueError("Your training dataset is too small. Try adding more training examples.")
                else:
                    raise Exception(f"ERROR: An unexpected error occurred. INFO: {e}")

            if use_gpu_if_is_available:
                train_x, train_y = train_x.to(self.parent.device), train_y.to(self.parent.device)
                self.parent.LLMModel = self.parent.LLMModel.to(self.parent.device)

            if is_pretrained and freeze_base_layers:
                for param in self.parent.LLMModel.parameters():
                    param.requires_grad = False
                for param in self.parent.LLMModel.lm_head.parameters():
                    param.requires_grad = True
                for param in self.parent.LLMModel.embedding.parameters():
                    param.requires_grad = True
                optimizer_params = filter(lambda p: p.requires_grad, self.parent.LLMModel.parameters())
            else:
                for param in self.parent.LLMModel.parameters():
                    param.requires_grad = True
                optimizer_params = self.parent.LLMModel.parameters()

            val_x = val_y = None
            if show_eval_loss and len(train_x) > 10:
                split = int(len(train_x) * eval_split)
                val_x, val_y = train_x[split:], train_y[split:]
                train_x, train_y = train_x[:split], train_y[:split]

            if optimizer_type.lower() == "adamw":
                optimizer = self.parent.torch.optim.AdamW(optimizer_params, lr=learn_rate, weight_decay=weight_decay)
            elif optimizer_type.lower() == "adam":
                optimizer = self.parent.torch.optim.Adam(optimizer_params, lr=learn_rate, weight_decay=weight_decay)
            elif optimizer_type.lower() == "radam":
                optimizer = self.parent.torch.optim.RAdam(optimizer_params, lr=learn_rate, weight_decay=weight_decay)
            elif optimizer_type.lower() == "adafactor":
                optimizer = self.parent.torch.optim.Adafactor(optimizer_params, lr=learn_rate, weight_decay=weight_decay)
                
            scheduler = self.parent.torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs, eta_min=min_learn_rate)
            timer_start = time.perf_counter()

            epochs_list = []
            training_losses_list = []
            eval_losses_list = []

            for step in range(epochs):
                self.parent.LLMModel.train()

                total_loss = 0
                num_batches = 0
                indices = self.parent.torch.randperm(len(train_x))
                
                for i in range(0, len(train_x), batch_size):
                    batch_idx = indices[i : i + batch_size]
                    batch_x = train_x[batch_idx]
                    batch_y = train_y[batch_idx]
                    
                    logits = self.parent.LLMModel(batch_x)
                    loss   = self.parent.F.cross_entropy(logits.view(-1, self.parent.vocabulary_size), batch_y.view(-1))
                    
                    optimizer.zero_grad()
                    loss.backward()
                    optimizer.step()
                    
                    total_loss += loss.item()
                    num_batches += 1

                avg_loss = total_loss / num_batches if num_batches > 0 else 0
                self.parent.final_loss = avg_loss

                epochs_list.append(step + 1)
                training_losses_list.append(self.parent.final_loss)

                scheduler.step()
                self.parent.total_trained_epochs += 1

                # Eval part
                eval_msg = ""
                if show_eval_loss and val_x is not None:
                    self.parent.LLMModel.eval()
                    with self.parent.torch.no_grad():
                        v_logits = self.parent.LLMModel(val_x[:batch_size])
                        val_loss = self.parent.F.cross_entropy(
                            v_logits.view(-1, self.parent.vocabulary_size),
                            val_y[:batch_size].view(-1),
                        ).item()
                    eval_msg = f" | Validation Loss: {val_loss:.4f}"
                    eval_losses_list.append(float(f"{val_loss:.4f}"))

                if show_loss_process and step % show_loss_every_x_epochs == 0:
                    print(f"[TRAINING...] Step {step + 1} | Training Loss: {avg_loss:.4f}{eval_msg}")

                if ask_to_stop_every_x_epochs > 0 and step % ask_to_stop_every_x_epochs == 0:
                    user_answer = input("Do you want to continue training the chatbot? (y/n): ")
                    if user_answer.lower() in ("n", "no", "nope"):
                        break

                if auto_checkpoint_every_x_epochs > 0 and step % auto_checkpoint_every_x_epochs == 0:
                    self.parent.storage.save_on_file(checkpoint_file_name, checkpoint_file_location)

            timer_end = time.perf_counter()
            if show_total_time_of_training_when_ends == True:
                total_training_seconds = timer_end - timer_start
                print(f"[TIMER] Training completed successfully. The training process took {total_training_seconds:.3f} seconds.")

            if show_graph_loss == True:
                import matplotlib.pyplot as plt

                plt.plot(epochs_list, training_losses_list, color="red", label="Training Loss")
                if eval_losses_list:
                    plt.plot(epochs_list[:len(eval_losses_list)], eval_losses_list, color="blue", linestyle="--", label="Validation Loss")

                plt.title("Loss Progress")
                plt.xlabel("epochs")
                plt.ylabel("loss")
                plt.legend()
                plt.xticks(epochs_list)
                plt.grid(True)
                plt.show()

    class Utils:
        def __init__(self, parent):
            """
            Initializes Storage with a reference to the parent RealChatbot.
            
            Args:
                parent (RealChatbot): The parent transformer chatbot instance.
            """
            self.parent = parent

        def translate(
            self,
            for_translate: Union[str, Iterable[int]],
            input_type: str = "text",
            sep: str = " ",
            with_print: bool = True,
            unescape_input: bool = True,
        ):
            """
            Translates normal text into tokens, and vice versa, depending on its vocabulary.

            Args:
                for_translate (str | Iterable[int]): Input text or token sequence to translate.
                input_type (str, optional): Input format ("text" or "token"). Defaults to "text".
                sep (str, optional): Separator used when tokens are passed as a string.
                with_print (bool, optional): Whether to print to console. Defaults to True.
                unescape_input (bool, optional): Whether to convert literal escape sequences
                    (\\r\\n, \\n, \\t) into control characters for text input. Defaults to True.

            Returns:
                list: Translated token IDs or characters if `with_print=False`.
            """
            mode = input_type.lower()

            if mode in ("text", "texts", "string", "strings"):
                if not isinstance(for_translate, str):
                    raise TypeError("Expected str for text input.")

                text = for_translate
                if unescape_input:
                    text = (
                        text.replace("\\r\\n", "\n")
                        .replace("\\n", "\n")
                        .replace("\\t", "\t")
                    )

                try:
                    tokens = [self.parent.char_to_index[ch] for ch in text]
                except KeyError as exc:
                    print(f"[TRANSLATOR] ERROR: Missing character in vocabulary: {exc}")
                    return

                if with_print:
                    print(tokens)
                    return
                return tokens

            if mode in ("token", "tokens", "number", "numbers", "integer", "integers"):
                if isinstance(for_translate, str):
                    cleaned = for_translate.strip().strip("[]")
                    if not cleaned:
                        tokens = []
                    elif sep == " " and "," in cleaned:
                        try:
                            tokens = [int(part.strip()) for part in cleaned.split(",") if part.strip()]
                        except ValueError:
                            print(f"[TRANSLATOR] ERROR: Only integers are required here, with the exception of separators such as ',' and '{sep}'")
                            return
                    else:
                        try:
                            tokens = [int(part.strip()) for part in cleaned.split(sep) if part.strip()]
                        except ValueError:
                            print(f"[TRANSLATOR] ERROR: Only integers are required here, with the exception of separators such as ',' and '{sep}'")
                            return
                else:
                    tokens = [int(tok) for tok in for_translate]

                try:
                    decoded = "".join(self.parent.index_to_char[tok] for tok in tokens)
                except KeyError as exc:
                    print(f"[TRANSLATOR] ERROR: Unknown token ID in vocabulary: {exc}")
                    return

                if with_print:
                    print(decoded)
                    return
                return decoded

            raise ValueError(f"Unsupported input_type: {input_type!r}")

        def search_in_vocabulary(self, item: str, with_print: bool=True):
            """
            Searches for a specific token (string) in the chatbot's vocabulary and returns its index.

            Args:
                item (str): The character, sub-word, or word (depending on how the vocabulary was tokenized) to be searched for, along with the index indicating its location within the vocabulary
                with_print (bool, optional): Whether to print to console. Defaults to True.

            Returns:
                int: The index of the item within the vocabulary. If your item does not exist in the vocabulary, a string will be returned.
            """

            if not item in self.parent.vocabulary:
                if with_print:
                    print(f"[SEARCHER] This string ('{item}') does not exist in the chatbot's vocabulary.")
                    return
                else:
                    return f"[SEARCHER] This string ('{item}') does not exist in the chatbot's vocabulary."
                
            for index, element in enumerate(self.parent.vocabulary):
                if element == item:
                    if with_print:
                        print(index)
                        return
                    else:
                        return index
                else:
                    continue


        def is_on_vocabulary(self, text: str, with_print: bool=True):
            """
            Check whether the chatbot can generate a specific combination of letters, spaces, and numbers, by verifying it against its current vocabulary.

            Args:
                text (str): The verifiable text can be generated by the chatbot in that specific format, without filters
                with_print (bool, optional): Whether to print to console. Defaults to True.

            Returns: 
                bool: The answer to the question "Can the chatbot generate this text in a direct manner?", `True` or `False`, if `with_print=False`
            """
            if not text:
                if with_print:
                    print(True)
                else:
                    return True

            # Parametrul `text` poate fi reatribuit local (ex.: normalizări), fără a afecta variabila din afară
            n = len(text)
            max_token_len = max((len(token) for token in self.parent.vocabulary), default=0)
            if max_token_len == 0:
                if with_print:
                    print(False)
                else:
                    return False

            # dp[i] = True dacă prefixul text[:i] se poate forma din `vocabulary`
            dp = [False] * (n + 1)
            dp[0] = True

            for i in range(1, n + 1):
                start = max(0, i - max_token_len)
                for j in range(start, i):
                    if dp[j] and text[j:i] in self.parent.vocabulary:
                        dp[i] = True
                        break

            if with_print:
                print(dp[n])
            else:
                return dp[n]

    class Datasets:
        def __init__(self, parent):
            """
            Initializes Datasets helper and language submodules.

            Args:
                parent (RealChatbot): The parent transformer chatbot instance.
            """
            self.parent = parent
            self.romanian = self.Romanian(self)
            self.english = self.English(self)

        def _load_dataset_module_with_selection(
            self,
            module,
            bot_instance,
            dataset_label: str,
            number_of_examples_to_select: int = None,
            selector_style: str = "random"
        ):
            collected = []  # elemente de forma (args, kwargs), compatibile cu Q&A, RAW și if_last_*

            def _add_data(*args, **kwargs):
                collected.append((args, kwargs))

            temp_bot = SimpleNamespace(trainer=SimpleNamespace(add_data=_add_data))
            module.load_dataset(temp_bot)

            if number_of_examples_to_select is not None:
                n = max(0, int(number_of_examples_to_select))
                style = (selector_style or "random").lower()

                if style == "first":
                    collected = collected[:n]
                elif style == "last":
                    collected = collected[-n:] if n > 0 else []
                elif style == "random":
                    collected = random.sample(collected, min(n, len(collected)))
                else:
                    raise ValueError(
                        f"Invalid selector_style: '{selector_style}'. Expected 'first', 'last', or 'random'."
                    )

            for args, kwargs in collected:
                bot_instance.trainer.add_data(*args, **kwargs)

            print(f"[DATASET LOADER] INFO: Dataset '{dataset_label}' loaded successfully.")

        class English:
            def __init__(self, parent):
                self.parent = parent

            def load_prepared_dataset(
                self,
                dataset_name: str,
                number_of_examples_to_select: int = None,
                selector_style: str = "random",
            ):
                """
                Loads a pre-prepared English dataset into the chatbot (e.g., low-end, mid-range, high-end).
                
                Args:
                    dataset_name (str): Identifier or name of the dataset to load.
                    number_of_examples_to_select (int, optional): Limit the number of examples to be selected from the respective dataset. Leave as `None` if you wish to load the complete dataset. Defaults to `None`
                    selector_style (str, optional): If you modify `number_of_examples_to_select`, these training examples will be selected in a specific way (valid options: `"random"`, `"first"`, or `"last"`). Defaults to `"random"`.
                """
                name = dataset_name.lower()
                bot = self.parent.parent

                if name in ("low", "low-end-dataset", "low-end", "low-dataset", "low dataset"):
                    try:
                        from .Datasets import Default_English_Dataset_LOW_END
                        self.parent._load_dataset_module_with_selection(
                            Default_English_Dataset_LOW_END,
                            bot,
                            "Default English Dataset: LOW-END",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'Default English Dataset: LOW-END' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'Default English Dataset: LOW-END' dataset: {e}")

                if name in ("mid", "mid-range-dataset", "mid-range", "mid-dataset", "mid dataset"):
                    try:
                        from .Datasets import Default_English_Dataset_MID_RANGE
                        self.parent._load_dataset_module_with_selection(
                            Default_English_Dataset_MID_RANGE,
                            bot,
                            "Default English Dataset: MID-RANGE",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'Default English Dataset: MID-RANGE' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'Default English Dataset: MID-RANGE' dataset: {e}")

                if name in ("high", "high-end-dataset", "high-end", "high-dataset", "high dataset"):
                    try:
                        from .Datasets import Default_English_Dataset_HIGH_END
                        self.parent._load_dataset_module_with_selection(
                            Default_English_Dataset_HIGH_END,
                            bot,
                            "Default English Dataset: HIGH-END",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'Default English Dataset: HIGH-END' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'Default English Dataset: HIGH-END' dataset: {e}")

        class Romanian:
            def __init__(self, parent):
                self.parent = parent

            def load_prepared_dataset(
                self,
                dataset_name: str,
                number_of_examples_to_select: int = None,
                selector_style: str = "random",
            ):
                """
                Loads a pre-prepared Romanian dataset into the chatbot (e.g., low-end, mid-range, high-end).

                Args:
                    dataset_name (str): Identifier or name of the dataset to load.
                    number_of_examples_to_select (int, optional): Limit the number of examples to be selected from the respective dataset. Leave as `None` if you wish to load the complete dataset. Defaults to `None`
                    selector_style (str, optional): If you modify `number_of_examples_to_select`, these training examples will be selected in a specific way (valid options: `"random"`, `"first"`, or `"last"`). Defaults to `"random"`.
                """
                name = dataset_name.lower()
                bot = self.parent.parent

                if name in ["low", "low end", "low-end", "low-dataset", "low dataset"]:
                    try:
                        from .Datasets import Default_Romanian_Dataset_LOW_END
                        self.parent._load_dataset_module_with_selection(
                            Default_Romanian_Dataset_LOW_END,
                            bot,
                            "Default Romanian Dataset: LOW-END",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'Default Romanian Dataset: LOW-END' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'Default Romanian Dataset: LOW-END' dataset: {e}")

                if name in ["mid", "mid-range", "mid range", "mid-dataset", "mid dataset"]:
                    try:
                        from .Datasets import Default_Romanian_Dataset_MID_RANGE
                        self.parent._load_dataset_module_with_selection(
                            Default_Romanian_Dataset_MID_RANGE,
                            bot,
                            "Default Romanian Dataset: MID-RANGE",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'Default Romanian Dataset: MID-RANGE' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'Default Romanian Dataset: MID-RANGE' dataset: {e}")

                if name in ("high", "high-end", "high end", "high-dataset", "high dataset"):
                    try:
                        from .Datasets import Default_Romanian_Dataset_HIGH_END
                        self.parent._load_dataset_module_with_selection(
                            Default_Romanian_Dataset_HIGH_END,
                            bot,
                            "Default Romanian Dataset: HIGH-END",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'Default Romanian Dataset: HIGH-END' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'Default Romanian Dataset: HIGH-END' dataset: {e}")

                if name in ("high quality very low quantity", "high-quality-very-low-quantity", "high quality 1", "high-quality-1"):
                    try:
                        from .Datasets import High_Quality_Very_Low_Quantity_Romanian_Dataset
                        self.parent._load_dataset_module_with_selection(
                            High_Quality_Very_Low_Quantity_Romanian_Dataset,
                            bot,
                            "High Quality, Very Low Quantity Romanian Dataset",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'High Quality, Very Low Quantity Romanian Dataset' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'High Quality, Very Low Quantity Romanian Dataset' dataset: {e}")

                if name in ("high quality low quantity", "high-quality-low-quantity", "high quality 2", "high-quality-2"):
                    try:
                        from .Datasets import High_Quality_Low_Quantity_Romanian_Dataset
                        self.parent._load_dataset_module_with_selection(
                            High_Quality_Low_Quantity_Romanian_Dataset,
                            bot,
                            "High Quality, Low Quantity Romanian Dataset",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'High Quality, Low Quantity Romanian Dataset' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'High Quality, Low Quantity Romanian Dataset' dataset: {e}")

                if name in ("high-quality-mid-quantity", "high-quality-3"):
                    try:
                        from .Datasets import High_Quality_Mid_Quantity_Romanian_Dataset
                        self.parent._load_dataset_module_with_selection(
                            High_Quality_Mid_Quantity_Romanian_Dataset,
                            bot,
                            "High Quality, Mid Quantity Romanian Dataset",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'High Quality, Mid Quantity Romanian Dataset' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'High Quality, Mid Quantity Romanian Dataset' dataset: {e}")

                if name in ("high-quality-high-quantity", "high-quality-4"):
                    try:
                        from .Datasets import High_Quality_High_Quantity_Romanian_Dataset
                        self.parent._load_dataset_module_with_selection(
                            High_Quality_High_Quantity_Romanian_Dataset,
                            bot,
                            "High Quality, High Quantity Romanian Dataset",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'High Quality, High Quantity Romanian Dataset' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'High Quality, High Quantity Romanian Dataset' dataset: {e}")

                if name in ("high-quality-very-high-quantity", "high-quality-5"):
                    try:
                        from .Datasets import High_Quality_Very_High_Quantity_Romanian_Dataset
                        self.parent._load_dataset_module_with_selection(
                            High_Quality_Very_High_Quantity_Romanian_Dataset,
                            bot,
                            "High Quality, Very High Quantity Romanian Dataset",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'High Quality, Very High Quantity Romanian Dataset' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'High Quality, Very High Quantity Romanian Dataset' dataset: {e}")

                if name in ("teacher", "pyromusa ai tutorial", "pyromusa ai teacher", "pyromusa-ai-teacher", "pyromusa-ai-tutorial"):
                    try:
                        from .Datasets import Teacher_for_PyRomusa_AI
                        self.parent._load_dataset_module_with_selection(
                            Teacher_for_PyRomusa_AI,
                            bot,
                            "Teacher for PyRomusa AI",
                            number_of_examples_to_select=number_of_examples_to_select,
                            selector_style=selector_style
                        )
                    except ImportError as e:
                        print(f"[DATASET LOADER] MINOR ERROR: Could not import dataset 'Teacher for PyRomusa AI' module. Reason: {e}")
                    except Exception as e:
                        print(f"[DATASET LOADER] ERROR: An error occurred while loading 'Teacher for PyRomusa AI' dataset: {e}")