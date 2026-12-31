# `bot.utils.is_on_vocabulary()`

## Description

It checks whether the chatbot, with its current vocabulary, can generate a specific combination of letters, symbols, and numbers. This is a useful feature for those who are curious, or for those whose chatbots have a limited vocabulary.

## Parameters

|name|description|default value|
|:---:|:---|:--:|
|`text`|The text you are checking to see if the chatbot can generate it.|`str`|
|`with_print`|Parameter set to `True` by default, so you don't have to manually write the `print()` function yourself.|`True`|

## Returns

- **value type(s):** bool
- **number of values returned per call:** 1
- **It needs an additional `print()` function:** no (yes if `with_print=False`)

## Codes examples

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot()

# We load `my_chatbot.pt` from the same folder where this script is located.
bot.storage.load_from_file()

# We check whether there is a chance for the chatbot to generate the text "True 12345". The result will be a boolean value (`True`/`False`).
bot.utils.is_on_vocabulary("True 12345")
```

---

_**last updated for `PyRomusa AI` version:** 0.12.0_

_(Keep in mind: an older version means this documentation is more likely not to be 100% accurate for the latest available version.)_