# CHANGELOG 🕑

Here you will find all updates maked at PyRomusa AI of all time (STABLE & BETA versions)

---

## UPDATE TYPES

|emoji|description|
|:-:|:-:|
|🦠|bug fixed|
|🔧|API/sintax modified|
|➕|new functionality|
|✨|impoved a existing functionality|
|📁|modified files structure|
|✏️|Just a text modification to an output|
|❓|other type of update|

---

## UPDATE HYSTORY

### `v0.0.1 OLD` (2026/01/11)

- ❓ the initial BETA/OLD version 

---

### `v0.0.2 OLD` (2026/01/17)

- ✨ 2 functions in the Help class were completed, without replacing their real context with 'pass' 

- 🔧 **FUNCTION NAME CHANGED:** 
`bot.responding_at()` -> `bot.reply_at()` 

---


### `v0.1.0 STABLE` (2026/01/18)

- ❓ the initial STABLE version 

---


### `v0.1.1 STABLE` (2026/01/24)

- ➕ New prepared dataset, ready to use: _**High Quality, Very Low Quantity Romanian Dataset**_ 

---


### `v0.2.0 STABLE` (2026/02/04)

- ➕ NEW CONCEPT: **Reply Engines** 

- 🦠 A minor bug fixed 

- ➕ New 2 prepared datasets: **Teacher for PyRomusa AI & High Quality, Low Quantity Romanian Dataset** 

- 📁 New `PyRomusa AI` folder structure: The main code has been separated from the prepared datasets

- ➕ Fallback messages personalization 

---

### `v0.3.0 STABLE` (2026/02/14)

- ➕ **New chatbot ability:** Now chatbots can generate responses, influenced by the last conversation with the user. 

- ✨ **Upgrade at 'Teacher for PyRomusa AI' prepared dataset:**  Now, chatbots that have this dataset prepared are able to respond to more prompts than in the latest STABLE version (0.2.0) 

---

### `v0.4.0 STABLE` (2026/02/19)

- ➕ New Reply Engine: `modern` 

- ✨ Upgrade at `Teacher for PyRomusa AI` prepared dataset 

---

### `v0.4.1 STABLE` (2026/02/20)

- ➕ The first datasets prepared in English: _Default English Dataset: LOW-END, MID-RANGE, HIGH-END_ 

---

### `v0.4.2 STABLE` (2026/02/23)

- 🦠 **Bug fixed in the reply engine _`modern`_**: Now, if you select the `modern` engine, it works perfectly if you choose for the chatbot to ignore the last conversation with the user using the `with_memory` parameter in the `bot.reply_at()` function. 

- ✨ Improved Romanian language prepared dataset, `Teacher for PyRomusa AI` 

---

### `v0.4.3 STABLE` (2026/03/05)

- ➕ **New parameter in `bot.reply_at()`, `temperature`**: Now chatbots can generate different messages at the same prompt using this new parameter (this influences the 'creativity' of the chatbot).

- ✨ Improved Romanian language prepared dataset, `Teacher for PyRomusa AI` 

---

### `v0.5.0 STABLE` (2026/03/15)

- ➕ **Talking chatbots**: Using the `bot.reply_with_audio()` function, chatbots can now speak the generated response out loud, using the PyroSpeak library (based on specialized TTS frameworks, such as gTTS and pyttsx3).

- ✨ Improved Romanian language prepared dataset, `Teacher for PyRomusa AI` 

---

### `v0.6.0 STABLE` (2026/04/07)

- ➕ New parameters on `bot.reply_at()` and `bot.reply_with_audio()`; `show_debug`, `show_thinking` and `allow_long_text_thinking`

- 🔧 The `modern` reply engine, set as default value

- ➕ **Specific errors of `PyRomusa AI`:** Now, `PyRomusa AI` specific errors have started to be added. The first of them is `SameNotAllowedError`, which rejects 2 parameters having the same value that are not allowed to be the same value.

- ✨ Improved Romanian language prepared dataset, `Teacher for PyRomusa AI`

---

### `v0.6.1 STABLE` (2026/04/10)

- 🦠 **Bux fixed on 'modern' reply engine** - In training examples that involved inputs and parameters like `if_last_...`, whatever they were, only those were chosen by the chatbot as the final answer at a given time. Now chatbots with this reply engine will respond more logically and correctly based on the current prompt.

- ➕ **New function, `show_basic_specs()`** - It is now possible to see the number of the chatbot's current vocabulary (total tokens) and the number of training examples entered into the training dataset using just one function.

