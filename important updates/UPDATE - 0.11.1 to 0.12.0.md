# ❗BIG UPDATE: v0.11.1 -> v0.12.0❗

## What's new?

### 1. Added Validation Loss on `RealChatbot()`

#### 1.1. *What is this?*

Another accessible type of loss—yet another metric for gauging a chatbot's performance. Validation loss is the loss calculated on random examples from the training dataset, while the model is not in training mode. Unlike training loss, it is particularly useful because it provides a more precise indication of how your chatbot will perform when responding to prompts using the `bot.reply_at()` function.

#### 1.2. *How to show this validation loss (code example)?*

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot()

bot.prepared_datasets.english.load_prepared_dataset("high")

bot.trainer.start(
    show_eval_loss=True, # = show validation loss
    show_loss_process=True # Ensure also that this parameter is set to `True` so that the validation loss is displayed.
)

```

---

### 2. Upgrade to the prepared dataset 'Teacher for PyRomusa AI'

#### 2.1. *What is this?*

There's no point in adding too many details here, but you should know that **the vocabulary and number of examples for this prepared dataset (Teacher for PyRomusa AI)  have increased.** Now, theoretically, chatbots with this dataset can respond to more prompts.

#### 2.2. *How to use this prepared dataset (code example)?*

``` python
from pyromusa_ai import Chatbot

bot = Chatbot(chatbot_name="My Teacher") # Remember that 'chatbot_name' variable is optional to fill in, it does not influence the performance of the chatbot. This is just for personality.

# The most important line of code: Using the prepared dataset 'Teacher for PyRomusa AI' in Romanian.
bot.prepared_datasets.romanian.load_prepared_dataset(dataset_name="pyromusa-ai-teacher")

bot.trainer.start()

# 'Ce este PyRomusa AI?' (Romanian) = 'What is PyRomusa AI?' (English)
print(bot.reply_at("Ce este PyRomusa AI?"))

```

---

### 3. Loss Graphic Process on `RealChatbot()`

#### 3.1. *What is this?*

This is a graph showing the progression of both loss values over time—step by step—which is displayed immediately after training concludes. It is a useful feature if you wish to perform a visual analysis, rather than relying solely on numerical data.

#### 3.2. *Graph example*

![Graph Example](/images/chart_example.png)

#### 3.3. *How do you display a graph at the end of a training? (code example)*

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot()

bot.prepared_datasets.english.load_prepared_dataset("high")

bot.trainer.start(
    show_eval_loss=True, # optional, but useful if you want to see validation Loss on the graph
    show_graph_loss=True # show the graph when the training finishes
)

```

---

### 4. The version in which the chatbot was created with `RealChatbot()`, saved directly into `.pt` files

#### 4.1. *What is this?*

To get more details about your chatbot, you can now find out which version of `PyRomusa AI` was used to create a `.pt` file.

---

### 5. Numbers of parameters visible on `bot.show_basic_specs()`, `RealChatbot()` object

#### 5.1. *What is this?*

When you call the `bot.show_number_of_parameters()` function, you can see the number of parameters the chatbot has. This new piece of information indicates the chatbot's potential capability, as well as how computationally demanding it is to run.

#### 5.2. *Current output formatting (real example)*

```
IDENTITY:
chatbot name:        Chatbot
chatbot description: This chatbot does not yet have a description.
created on:          2026/12/24
last used:           2026/12/24

ARHITECTURE:
d_model:        32
num_heads:      2
num_layers:     2
max_len:        512
block_size:     64
dropout:        0.1
tokenizer_type: semiwords-level
parameters:     105600

TRAINING PROCESS:
training status:      TRAINED
final loss:           0.8109882787810607
total epochs trained: 10

TRAINING EXAMPLES INFO:
total different tokens (understood by the chatbot): 1000
total Q&A examples (loaded this session):           0
total chars (learned):                              41069
total words (learned):                              6304
total chars (learned + loaded):                     41069
total words (learned + loaded):                     6304
average chars per word (learned):                   6.51
average chars per word (learned + loaded):          6.51
total different chars (learned):                    79
total different words (learned):                    953
total different chars (learned + loaded):           79
total different words (learned + loaded):           953

```

---

### 6. More parameters to influence the generated response, `top_p` and `top_k` on `RealChatbot()`

#### 6.1. *What is this?*

Fairly well-known terms in chatbot development: `top_k` selects a specific number of potential tokens, while `top_p` filters the selected tokens based on a minimum probability threshold.

#### 6.2. *How to modify this parameters? (code example)*

