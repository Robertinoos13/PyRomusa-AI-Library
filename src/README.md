# `PyRomusa AI` — v0.12.0 🤖

- **Version type:** STABLE
- **Release date:** 2027-01-01

---

## Overview

This version/framework focuses on creating a **very simple, beginner-friendly chatbot system**, built with:
- custom logic _(`Chatbot()` object)_ 
- real machine learning models _(`RealChatbot()` object)_

It exists to:
- help beginners understand how chatbot logic can work
- allow fast experimentation with simple AI-like behaviour
- avoid complex frameworks and heavy dependencies (`Chatbot()` object)

What makes it different:
- you can avoid neural networks, hidden layers, ML libraries (`Chatbot()` object)
- you can using LLM tehnologies (`RealChatbot()` object)
- fully custom, readable logic

> This version implements two types of chatbot objects: 
> - `Chatbot()` _(optimized for few training examples and hardware-undemanding)_
> - `RealChatbot()` _(optimized for large, serious projects, real experimentation and hardware-demanding)_

---

## Files Included

### General structure:

<br>

```
|- 📁src/
|--- ⚙️pyproject.toml
|--- 📄README.md
├─── 📁pyromusa_ai/
    |--- 🐍Chatbot.py
    |--- 🐍RealChatbot.py
    |--- 🐍__init__.py
    |--- 🐍errors.py
    ├─── 📁Datasets
    └─── 📁Reply_Engines
```



### Where:
|File/Folder name|Description|
|:-:|:--|
|`📁src/`, `📁PyRomusa_AI - vX.Y.Z`|The main folder containing everything for that version of the framework (full framework code + `📄README.md`)|
|`📄README.md`|Documentation for this specific version |
|`📁PyRomusa_AI/` , `📁pyromusa_ai/`|The secondary folder, which only has all the code that contributes to the 100% functional `PyRomusa AI`|
|`🐍Chatbot.py`|The source-code of the lightweight chatbot type of `PyRomusa AI`|
|`🐍RealChatbot.py`|The source-code of the highweight chatbot type of `PyRomusa AI`|
|`📁Datasets/`|Folder with some optional code (but useful) for `Chatbot.py🐍`/`RealChatbot.py🐍` for ready-made data to train your chatbot|
|`⚙️pyproject.toml`|A very important file to be able to install with pip install, but completely useless if you install `PyRomusa AI` manually|
|`🐍errors.py`|A new file from 0.6.0, here you find different types of errors that you can catch in `PyRomusa AI`|
|`📁Reply_Engines/`|The folder containing the most important lines of code for the main goal of `PyRomusa AI`. These lines of code are mandatory for generating responses based on a prompt if you use `Chatbot()` object.|
|`🐍__init__.py`|A important Python file for any Python package|



---

## What's New

- **_|`RealChatbot()` object|_ Added Validation Loss:** To gain more insight into the chatbot, you can view the Validation Loss during training by using the `show_eval_loss` parameter in the `bot.trainer.start()` function (set it to `True`).

- **_|`RealChatbot()` object|_ Loss Graphic Process:** The `show_graph_loss` parameter has been added to the `bot.trainer.start()` function, allowing for the display of a visual graph that shows how the training/validation loss has evolved over time.

- **_|`RealChatbot()` object|_ The version in which the chatbot was created, saved directly into `.pt` files:** The version of `PyRomusa AI` used to create the chatbot is saved within the `.pt` files, making it always possible to determine whether a file is still compatible with the version you currently have.

- **_|`RealChatbot()` object|_ Numbers of parameters visible on `bot.show_basic_specs()`:** Using the function that displays useful information about the chatbot, you can also see its current number of parameters.

- **_|`RealChatbot()` object|_ More parameters to influence the generated response, `top_p` and `top_k`:** Optimize your chatbot's generated responses by using the `top_k` parameter to select a specific number of top tokens, while using `top_p` to set a minimum probability threshold.

- **_|`RealChatbot()` object|_ More datasets available for `Romanian High Quality ...`:** Starting with this version, `Mid Quantity`, `High Quantity`, and `Very High Quantity` options will be available for the Romanian language, providing a wider selection of prepared datasets.

