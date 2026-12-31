# `Utils()`

## Description

Programmatically speaking, it is a class nested within the main `RealChatbot()` object that has several methods/functions you can use.

This nested class contains special functions related to training the chatbot, allowing the library's syntax to remain as clean and logical as possible.

---

## How do you access certain functions/methods within it?

``` python
from pyromusa_ai import RealChatbot

# Step 1: Creating the instance of the main object
bot = RealChatbot()

# Step 2: Using a function from Utils() (accessed via 'utils')
bot.utils.is_on_vocabulary("Hello")
```
---
_**last updated for `PyRomusa AI` version:** 0.12.0_

_(Keep in mind: an older version means this documentation is more likely not to be 100% accurate for the latest available version.)_