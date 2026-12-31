# `bot.prepared_datasets.romanian.load_prepared_dataset()`

## Description

Upload a prepared dataset in Romanian, ready with training examples. This is a useful feature if you want to quickly load many training examples for testing without having to write them all from scratch.

## Parameters

|name|description|default value|
|:---:|:---|:--:|
|`dataset_name`|It may contain an access keyword for a prepared dataset, allowing a specific dataset to be loaded from the available ones (e.g., `'low'`, `'mid'`, `'high'`, etc.).|`str`|
|`number_of_examples_to_select`|Specify an exact number of training examples from the relevant prepared dataset that you wish to upload to your chatbot.|`None` (needs a integer if you modify)|
|`selector_style`|Specify how training examples should be selected (options accepted: `"random"`, `"first"`, `"last"`)|`"random"`|

## Returns

no return value excepted

## Codes examples

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot(tokenizer_type="word-level")

# We load a random dataset (Default Romanian Dataset: HIGH-END) and immediately begin training.
bot.prepared_datasets.romanian.load_prepared_dataset("high")
bot.trainer.start()

# The infinite conversation loop (stopping on demand, depending on the input)
while True:

    user_input = input("USER: ")

    if user_input.lower() in ("pa", "bb", "exit"): # Type one of these words to exit the loop.
        break

    else:
        print("BOT: " + str(bot.reply_at(
            prompt=user_input
        )))
```

---

_**last updated for `PyRomusa AI` version:** 0.12.0_

_(Keep in mind: an older version means this documentation is more likely not to be 100% accurate for the latest available version.)_