``` python
from pyromusa_ai import RealChatbot 

bot = RealChatbot()

# We load a `my_chatbot.pt` file from the same folder where this script is located.
bot.storage.load_from_file()

print(bot.reply_at(
    prompt="Hello",
    top_k=10, # Only the top 10 tokens from the list can be selected.
    top_p=0.8 # Those with a probability of less than 80% are removed.
))

```

---

### 7. More datasets available for `Romanian High Quality ...`

#### 7.1. *What is this?*

More datasets, greater variety of training examples. Three new Romanian-language datasets have been added: `High Quality, Mid Quantity`, `High Quality, High Quantity`, and `High Quality, Very High Quantity`. You can find their specifications [in the repository's main README](https://github.com/Robertinoos13/PyRomusa-AI-Library#info-of-all-prepared-datasets-available).

#### 7.2. *How to load this datasets correctly (code example)*?

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot()

bot.prepared_datasets.romanian.load_prepared_dataset("high-quality-mid-quantity")
bot.prepared_datasets.romanian.load_prepared_dataset("high-quality-high-quantity")
bot.prepared_datasets.romanian.load_prepared_dataset("high-quality-very-high-quantity")

```

---

### 8. Translator option in `reply_at()` function

#### 8.1. *What is this?*

I consider this one of the most useful features added to `PyRomusa AI` in this version. It allows you to translate your prompt and/or the chatbot's output into the language of your choice. For example, if you are an English speaker but the chatbot only understands Romanian, you can adjust the parameters of the `bot.reply_at()` function to translate your prompt into the chatbot's language (Romanian), while having the chatbot's output automatically translated back into English (your language)—all 100% automatically. This translation capability offers the flexibility to train a chatbot in a language you don't know, while making it appear as though the chatbot speaks your own language, which facilitates easier and better communication between you.

#### 8.2. *Parameters available in relation to this system*

``` python
bot.reply_at(
    translate_mode=True,     # Activate the translate system
    prompt_language="en",    # Specify the language in which the prompt is written
    translate_input_in="ro", # Translate the prompt into the desired language (in this case, Romanian), so that the chatbot generates a response based on the translation.
    translate_output_in="en" # The response generated by the chatbot should be translated immediately before being displayed, so that the generated response is seen in English.
)

"""
If you don't know yet:
- en = English
- ro = Romanian
"""

```

---

### 9. Flexible training data selector when loading a prepared dataset

#### 9.1. *What is this?*

You can select only a portion of a prepared dataset—from the beginning, from the end, or randomly. It is an intelligent system to use if you only want to work with a specific number of examples.

#### 9.2. *Parameters available in relation to this system*

``` python
bot.prepared_datasets.romanian.load_prepared_dataset(
    dataset_name="high", # Make sure to load a specific, prepared dataset that contains more than 801 training examples.
    number_of_examples_to_select=800, # The number of examples I wish to select (in this case, 800).
    selector_style="random" # How should the training examples be selected from the chosen prepared dataset (other valid options: "first", "last")?
)

```

---

### 10. `__version__` on `__init__.py`

#### 10.1. *What is this?*

A useful variable added directly to `__init__.py` so you can check, straight from your Python code, which version of `PyRomusa AI` you are currently using. It is also used internally to record `created_on_version` whenever you create or save a chatbot.

#### 10.2. *How to check the current version (code example)*

``` python
import pyromusa_ai

print(pyromusa_ai.__version__)

```

---

### 11. New functions, `bot.utils.search_in_vocabulary_for()`, `bot.utils.is_on_vocabulary()` and `bot.utils.translate()`

#### 11.1. *What is this?*

A new branch—`utils`—has been introduced to group helpful functions that simplify working with your chatbot and inspecting its vocabulary. Both `RealChatbot()` and `Chatbot()` now include this branch with three functions:

* `search_in_vocabulary()` (noted as `search_in_vocabulary_for()` in the changelog): searches for a specific token in the chatbot's vocabulary and prints/returns its index (or a message if it doesn't exist).

* `is_on_vocabulary()`: checks whether the chatbot can directly generate a given text using only the tokens currently present in its vocabulary (`True` or `False`).

* `translate()`: translates normal text into token IDs, and vice versa (`input_type="text"` or `input_type="token"`).

#### 11.2. *How to use these functions (code example)*

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot()
bot.prepared_datasets.english.load_prepared_dataset("low")
bot.trainer.start()

# Search for a token in vocabulary
bot.utils.search_in_vocabulary("hello")

# Check if a text can be formed from the chatbot's vocabulary
bot.utils.is_on_vocabulary("Hello world")

# Translate text to tokens and tokens back to text
tokens = bot.utils.translate("hello", input_type="text", with_print=False)
bot.utils.translate(tokens, input_type="token")

```

---

### 12. Fallback messages if the prompt is directly a token from dataset structure

#### 12.1. *What is this?*

A small safety system has been implemented in `RealChatbot()`: if the `prompt` passed to `bot.reply_at()` contains one of the special dataset-structure tokens (such as `<example_type=Q&A>`, `<END_QA>`, `<example_type=RAW>`, or `<END_RAW>`), the chatbot automatically returns a friendly fallback message instead of exposing or reacting directly to internal tokens.

This system is enabled by default (`auto_fallback_if_token=True`), and you can check which tokens trigger it by running `print(bot.SPECIAL_TOKENS)`.

#### 12.2. *How to disable or keep it (code example)*

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot()
bot.storage.load_from_file()

print(bot.SPECIAL_TOKENS)

# Enabled by default; set to False if you want to disable this check
print(bot.reply_at(
    prompt="Hello <END_QA>",
    auto_fallback_if_token=True
))

```

---

### 13. Modified text structure when prints loss process while training

#### 13.1. *What is this?*

To make console output easier to read and immediately show that a message comes from the training loop, a `[TRAINING...]` prefix has been added and the label `Average Loss` has been updated to `Training Loss`. When validation loss is enabled, it appears right after on the same line (`| Validation Loss: ...`).

#### 13.2. *Before vs After*

Before:

```
Step 1 | Average Loss: 0.000
```

After:

```
[TRAINING...] Step 1 | Training Loss: 0.000
```

---

### 14. Update to the Romanian language datasets, 'High Quality, Very Low Quantity'/'High Quality, Low Quantity'

#### 14.1. *What is this?*

Just like with `Teacher for PyRomusa AI`, more training examples have been added to both **High Quality, Very Low Quantity** and **High Quality, Low Quantity** Romanian datasets. As a result, chatbots trained on these datasets can now respond to more prompts than in previous versions.

#### 14.2. *How to load these datasets (code example)*

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot()

bot.prepared_datasets.romanian.load_prepared_dataset("high-quality-very-low-quantity")
bot.prepared_datasets.romanian.load_prepared_dataset("high-quality-low-quantity")

```

---

### 15. Improved generating/training timer text

#### 15.1. *What is this?*

The output text of the optional training and response-generation timers has been slightly tweaked for improved clarity: the word `"training"` was added to the training completion message, and a period was added at the end of the generation message.

#### 15.2. *Current output formatting (real example)*

```
[TIMER] Training completed successfully. The training process took 12.345 seconds.
[TIMER] Response generated successfully. The generation process took 0.456 seconds.

```

---

### 16. `Chatbot()` and `RealChatbot()`, in two different files

#### 16.1. *What is this?*

To keep the codebase better organized, cleaner, and easier to follow or maintain, the source code for `Chatbot()` and `RealChatbot()` has been separated into two distinct files: `Chatbot.py` and `RealChatbot.py`. This change does not affect how you import or use them in your scripts.

---

### 17. Greater compatibility when loading a `.pt` file, `RealChatbot()` object

#### 17.1. *What is this?*

To make this version and future versions more compatible with `.pt` checkpoints created in older versions of `PyRomusa AI`, `bot.storage.load_from_file()` now uses safe `.get(...)` fallbacks for all metadata and state fields (such as `created_on_version`, `final_loss`, `total_trained_epochs`, `qa_pairs`, `raw_texts`, `training_text`, and more). This allows you to load older chatbots without encountering missing-key errors.

---

### 18. Added `bot.reply_with_audio()` function

#### 18.1. *What is this?*

Just like in `Chatbot()`, `RealChatbot()` now includes the `bot.reply_with_audio()` function. It generates a text response using `reply_at()` and immediately converts it to speech using `pyrospeak` (supporting engines such as `gTTS` and `ElevenLabs`), while also returning the spoken text.

#### 18.2. *How to use this function (code example)*

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot()
bot.storage.load_from_file()

bot.reply_with_audio(
    prompt="Hello!",
    audio_engine="gTTS",
    audio_language="en"
)

```

---

### 19. Changed language when you get a `FileNotFoundError`

#### 19.1. *What is this?*

Previously, the `FileNotFoundError` message raised when a `.pt` checkpoint file could not be found was displayed in Romanian. It has now been changed to English so that a wider audience can immediately understand why the error occurred.

#### 19.2. *Current error message*

```
FileNotFoundError: The file 'my_chatbot.pt' not found. Check the path!
```

---