- ➕ **New parameter in functions like `trainer.show_translated_examples()`, `trainer.show_number_of_examples()`** - Now you have the `with_print` parameter, which is set to `True` by default. This parameter, when set to `True`, no longer requires you to manually write the `print()` function to display a number.

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version

---

### `v0.6.2 STABLE` (2026/04/16)

- ✨ **More questions and answers in the `bot.helper.questions()` function:** Now, by calling this function, you will be able to find the answers to more questions. _MORE QUESTIONS = MORE CHANCES OF FINDING THE ANSWER TO YOUR QUESTION_ 

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version

---

### `v0.7.0 STABLE` (2026/05/11)

- ➕ **Saving and loading your chatbot based on `json` files:** Now it is possible to transform your chatbot into a simple `json` file on demand. Now you will not need to rewrite all your Python code with training examples, because now you have chatbots saved in `json` files.

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.

- ➕ **New Reply Engine, `optimized`:** Now with this Reply Engine, you have an extra option if the others don't meet your goal very well. This new Reply Engine is focused on processing speed, minimal creativity compared to what is seen in the training examples, and good quality.

- 📁 **New code structure, more clear code:** The code sequences that represented a Reply Engine are no longer found in the core of the framework, but in a folder called `📁Reply_Engines`. Now the core and code of Reply Engines is more organized.

- ✨ **More functions in `bot.helper.describe_functions()`:** If you don't know yet, this function returns the most important functions of the framework and their description in a table. Now you find 2 more functions than the previous version.

---

### `v0.7.1 STABLE` (2026/05/17)

- ➕ **Description at your chatbot:** Now, using the `chatbot_description` parameter in the `Chatbot()` class, it is possible to describe your chatbot in your own words. This can be saved in the chatbot files (json)

- ➕ **Completely reset your chatbot:** Using the `bot.reset()` function, everything from the training examples and the last conversation with the user to the chatbot's description and name is reset.

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.

---

### `v0.8.0 STABLE` (2026/06/15)

- ➕ **New Reply Engine, `unsmarty`:** More reply engine options = more response generation options

- ➕ **Censored words system:** Now there is `censored_words` parameter in the `bot.reply_at()` function, with which you can tell your chatbot to avoid saying certain words and replace them with another word.

- ➕ **New lines system:** If you use `\n` in the training examples, the chatbot will learn that the message should be written on multiple lines (the new line starts where you put `\n`)

- ✏️ **Modified returned text on `bot.helper.questions()`:** To be up to date, I have updated a statement of a text in an answer

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.

- ✨ **Bigger conversations memory:** Now a chatbot can remember the entire conversation in a session, not just the last conversation

---

### `v0.9.0 STABLE` (2026/07/05)

- ➕ **The new object, `RealChatbot()`:** Do you want to train a real, yet untrained LLM architecture on your own Q&A examples? Then this is the perfect chatbot type for you.

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.

---

### `v0.9.1 STABLE` (2026/08/11)

- ➕ **_|`RealChatbot()` object|_ New parameter on `bot.show_number_of_parameters()`, `with_print`:** Do you want a printed value directly or just the return value? Now you can modify the with_print parameter of this function, depending on your needs.

- ➕ **_|`RealChatbot()` object|_ New functions, `bot.show_current_training_text()`, `bot.trainer.create_personalized_dataset()` and `bot.reset()`:** Now you can view the chatbot's training text using a function, create your own dataset structure, or reset the chatbot's specifications to factory defaults in the same script.

- ✨ **_|`RealChatbot()` object|_ More exactly error when using `bot.trainer.start()` function:** When you run this function and it should return an error, you can clearly see if the error produced is actually due to the length of the dataset or some other unexpected error.

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.

---

### `v0.10.0 STABLE` (2026/08/22)

- 🦠 **_|`RealChatbot()` object|_ Bug fixed when loading a chatbot from a `.pt` file:** An attempt was made to solve the problem so that when loading a pretrained model from a file, it would be possible to train it on new examples and, at the same time, preserve the previous pretraining process, without returning errors.

- 🔧 **_|`RealChatbot()` object|_ Corrected parameter name `learn_late` -> `learn_rate`:** A small spelling mistake in the name of a parameter in the `bot.trainer.start()` function has been corrected.

- ➕ **_|`RealChatbot()` object|_ Added `word-level` tokenizer:** With the new word-level tokenizer, you have more possibilities to customize your chatbot the way you want. If you want faster training and the chatbot to look like it has 'hard-learned' to spell most words correctly, but more sensitivity if you misspell a word, then this tokenizer is perfect for you.

