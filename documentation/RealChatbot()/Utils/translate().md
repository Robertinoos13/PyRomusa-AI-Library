# `bot.utils.translate()`

## Description

Translates text into a list of tokens, or vice versa. This is a useful function for learning a chatbot's vocabulary—just for fun—or for satisfying one's curiosity about how the chatbot perceives a specific message or list of tokens.

## Parameters

|name|description|default value|
|:---:|:---|:--:|
|`for_translate`|Your text or list of integers that needs to be translated.|`str/Iterable[int]`|
|`input_type`|Specify the type of the `for_translate` parameter. If it is `"text"`, then list of numbers will be generated; if it is `"token"`, then text will be generated.|`"text"`|
|`sep`|Specify the separator to be used for identifying elements within a string when `input_type="token"`, and how numbers should be extracted if a list is not provided directly.|`" "`|
|`with_print`|Parameter set to `True` by default, so you don't have to manually write the `print()` function yourself.|`True`|
|`unescape_input`|Allows characters such as `\n` to be used as normal text.|`True`|

## Returns

- **value type(s):** str, Iterable
- **number of values returned per call:** 1
- **It needs an additional `print()` function:** no (yes if `with_print=False`)

## Codes examples

``` python
from pyromusa_ai import RealChatbot

bot = RealChatbot()

# We load `my_chatbot.pt` from the same folder where this script is located.
bot.storage.load_from_file()

# Convert my text into a list of numbers
bot.utils.translate("Hello bro")
```

---

_**last updated for `PyRomusa AI` version:** 0.12.0_

_(Keep in mind: an older version means this documentation is more likely not to be 100% accurate for the latest available version.)_