- **Translator option in `reply_at()` function:** Don't speak the language the chatbot was trained on? Well, with this new feature, you can translate your prompt into the chatbot's language, and have the chatbot's response translated back into your own language. Compared to the previous version, you now have more freedom to upload any prepared datasets you like!

- **Flexible training data selector when loading a prepared dataset:** Now, from a prepared dataset, you can load—on demand—a specific number of training examples, which can be selected randomly, or taken from the beginning or the end of the dataset.

- **`__version__` on `__init__.py`:** A useful variable for determining, directly via code, which version you are currently using.

- **New functions, `bot.utils.search_in_vocabulary_for()`, `bot.utils.is_on_vocabulary()` and `bot.utils.translate()`:** A new branch (`utils`)—yet another category of functions. In general, this branch contains functions that simplify your work on your chatbot when it comes to accessing information. The first functions in this branch are `bot.utils.search_in_vocabulary_for()`, `bot.utils.is_on_vocabulary()`, and `bot.utils.translate()`.

- **_|`RealChatbot()` object|_ Fallback messages if the prompt is directly a token from dataset structure:** A small system has been implemented within the Transformer-based model: if the `prompt` parameter in `bot.reply_at()` contains a specific token from the dataset, a fallback message is automatically returned, ensuring that such dataset-specific tokens are not displayed. This system is enabled by default but can be disabled via the `auto_fallback_if_token` parameter.

- **_|`RealChatbot()` object|_ Modified text structure when prints loss process while training:** Before the key data in this output, a parenthetical note has been added to indicate that this is a training process; it now looks something like this: `[TRAINING...] Step 1 | Training Loss: 0.000`, as opposed to `Step 1 | Average Loss 0.000`.

- **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.

- **Update to the Romanian language datasets, 'High Quality, Very Low Quantity'/'High Quality, Low Quantity':** It has been added more training examples to be able to answer more prompts. They are now better datasets than in the previous version.

- **Improved generating/training timer text:** The output format of the timers from training/generating has been slightly changed for improved clarity.

- **`Chatbot()` and `RealChatbot()`, in two different files:** To ensure the code is better organized and easier to follow, the code for the two types of chatbots has been separated.

- **_|`RealChatbot()` object|_ Greater compatibility when loading a `.pt` file:** To make this version and future versions more compatible with `.pt` files created in older versions, we have improved the `bot.storage.load_from_file()` function, allowing you to load a chatbot created a long time ago without encountering errors.

- **_|`RealChatbot()` object|_ Added `bot.reply_with_audio()` function:** Just as in `Chatbot()`, the function that also generates audio is incorporated into `RealChatbot()`.

- **_|`RealChatbot()` object|_ Changed language when you get a `FileNotFoundError`:** Previously, this error message appeared in Romanian, but now it is in English, so that a larger group of people can understand why the error occurred.

---

✅ **STABLE release notice:**

- The API is considered stable and ready for regular use
- Core logic is implemented and tested
- Behaviour is consistent across typical use cases
- Minor bugs may still exist, but no breaking changes are expected

## Quick Usage Examples

### 1. Creating your first functional chatbot ever
```python
from pyromusa_ai import Chatbot

# Create a chatbot
bot = Chatbot(chatbot_name="RomusaBot")

# Add training data
bot.trainer.add_data("Hello!", "Hi there!")
bot.trainer.add_data("Bye!", "Goodbye!")

# Start training
bot.trainer.start()

# Get a response
print(bot.reply_at("Hello!"))
```
---

### 2. Learn to start using the framework

```python
from pyromusa_ai import Chatbot

# Create a chatbot
bot = Chatbot()

# Get help
bot.helper.how_to_start()
```

---
## Note:

Depending on how you installed `PyRomusa AI`, this framework, in your code, must be imported like this, one of these 2 variants:

### a) If you installed with `pip install ...`:
```python
from pyromusa_ai import Chatbot
```

### b) If you installed manually from this repository, preserving file names, from `📁all versions` folder:
```python
from PyRomusa_AI import Chatbot # If your code is located in the same folder as 📁PyRomusa_AI (`🐍__init__.py` EXIST in 📁PyRomusa_AI)
```

> If `🐍__init__.py` not exists, then make sure to add it with the appropriate content. Contact pyromusa.ai@gmail.com if you have trouble