- ➕ **_|`RealChatbot()` object|_ Added auto checkpoint/ask to stop while training:** Using the `ask_to_stop_every_x_epochs` and `auto_checkpoint_every_x_epochs` parameters from the `bot.trainer.start()` function, you can stop the chatbot training during training and periodically save the chatbot process.  

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.
---

### `v0.10.1 STABLE` (2026/09/07)

- 🦠 **_|`RealChatbot()` object|_ Fixed PyTorch `FutureWarning`:** When you wanted to load a chatbot from a `.pt` file, then tried to train it on new training examples, you would get a `FutureWarning` due to the `torch` dependency. In the current version, you will no longer get any warnings in this situation _(tested with `torch == 2.5.1+cu121`)_

- 🦠 **_|`RealChatbot()` object|_ Exagerated spaces generation after fine-tuning tried to be fixed:** After training your chatbot on new examples and testing it by generating text, the result was a strange one with a lot of spaces and no logic. Now an attempt has been made to reduce this strange symptom.

- 🦠 **_|`RealChatbot()` object|_ Fixed `Teacher for PyRomusa AI` loading system for `RealChatbot()`:** Due to the incompatible format of the loading system of this prepared dataset and the `RealChatbot()` object, the training examples are never loaded in their entirety, thus having an error in the console, even if you did everything correctly. From this version, you will no longer have incomplete loads or unexplained errors related to loading this type of dataset.

- ➕ **_|`RealChatbot()` object|_ New function, `bot.show_basic_specs()`:** Do you want to see the chatbot's specifications, training information, or even some details about the uploaded and/or learned training data? If you want that, just call this function and read what interests you.

- ➕ **_|`RealChatbot()` object|_ New parameters on `bot.trainer.start()` function, `fine_tune_only_new_data`, `freeze_base_layers`, `show_suplimentary_info_in_console`:** Several new parameters available for training, to modify according to your needs.

- ✨ **_|`RealChatbot()` object|_ Optimized the fine-tuning training speed:** Previously, when fine-tuning, you had to retrain the chatbot from 0 _(with new + old data)_, which was an inefficient and time-consuming process. Now it is possible to train it strictly on new data only, reducing training time.

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.

---

### `v0.11.0 STABLE` (2026/10/25)

- ❓ **Docstrings for all available functions:** Now, to find out in an instant what a specific function does and what role each of its parameters plays, you simply need to hover your cursor over that function; you will then see a description of the function along with all the available parameters. _(works on VSCode)_

- ➕ **_|`RealChatbot()` object|_ Raw text as training example:** Do you want your chatbot to learn how the language you’re training it on works, or perhaps you simply lack question-answer pairs? Well, you can now use the `bot.trainer.start()` function: set the `example_type` parameter to `"raw"` and provide your raw text in the `training_input_example` parameter—it’s as simple as that.

- ➕ **_|`RealChatbot()` object|_ Timer on training loop:** Find out how many seconds your training session lasted by setting the `show_total_time_of_training_when_ends` parameter to `True`. The result will appear when the training session ends.

- ➕ **_|`RealChatbot()` object|_ Censored words system:** This system has actually been in place within `Chatbot()` for some time now. If you aren't yet familiar with it, its purpose is to replace certain words with others, thereby helping to reduce the use of vulgar language in the responses.

- ➕ **_|`RealChatbot()` object|_ New parameters added (`weight_decay` & `optimizer_type`) in `bot.trainer.start()` function:** For greater flexibility, you can now change the optimizer type _(currently AdamW or Adam)_ for training. The `weight_decay` parameter serves the exact same purpose as it does in PyTorch optimizers.

- 🔧 **_|`RealChatbot()` object|_ Specified value type for all parameters available on `bot.trainer.start()` function:** Each parameter here should accept only one type of value _(integer, string, float, or boolean)_. To prevent future errors and avoid running code unnecessarily, you can now receive an error before the code executes, allowing you to correct the mistake immediately.

- ➕ **_|`RealChatbot()` object|_ New tokenizer type option, `"semiwords-level"`:** Are you looking for something between a word and a character—a balance between the quality of the responses and the flexibility of generation? Well, this tokenizer groups about 2–3 letters _(on average)_ into a single token.

