# `bot.utils.search_in_vocabulary()`

## Description

Returns the index of a given text within the vocabulary. This is a useful function if you want to know how to access a specific text token from the chatbot instance's `vocabulary`.

## Parameters

|name|description|default value|
|:---:|:---|:--:|
|`item`|Your text that needs to be searched in chatbot's vocabulary.|`str`|
|`with_print`|Parameter set to `True` by default, so you don't have to manually write the `print()` function yourself.|`True`|

## Returns

- **value type(s):** int
- **number of values returned per call:** 1
- **It needs an additional `print()` function:** no (yes if `with_print=False`)

## Codes examples

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot()

# We load `my_chatbot.pt` from the same folder where this script is located.
bot.storage.load_from_file()

# It returns the index of the input text from the vocabulary; otherwise, it will throw an error (it is important to know the chatbot's tokenizer, so you know how long the text in `item` should be).
bot.utils.search_in_vocabulary(item="can")

"""
--- Tokenizer type - average string's lenght of `item` ---

char-level      - 1
semiwords-level - 2-3
word-level      - 1 or more

(THIS IS ONLY AN ESTIMATE! It varies from case to case.)
"""
```

---

_**last updated for `PyRomusa AI` version:** 0.12.0_

_(Keep in mind: an older version means this documentation is more likely not to be 100% accurate for the latest available version.)_