- ➕ **_|`RealChatbot()` object|_ A optional feedback system (with y/n) while you are talking to the chatbot:** This system is recommended if you call the `bot.reply_at()` function multiple times during a single execution. It serves to refine the chatbot's final responses based on user preferences by calculating the similarity between the most recently generated response and a list of previously rejected responses. If the similarity exceeds the value defined by the `max_allowed_similarity_procent_with_banned_replies` parameter _(a float representing a percentage)_, the system will attempt to regenerate the response until one with a lower similarity score is produced, subject to a specified maximum number of attempts.

- ✨ **_|`RealChatbot()` object|_ Clear separation between special tokens and normal tokens:** In case you didn't know, special tokens form an important part of the training text structure, while normal tokens are those entered by the user to help the chatbot converse more naturally. Well, chatbots can now generate special tokens directly and fully; this positively influences the quality of the generated response, making it less likely that the chatbot will say things unrelated to the prompt _(though this also depends on the training examples)_.

- ❓**_|`RealChatbot()` object|_ Removing unnecessary comments from the code:** To keep the source code cleaner, I have removed many unnecessary comments. This does not, in any way, affect the practical use of the framework.

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.

---

### `v0.11.1 STABLE` (2026/12/01)

- ➕ **_|`RealChatbot()` object|_ More optimizers, more options:** For greater flexibility and an increased capacity to experiment, I have added new optimizers from the `PyTorch` ecosystem—specifically, [`RAdam`](https://docs.pytorch.org/docs/2.15/generated/torch.optim.RAdam.html) and [`Adafactor`](https://docs.pytorch.org/docs/2.15/generated/torch.optim.Adafactor.html).

- 🦠 **_|`RealChatbot()` object|_ Now, training begins at step 1 instead of step 0:** Since it seemed odd that the training started from step 0, it now begins at step 1, so that the steps are counted correctly.

- 🔧 **_|`RealChatbot()` object|_ The default values ​​for the main training parameters have changed:** Previously, in the `bot.trainer.start()` function, the `epochs` parameter was set to 100, and `show_loss_every_x_epochs` was set to 10. Since these values ​​seemed somewhat high for typical training requirements, I lowered them—setting `epochs=10` and `show_loss_every_x_epochs=1`—thereby reducing the need for manual parameter adjustments.

- 🔧 **_|`Chatbot()` object|_ Changed the default `chatbot_name` value:** To match the default name in `RealChatbot()`, I changed `ChatBot` -> `Chatbot`.

- 🦠 **_|`Chatbot()` object|_ Incorrect values ​​after reset:** When the `bot.reset()` function was called, the chatbot's name and description were an empty string. Now, following a reset, these default values ​​are correctly set.

- ➕ **_|`Chatbot()` object|_ Optional timer for response generation + training:** For those who are curious, you can measure the generation/training time directly in seconds by simply changing the value of the `show_total_time_of_generating_when_ends`/`show_total_time_of_training_when_ends` parameter from `False` to `True`.

- ✨ **_|`RealChatbot()` object|_ The ability to see the number of parameters before starting training:** For greater flexibility, you can call the `bot.show_number_of_parameters()` function even without prior training; however, performing the training step beforehand remains important (since the vocabulary acquired during training can cause the number of parameters to increase significantly).

- ➕ **_|`RealChatbot()` object|_ Optional timer when generating a response:** Just as a training timer was added in the previous version, this system is now also available for the `bot.reply_at()` function, enabled via the `show_total_time_of_generating_when_ends` parameter.

- 🔧 **_|`RealChatbot()` object|_ Default tokenizer changed:** Previously, the `char-level` tokenizer was the default, but it has been switched to a `semiwords-level` tokenizer. This is because the `char-level` approach requires more training time, greater computational capacity, and a larger number of training examples to learn how to write even a few words with 100% accuracy. Now, with the `semiwords-level` tokenizer, the chatbot will train faster and can learn to produce accurate output using fewer training examples.

- 🔧 **_|`RealChatbot()` object|_ More keywords available for choosing a specific tokenizer type:** Perhaps you are accustomed to writing words in the plural or singular, or maybe you are used to using uppercase, lowercase, or even a mix of both. Well, now, even if you make a tiny—practically negligible—typo, the `tokenizer_type` parameter will still understand you.

- ✏️ **Specific structure for the information output upon loading a dataset:** For greater clarity—so you know the source of each output—I have added a specific structure (`[DATASET LOADER] ...`) when you attempt to load a dataset using the `bot.prepared_datasets. ...` function.

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.

---

### `v0.12.0 STABLE` (2027/01/01)

- ➕ **_|`RealChatbot()` object|_ Added Validation Loss:** To gain more insight into the chatbot, you can view the Validation Loss during training by using the `show_eval_loss` parameter in the `bot.trainer.start()` function (set it to `True`).

- ➕ **_|`RealChatbot()` object|_ Loss Graphic Process:** The `show_graph_loss` parameter has been added to the `bot.trainer.start()` function, allowing for the display of a visual graph that shows how the training/validation loss has evolved over time.

- ➕ **_|`RealChatbot()` object|_ The version in which the chatbot was created, saved directly into `.pt` files:** The version of `PyRomusa AI` used to create the chatbot is saved within the `.pt` files, making it always possible to determine whether a file is still compatible with the version you currently have.

- ✨ **_|`RealChatbot()` object|_ Numbers of parameters visible on `bot.show_basic_specs()`:** Using the function that displays useful information about the chatbot, you can also see its current number of parameters.

- ➕ **_|`RealChatbot()` object|_ More parameters to influence the generated response, `top_p` and `top_k`:** Optimize your chatbot's generated responses by using the `top_k` parameter to select a specific number of top tokens, while using `top_p` to set a minimum probability threshold.

- ➕ **_|`RealChatbot()` object|_ More datasets available for `Romanian High Quality ...`:** Starting with this version, `Mid Quantity`, `High Quantity`, and `Very High Quantity` options will be available for the Romanian language, providing a wider selection of prepared datasets.

- ➕ **Translator option in `reply_at()` function:** Don't speak the language the chatbot was trained on? Well, with this new feature, you can translate your prompt into the chatbot's language, and have the chatbot's response translated back into your own language. Compared to the previous version, you now have more freedom to upload any prepared datasets you like!

- ➕ **Flexible training data selector when loading a prepared dataset:** Now, from a prepared dataset, you can load—on demand—a specific number of training examples, which can be selected randomly, or taken from the beginning or the end of the dataset.

- ➕ **`__version__` on `__init__.py`:** A useful variable for determining, directly via code, which version you are currently using.

- ➕ **New functions, `bot.utils.search_in_vocabulary_for()`, `bot.utils.is_on_vocabulary()` and `bot.utils.translate()`:** A new branch (`utils`)—yet another category of functions. In general, this branch contains functions that simplify your work on your chatbot when it comes to accessing information. The first functions in this branch are `bot.utils.search_in_vocabulary_for()`, `bot.utils.is_on_vocabulary()`, and `bot.utils.translate()`.

- ➕ **_|`RealChatbot()` object|_ Fallback messages if the prompt is directly a token from dataset structure:** A small system has been implemented within the Transformer-based model: if the `prompt` parameter in `bot.reply_at()` contains a specific token from the dataset, a fallback message is automatically returned, ensuring that such dataset-specific tokens are not displayed. This system is enabled by default but can be disabled via the `auto_fallback_if_token` parameter.

- ✏️ **_|`RealChatbot()` object|_ Modified text structure when prints loss process while training:** Before the key data in this output, a parenthetical note has been added to indicate that this is a training process; it now looks something like this: `[TRAINING...] Step 1 | Training Loss: 0.000`, as opposed to `Step 1 | Average Loss 0.000`.

- ✨ **Update to the Romanian language dataset, 'Teacher for PyRomusa AI':** It has been added more training examples to be able to answer more prompts. It is now a better dataset than in the previous version.

- ✨ **Update to the Romanian language datasets, 'High Quality, Very Low Quantity'/'High Quality, Low Quantity':** It has been added more training examples to be able to answer more prompts. They are now better datasets than in the previous version.

- ✏️ **Improved generating/training timer text:** The output format of the timers from training/generating has been slightly changed for improved clarity.

- 📁 **`Chatbot()` and `RealChatbot()`, in two different files:** To ensure the code is better organized and easier to follow, the code for the two types of chatbots has been separated.

- ✨ **_|`RealChatbot()` object|_ Greater compatibility when loading a `.pt` file:** To make this version and future versions more compatible with `.pt` files created in older versions, we have improved the `bot.storage.load_from_file()` function, allowing you to load a chatbot created a long time ago without encountering errors.

- ➕ **_|`RealChatbot()` object|_ Added `bot.reply_with_audio()` function:** Just as in `Chatbot()`, the function that also generates audio is incorporated into `RealChatbot()`.

- ✏️ **_|`RealChatbot()` object|_ Changed language when you get a `FileNotFoundError`:** Previously, this error message appeared in Romanian, but now it is in English, so that a larger group of people can understand why the error occurred.

---