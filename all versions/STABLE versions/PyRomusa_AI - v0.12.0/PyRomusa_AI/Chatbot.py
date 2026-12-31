import json
import os
import re
import unicodedata
from datetime import datetime
import time
import importlib
from types import SimpleNamespace
import random
from . import __version__

from typing import TYPE_CHECKING, Iterable, Union

if TYPE_CHECKING:
    import argostranslate.package
    import argostranslate.translate

class Chatbot:
    def __init__(self, total_vocabulary=None, training_dataset=None, tokens=None, chatbot_name="Chatbot", chatbot_description="This chatbot does not yet have a description."):
        """
        Initializes the Chatbot instance with vocabulary, training dataset, tokens, and metadata.

        Args:
            total_vocabulary (dict, optional): Dictionary mapping words to unique integer tokens.
            training_dataset (list, optional): List of training samples.
            tokens (list, optional): List of all token IDs.
            chatbot_name (str, optional): The name of the chatbot. Defaults to "Chatbot".
            chatbot_description (str, optional): A brief description of the chatbot.
        """

        self.total_vocabulary = total_vocabulary if total_vocabulary is not None else {}
        self.training_dataset = training_dataset if training_dataset is not None else []
        self.tokens = tokens if tokens is not None else []
        self.chatbot_name = chatbot_name
        self.chatbot_description = chatbot_description
        self._new_line_token = "__PYROMUSA_NEW_LINE__"
        self.created_on = datetime.now().strftime("%Y/%m/%d")
        self.created_on_version = __version__

        self.translated_input_and_output_examples = []
        # Pentru contextul conversației: ultimul prompt al utilizatorului și ultimul output generat
        self.last_user_prompt = ""
        self.last_bot_output = ""
        # Istoric compact al conversațiilor recente, păstrat pe durata rulării procesului.
        self.conversation_history = []

        self.trainer = self.Train(self)
        self.helper = self.Help(self)
        self.prepared_datasets = self.Datasets(self)
        self.storage = self.Storage(self)
        self.utils = self.Utils(self)


    class Help:
        def __init__(self, parent):
            """
            Initializes the Help helper with a reference to the parent chatbot.

            Args:
                parent (Chatbot): The parent chatbot instance.
            """
            self.parent = parent

        def examples_of_scripts_as_rookie(self):
            """
            Prints basic script usage examples for beginners.
            """
            return print("-----\n--- Here you will find some script examples to practice and learn how to work with this library. ---\n\nExample 1: The most basic use of this library (creating a functional chatbot)\nfrom PyRomusa_AI import Chatbot\n\nbot = Chatbot()\nbot.trainer.add_data('Hello chatbot!', 'Hello human! What is your name and how can I help you today?')\nbot.trainer.start()\nbot.reply_at('Hello chatbot!')\n\nExample 2: Creating multiple chatbots in a single script and naming them\nfrom PyRomusa_AI import Chatbot\n\nbot = Chatbot(chatbot_name='Romusa1')\nbot1 = Chatbot(chatbot_name='Romusa2')\nbot2 = Chatbot(chatbot_name='Romusa3')\n-----")

        def questions(self):
            """
            Prints frequently asked questions and answers about library capabilities.
            """
            return print("-----\n--- Here you will find some questions about the possibilities and usage of this library, which you probably wanted answers to. ---\n\nQUESTION 1: Is it possible to create multiple chatbots in a single script?\nANSWER: Yes, it is 100% possible to create more than one chatbot. You just need to create multiple instances (bot = Chatbot(), bot1 = Chatbot(), bot2 = Chatbot(), ...). You can also assign a name to your chatbot using the 'chatbot_name' attribute (e.g. bot = Chatbot(chatbot_name='PyRomusa Bot 1')). The names of the chatbots do not affect the performance or behavior of the chatbot during training or replying.\n\nQUESTION 2: Does PyRomusa AI have a tokenization system?\nANSWER: Yes, it has a simplified tokenization system. More precisely, it consists of transforming the words found in the training examples into integers and all these tokens are saved in the chatbot's vocabulary (i.e. in the 'total_vocabulary' variable)\n\nQUESTION 3: Can chatbots created with this framework generate ASCII art?\nANSWER: Starting with version v0.8.0 (June 2026) it is absolutely possible to create simple ASCII art.\n-----")

        def how_to_start(self):
            """
            Prints an introductory guide on how to get started with creating chatbots using the library.
            """
            return print("-----\n\nFirst, we need to understand what this library is. This library is a technology specialized in creating your own chatbot in the simplest way possible (just 5 lines of code to train your first chatbot: import the library, create a chatbot, add a simple input/output example, start the training, and generate a response).\n\nWARNING! The logic of this library (the 'create a chatbot from scratch' concept) is not the same as a 100% traditional AI. It is built using the creator's own logic and is ONLY INSPIRED by traditional AI concepts. For example, you will not find things like hidden layers, different optimizers, or loss functions in this library.\n\n--- HOW TO START? ---\nA special helper function was created to guide you through using this library (you already used it if you wrote something like: bot.helper.how_to_start()). If you want more information, just replace how_to_start() with one of the following (depending on your needs): \n- examples_of_scripts_as_rookie() - Shows complete examples of how to use this library; \n- describe_functions() - Displays a table with important functions and their descriptions; \n- questions() - Answers some frequently asked questions.\n-----")

        def describe_functions(self):
            """
            Displays a summary table of the most important functions and their descriptions.
            """
            import pandas as pd
            tabel_functions = pd.DataFrame({
                "function": ["bot.trainer.add_data()", "bot.trainer.show_dataset()", "bot.trainer.start()", "bot.trainer.show_translated_examples()", "bot.trainer.show_relationed_output_with_input_words()", "bot.trainer.show_relationed_output_with_input_ids()", "bot.reply_at()", "bot.prepared_datasets.romanian.load_prepared_dataset()", "bot.trainer.show_number_of_examples()", "bot.storage.save_on_file()", "bot.storage.load_from_file()"],
                "min number of values": [2, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1],
                "info": ["Adds examples type input/output in the dataset for the training chatbot", "Shows the current train examples for the chatbot (the dataset)", "Starts you train for chatbot, using the examples input/output finded in the dataset", "Shows you the examples in chatbot language (words -> tokens)", "Shows the words what can use the chatbot (value) if exist a any unique word (key)", "Shows the tokens what can use the chatbot (value) if exist a any unique token (key) in the input", "Generates a output using a prompt", "Loads a prepared dataset for training in romanian language", "Shows the total number of examples what exist in the current dataset of a chatbot", "Saves chatbot data in a new JSON file", "Loads chatbot data from a JSON file and rebuilds the chatbot state"]
            })
            return print(f"\n-----\n--- Here are the most important functions of this library, explained in the simplest and clearest way possible. As a beginner, it is recommended to read these descriptions to better understand what each function does. ---\n\nNOTE: Before using any of these functions, make sure you have this line in your code:\nbot = Chatbot()\n\n{tabel_functions}\n-----")

    class Storage:
        def __init__(self, parent):
            """
            Initializes the Storage helper with a reference to the parent chatbot.

            Args:
                parent (Chatbot): The parent chatbot instance.
            """
            self.parent = parent

        def _normalize_dataset_for_json(self):
            """
            Normalizes the training dataset into a standard dictionary format suitable for JSON serialization.

            Returns:
                list: Normalized dataset entries.
            """
            normalized = []
            for sample in getattr(self.parent, "training_dataset", []):
                if isinstance(sample, dict):
                    normalized.append({
                        "input": str(sample.get("input", "")),
                        "output": str(sample.get("output", "")),
                        "if_last_input": sample.get("if_last_input"),
                        "if_last_output": sample.get("if_last_output"),
                    })
                elif isinstance(sample, (list, tuple)):
                    normalized.append({
                        "input": str(sample[0]) if len(sample) > 0 else "",
                        "output": str(sample[1]) if len(sample) > 1 else "",
                        "if_last_input": sample[2] if len(sample) > 2 else None,
                        "if_last_output": sample[3] if len(sample) > 3 else None,
                    })
                else:
                    normalized.append({
                        "input": str(sample),
                        "output": "",
                        "if_last_input": None,
                        "if_last_output": None,
                    })
            return normalized

        def _normalize_history_for_json(self):
            """
            Normalizes conversation history into a JSON-serializable structure.

            Returns:
                list: Normalized conversation history turns.
            """
            normalized = []
            for turn in getattr(self.parent, "conversation_history", []):
                if not isinstance(turn, dict):
                    continue
                normalized.append({
                    "user_prompt": str(turn.get("user_prompt", "")),
                    "bot_output": str(turn.get("bot_output", "")),
                    "user_words": [str(word) for word in turn.get("user_words", []) if str(word).strip()],
                    "bot_words": [str(word) for word in turn.get("bot_words", []) if str(word).strip()],
                    "created_on": str(turn.get("created_on", "")),
                    "created_on_version": str(turn.get("created_on_version", ""))
                })
            return normalized

        def _to_json_filename(self, file_name: str):
            """
            Ensures a given filename is properly formatted with a .json extension.

            Args:
                file_name (str): The raw filename.

            Returns:
                str: Cleaned filename ending in .json.
            """
            cleaned_name = str(file_name).strip()
            if cleaned_name.lower().endswith(".json"):
                cleaned_name = cleaned_name[:-5]
            if cleaned_name == "":
                cleaned_name = "chatbot_backup"
            return cleaned_name + ".json"

        def save_on_file(self, file_name="no_name_chatbot", file_location: str = None):
            """
            Saves the chatbot state and training data into a new JSON backup file.

            Args:
                file_name (str, optional): Base filename for the backup. Defaults to "no_name_chatbot".
                file_location (str, optional): Directory path where the file will be saved.

            Returns:
                str: The absolute file path where the chatbot was saved.
            """
            if file_name is None or str(file_name).strip() == "":
                file_name = "no_name_chatbot"

            if file_location is None or str(file_location).strip() == "":
                directory_path = os.path.abspath(os.getcwd())
            else:
                directory_path = os.path.abspath(str(file_location))
            os.makedirs(directory_path, exist_ok=True)

            base_filename = self._to_json_filename(file_name)
            base_name_only, _ = os.path.splitext(base_filename)
            final_path = os.path.join(directory_path, base_filename)

            # La fiecare save trebuie fișier nou, fără suprascriere.
            index = 1
            while os.path.exists(final_path):
                final_path = os.path.join(directory_path, f"{base_name_only}_{index}.json")
                index += 1

            payload = {
                "chatbot_name": str(getattr(self.parent, "chatbot_name", "ChatBot")),
                "chatbot_description": str(getattr(self.parent, "chatbot_description", "Chatbot")),
                "created_on": datetime.now().strftime("%Y/%m/%d"),
                "created_on_version": __version__, 
                "training_dataset": self._normalize_dataset_for_json(),
                "last_user_prompt": str(getattr(self.parent, "last_user_prompt", "")),
                "last_bot_output": str(getattr(self.parent, "last_bot_output", "")),
                "conversation_history": self._normalize_history_for_json(),
            }

            with open(final_path, "w", encoding="utf-8") as json_file:
                json.dump(payload, json_file, ensure_ascii=False, indent=4)

            print(f"INFO: Chatbot saved successfully in '{final_path}'.")
            return final_path

        def load_from_file(self, file_location: str, file_name: str = None):
            """
            Loads chatbot state, vocabulary, and datasets from an existing JSON backup file.

            Args:
                file_location (str): Directory path where the JSON file is located.
                file_name (str, optional): Specific JSON filename to load.

            Returns:
                str: The file path of the successfully loaded JSON file.

            Raises:
                ValueError: If file_location is empty or JSON format is invalid.
                FileNotFoundError: If the folder or JSON file does not exist.
            """
            if file_location is None or str(file_location).strip() == "":
                raise ValueError("Parameter 'file_location' should not be empty.")

            directory_path = os.path.abspath(str(file_location))
            if not os.path.isdir(directory_path):
                raise FileNotFoundError(f"Folder not found at '{directory_path}'.")
            if file_name is None or str(file_name).strip() == "":
                all_json_files = [
                    os.path.join(directory_path, current_file)
                    for current_file in os.listdir(directory_path)
                    if str(current_file).lower().endswith(".json")
                ]
                if not all_json_files:
                    raise FileNotFoundError(f"No JSON files found in '{directory_path}'.")
                file_path = max(all_json_files, key=os.path.getmtime)
            else:
                requested_name = self._to_json_filename(file_name)
                file_path = os.path.join(directory_path, requested_name)

            if not os.path.exists(file_path):
                raise FileNotFoundError(f"JSON file not found at '{file_path}'.")

            with open(file_path, "r", encoding="utf-8") as json_file:
                payload = json.load(json_file)

            if not isinstance(payload, dict):
                raise ValueError("Invalid JSON format. Root should be an object.")

            raw_dataset = payload.get("training_dataset", [])
            if not isinstance(raw_dataset, list):
                raise ValueError("Invalid JSON format. 'training_dataset' should be a list.")

            normalized_dataset = []
            for sample in raw_dataset:
                if isinstance(sample, dict):
                    normalized_dataset.append({
                        "input": str(sample.get("input", "")),
                        "output": str(sample.get("output", "")),
                        "if_last_input": sample.get("if_last_input"),
                        "if_last_output": sample.get("if_last_output"),
                    })

            # Reset total starea internă, apoi reconstruim mapările necesare engine-urilor.
            self.parent.total_vocabulary = {}
            self.parent.tokens = []
            self.parent.training_dataset = normalized_dataset
            self.parent.translated_input_and_output_examples = []
            self.parent.input_word_to_output_words = {}
            self.parent.input_word_id_to_output_ids = {}
            self.parent.id_to_word = {}

            self.parent.chatbot_name = str(payload.get("chatbot_name", self.parent.chatbot_name))
            self.parent.chatbot_description = str(payload.get("chatbot_description", self.parent.chatbot_description))
            self.parent.last_user_prompt = str(payload.get("last_user_prompt", ""))
            self.parent.last_bot_output = str(payload.get("last_bot_output", ""))

            raw_history = payload.get("conversation_history", [])
            normalized_history = []
            if isinstance(raw_history, list):
                for turn in raw_history:
                    if not isinstance(turn, dict):
                        continue
                    user_prompt = str(turn.get("user_prompt", ""))
                    bot_output = str(turn.get("bot_output", ""))
                    normalized_history.append({
                        "user_prompt": user_prompt,
                        "bot_output": bot_output,
                        "user_words": [word for word in user_prompt.lower().split() if word],
                        "bot_words": [word for word in bot_output.lower().split() if word],
                        "created_on": str(turn.get("created_on", "")),
                        "created_on_version": str(turn.get("created_on_version", ""))
                    })
            if not normalized_history and (self.parent.last_user_prompt or self.parent.last_bot_output):
                normalized_history.append({
                    "user_prompt": self.parent.last_user_prompt,
                    "bot_output": self.parent.last_bot_output,
                    "user_words": [word for word in str(self.parent.last_user_prompt).lower().split() if word],
                    "bot_words": [word for word in str(self.parent.last_bot_output).lower().split() if word],
                    "created_on": "",
                    "created_on_version": ""
                })
            self.parent.conversation_history = normalized_history
            if normalized_history:
                if not self.parent.last_user_prompt:
                    self.parent.last_user_prompt = str(normalized_history[-1].get("user_prompt", ""))
                if not self.parent.last_bot_output:
                    self.parent.last_bot_output = str(normalized_history[-1].get("bot_output", ""))

            # Rebuild intern pentru a permite reply immediate pe toate engine-urile.
            self.parent.trainer.start()

            print(f"INFO: Chatbot loaded successfully from '{file_path}'.")
            return file_path


    class Datasets:
        def __init__(self, parent):
            """
            Initializes Datasets helper and its language submodules.

            Args:
                parent (Chatbot): The parent chatbot instance.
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

        def add_data(self, training_input_example: str, training_output_example: str, if_last_input: str = None, if_last_output: str = None):
            """
            Adds a training input/output example pair to the dataset.

            Args:
                training_input_example (str): The input training text.
                training_output_example (str): The expected output training text.
                if_last_input (str, optional): Optional conditional previous input.
                if_last_output (str, optional): Optional conditional previous output.
            """
            # Salvăm intrările într-un format compatibil cu versiunile vechi (dict pentru extensibilitate)
            entry = {
                'input': training_input_example,
                'output': training_output_example,
                'if_last_input': if_last_input,
                'if_last_output': if_last_output,
            }
            self.parent.training_dataset.append(entry)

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

    class Train:    
        def __init__(self, parent):
            """
            Initializes the Train helper with a reference to the parent chatbot.

            Args:
                parent (Chatbot): The parent chatbot instance.
            """
            # Salvăm referința către instanța de chatbot
            self.parent = parent

        def add_data(self, training_input_example: str, training_output_example: str, if_last_input: str = None, if_last_output: str = None):
            """
            Adds an input/output example to the training dataset.

            Args:
                training_input_example (str): Input prompt example.
                training_output_example (str): Output response example.
                if_last_input (str, optional): Conditional previous input.
                if_last_output (str, optional): Conditional previous output.
            """
            # Acceptăm și format extins cu condiții opționale
            entry = {
                'input': training_input_example,
                'output': training_output_example,
                'if_last_input': if_last_input,
                'if_last_output': if_last_output,
            }
            self.parent.training_dataset.append(entry)

        def show_dataset(self):
            """
            Prints the current raw training dataset.
            """
            return print(self.parent.training_dataset)

        def start(self, show_total_time_of_training_when_ends: bool=False):
            """
            Processes training data, builds the vocabulary, translates text examples into token IDs, and computes input-to-output word mappings.

            Args:
                show_total_time_of_training_when_ends (bool, optional): Displays the total number of seconds spent training the chatbot. Defaults to False.

            Returns:
                tuple: Total vocabulary dictionary and list of tokens.
            """
            # 1. Transformăm toate cuvintele găsite în exemplele input-output în tokene numerice + le adăugăm la vocabularul chatbot-ului (fiecare număr ce cuvânt înseamnă)
            # Normalizăm intrările: susținem atât vechiul format (tuple/list), cât și dict-urile noi
            timer_start = time.perf_counter()

            for sample in self.parent.training_dataset:
                if isinstance(sample, dict):
                    fields = [sample.get('input', ''), sample.get('output', ''), sample.get('if_last_input', ''), sample.get('if_last_output', '')]
                elif isinstance(sample, (list, tuple)):
                    # tuple vechi: (input, output) or (input, output, if_last_input, if_last_output)
                    fields = list(sample) + [None] * (4 - len(sample))
                else:
                    fields = [str(sample), '', None, None]

                for part in fields:
                    if not part:
                        continue
                    for word in self.parent._tokenize_preserving_new_lines(part):
                        if word not in self.parent.total_vocabulary:
                            self.parent.total_vocabulary[word] = len(self.parent.total_vocabulary) + 1
                            self.parent.tokens.append(self.parent.total_vocabulary[word])

            # 2. Traducem exemplele input-output: string (cuvinte) -> tokens (numere)

            self.input_words = []
            self.output_words = []
            translated = []

            for sample in self.parent.training_dataset:
                if isinstance(sample, dict):
                    inp = str(sample.get('input', ''))
                    out = str(sample.get('output', ''))
                    if_last_in = sample.get('if_last_input')
                    if_last_out = sample.get('if_last_output')
                elif isinstance(sample, (list, tuple)):
                    # suportăm și tuple/list vechi
                    inp = str(sample[0]) if len(sample) > 0 else ''
                    out = str(sample[1]) if len(sample) > 1 else ''
                    if_last_in = sample[2] if len(sample) > 2 else None
                    if_last_out = sample[3] if len(sample) > 3 else None
                else:
                    inp = str(sample)
                    out = ''
                    if_last_in = None
                    if_last_out = None

                # transformăm în id-uri
                inp_tokens = self.parent._tokenize_preserving_new_lines(inp)
                out_tokens = self.parent._tokenize_preserving_new_lines(out)

                inp_ids = [self.parent.total_vocabulary[w] for w in inp_tokens if w in self.parent.total_vocabulary]
                out_ids = [self.parent.total_vocabulary[w] for w in out_tokens if w in self.parent.total_vocabulary]

                self.input_words.append(inp_ids)
                self.output_words.append(out_ids)

                translated.append({
                    'input_ids': inp_ids,
                    'output_ids': out_ids,
                    'if_last_input_words': set(self.parent._tokenize_preserving_new_lines(if_last_in)) if if_last_in else set(),
                    'if_last_output_words': set(self.parent._tokenize_preserving_new_lines(if_last_out)) if if_last_out else set(),
                    'input_words': set(inp_tokens),
                    'output_words': set(out_tokens),
                })

            # stocăm exemplele traduse ca listă de dict-uri pentru acces extins
            self.parent.translated_input_and_output_examples = translated
                        

            # 3. Pentru fiecare cuvânt găsit în input-urile din translated_input_and_output_examples, găsim toate cuvintele posibile pentru fiecare cuvânt din output
            
            # Construim o hartă inversă id -> cuvânt
            id_to_word = {v: k for k, v in self.parent.total_vocabulary.items()}

            # Mapări: cuvânt (string) -> listă de cuvinte (string)
            # și id_cuvânt (int) -> listă de id-uri (int)
            input_word_to_output_words = {}
            input_word_id_to_output_ids = {}

            for ex in self.parent.translated_input_and_output_examples:
                inp_ids = ex.get('input_ids', [])
                out_ids = ex.get('output_ids', [])
                for in_id in inp_ids:
                    input_word_id_to_output_ids.setdefault(in_id, []).extend(out_ids)
                    input_word_to_output_words.setdefault(
                        id_to_word.get(in_id, str(in_id)),
                        []).extend([id_to_word.get(o, str(o)) for o in out_ids])

            # Funcție auxiliară pentru a elimina duplicate păstrând ordinea
            def _unique_preserve(seq):
                seen = set()
                res = []
                for x in seq:
                    if x not in seen:
                        seen.add(x)
                        res.append(x)
                return res

            for k in list(input_word_id_to_output_ids.keys()):
                input_word_id_to_output_ids[k] = _unique_preserve(input_word_id_to_output_ids[k])
            for k in list(input_word_to_output_words.keys()):
                input_word_to_output_words[k] = _unique_preserve(input_word_to_output_words[k])

            # Salvăm pe parent pentru a fi folosite și la răspunsuri
            self.parent.input_word_to_output_words = input_word_to_output_words
            self.parent.input_word_id_to_output_ids = input_word_id_to_output_ids
            self.parent.id_to_word = id_to_word

            if show_total_time_of_training_when_ends == True:
                timer_end = time.perf_counter()
                total_training_seconds = timer_end - timer_start
                print(f"[TIMER] Training completed successfully. The training process took {total_training_seconds:.3f} seconds.")

            return self.parent.total_vocabulary, self.parent.tokens
        
        def show_translated_examples(self, with_print=True):
            """
            Returns or prints translated tokenized examples.

            Args:
                with_print (bool, optional): Whether to print to console. Defaults to True.

            Returns:
                list: Translated dataset examples if with_print is False.
            """
            if with_print:
                return print(self.parent.translated_input_and_output_examples)
            else:
                return self.parent.translated_input_and_output_examples
        
        def show_number_of_examples(self, with_print=True):
            """
            Returns or prints the total number of examples in the training dataset.

            Args:
                with_print (bool, optional): Whether to print to console. Defaults to True.

            Returns:
                int: Count of training examples if with_print is False.
            """
            count = len(getattr(self.parent, "training_dataset", []))
            if with_print:
                return print(count)
            else:
                return count
        
        def show_relationed_output_with_input_words(self, with_print=True):
            """
            Returns or prints the mapping between input words and output words.

            Args:
                with_print (bool, optional): Whether to print to console. Defaults to True.

            Returns:
                dict: Input word to output words dictionary if with_print is False.
            """
            if with_print:
                return print(self.parent.input_word_to_output_words)
            else:
                return self.parent.input_word_to_output_words
        
        def show_relationed_output_with_input_ids(self, with_print=True):
            """
            Returns or prints the mapping between input token IDs and output token IDs.

            Args:
                with_print (bool, optional): Whether to print to console. Defaults to True.

            Returns:
                dict: Input ID to output IDs dictionary if with_print is False.
            """
            if with_print:
                return print(self.parent.input_word_id_to_output_ids)
            else:
                return self.parent.input_word_id_to_output_ids

    class Utils:
        def __init__(self, parent):
            """
            Initializes Utils with a reference to the parent Chatbot.

            Args:
                parent (Chatbot): The parent chatbot instance.
            """
            self.parent = parent

        def _get_vocab_and_reverse(self):
            vocab = getattr(self.parent, "total_vocabulary", None) or {}
            id_to_word = getattr(self.parent, "id_to_word", None)
            if not id_to_word and vocab:
                id_to_word = {token_id: word for word, token_id in vocab.items()}
            return vocab, (id_to_word or {})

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
                list | str | None: Translated token IDs or decoded text if `with_print=False`.
            """
            mode = input_type.lower()
            vocab, index_to_word = self._get_vocab_and_reverse()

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

                tokenized = self.parent._tokenize_preserving_new_lines(text)

                try:
                    tokens = [vocab[tok] for tok in tokenized]
                except KeyError as exc:
                    print(f"[TRANSLATOR] ERROR: Missing token in vocabulary: {exc}")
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
                            print(
                                f"[TRANSLATOR] ERROR: Only integers are required here, "
                                f"with the exception of separators such as ',' and '{sep}'"
                            )
                            return
                    else:
                        try:
                            tokens = [int(part.strip()) for part in cleaned.split(sep) if part.strip()]
                        except ValueError:
                            print(
                                f"[TRANSLATOR] ERROR: Only integers are required here, "
                                f"with the exception of separators such as ',' and '{sep}'"
                            )
                            return
                else:
                    tokens = [int(tok) for tok in for_translate]

                try:
                    words = [index_to_word[tok] for tok in tokens]
                except KeyError as exc:
                    print(f"[TRANSLATOR] ERROR: Unknown token ID in vocabulary: {exc}")
                    return

                decoded = self.parent._decode_new_lines(" ".join(words), new_lines_system=True)

                if with_print:
                    print(decoded)
                    return
                return decoded

            raise ValueError(f"Unsupported input_type: {input_type!r}")

        def search_in_vocabulary(self, item: str, with_print: bool = True):
            """
            Searches for a specific token (string) in the chatbot's vocabulary and returns its index.

            Args:
                item (str): The character, sub-word, or word (depending on how the vocabulary was tokenized)
                    to be searched for, along with the index indicating its location within the vocabulary.
                with_print (bool, optional): Whether to print to console. Defaults to True.

            Returns:
                int | str | None: The token ID/index of the item within the vocabulary.
                    If the item does not exist in the vocabulary, a string is returned when `with_print=False`.
            """
            vocab, _ = self._get_vocab_and_reverse()

            if item not in vocab:
                msg = f"[SEARCHER] This string ('{item}') does not exist in the chatbot's vocabulary."
                if with_print:
                    print(msg)
                    return
                return msg

            token_id = vocab[item]
            if with_print:
                print(token_id)
                return
            return token_id

        def is_on_vocabulary(self, text: str, with_print: bool = True):
            """
            Check whether the chatbot can generate a specific combination of letters, spaces, and numbers,
            by verifying it against its current vocabulary.

            Args:
                text (str): The verifiable text can be generated by the chatbot in that specific format, without filters.
                with_print (bool, optional): Whether to print to console. Defaults to True.

            Returns:
                bool | None: The answer to the question "Can the chatbot generate this text in a direct manner?", `True` or `False`, if `with_print=False`.
            """
            vocab, _ = self._get_vocab_and_reverse()

            if not text:
                if with_print:
                    print(True)
                    return
                return True

            encoded_text = self.parent._encode_new_lines(text)
            n = len(encoded_text)
            max_token_len = max((len(token) for token in vocab), default=0)
            if max_token_len == 0:
                if with_print:
                    print(False)
                    return
                return False

            # dp[i] = True dacă prefixul encoded_text[:i] se poate forma din vocabular
            dp = [False] * (n + 1)
            dp[0] = True

            for i in range(1, n + 1):
                start = max(0, i - max_token_len)
                for j in range(start, i):
                    if dp[j] and encoded_text[j:i] in vocab:
                        dp[i] = True
                        break

            if with_print:
                print(dp[n])
                return
            return dp[n]
        
    def show_basic_specs(self):
        """
        Displays basic specifications of the chatbot, including total training examples and vocabulary length.
        """
        print("total training examples: " + str(self.trainer.show_number_of_examples(with_print=False)))
        
        print("total vocabulary length: " + str(len(self.total_vocabulary)))
    
    def _choose_by_temperature(self, candidates, temp):
        """Helper method for temperature-based sampling of candidates"""
        import random
        import math
        
        if not candidates:
            return None
        try:
            t = float(temp)
        except Exception:
            t = 0.0
        if t <= 0.0:
            best = max(candidates, key=lambda x: x[0])
            return best[1]
        
        scores = [c[0] for c in candidates]
        max_score = max(scores)
        exps = [math.exp((s - max_score) / t) for s in scores]
        ssum = sum(exps)
        if ssum <= 0:
            return candidates[0][1]
        probs = [e / ssum for e in exps]
        idx = random.choices(range(len(candidates)), weights=probs, k=1)[0]
        return candidates[idx][1]
    
    def _thinking(self, message: str, show_thinking: bool, allow_long_text_thinking: bool):
        """Helper method to print thinking messages"""
        if not show_thinking:
            return
        msg = str(message)
        if allow_long_text_thinking:
            print(f"[THINKING] {msg}")
        else:
            short = msg.splitlines()[0] if msg else ""
            if len(short) > 180:
                short = short[:177] + "..."
            print(f"[THINKING] {short}")
    
    def _debug(self, category: str, message: str, show_debug: bool):
        """Helper method to print debug messages"""
        if not show_debug:
            return
        print(f"[DEBUG] {category}: {message}")
    
    def _stop_thinking(self, show_thinking: bool):
        """Helper method to end thinking output"""
        if show_thinking:
            print("[STOP THINKING]")
            print("---")

    def _encode_new_lines(self, text):
        """
        Encodes newline characters and tags into internal tokens for preservation during processing.

        Args:
            text (str): The input text containing newlines.

        Returns:
            str: Text with encoded newline tokens.
"""
        value = "" if text is None else str(text)
        value = value.replace("\r\n", "\n").replace("\r", "\n")
        value = value.replace("[NEW LINE]", f" {self._new_line_token} ")
        value = value.replace("\n", f" {self._new_line_token} ")
        return value

    def _tokenize_preserving_new_lines(self, text):
        """
        Tokenizes input text while preserving newline tokens.

        Args:
            text (str): The input text to tokenize.

        Returns:
            list: List of extracted tokens/words.
        """

        return [token for token in self._encode_new_lines(text).split() if token]

    def _decode_new_lines(self, text, new_lines_system: bool = True):
        """
        Decodes internal newline tokens back into standard system newlines or spaces.

        Args:
            text (str): Text containing internal newline tokens.
            new_lines_system (bool, optional): Whether to convert to real newlines. Defaults to True.

        Returns:
            str: Decoded text.
        """

        value = "" if text is None else str(text)
        value = value.replace("[NEW LINE]", self._new_line_token)
        if new_lines_system:
            value = value.replace(self._new_line_token, "\n")
            value = re.sub(r"[ \t]*\n[ \t]*", "\n", value)
            return value
        value = value.replace(self._new_line_token, " ")
        value = value.replace("\n", " ")
        return re.sub(r"\s+", " ", value).strip()

    def _strip_diacritics_for_censorship(self, text):
        """
        Strips diacritics from text to normalize words for censorship checks.

        Args:
            text (str): Input text containing diacritics.

        Returns:
            str: Normalized lowercase text without diacritics.
        """

        return ''.join(
            ch for ch in unicodedata.normalize('NFKD', str(text))
            if not unicodedata.combining(ch)
        ).lower()

    def _apply_censored_words(self, text, censored_words=None):
        """
        Applies word censorship replacements to the generated text.

        Args:
            text (str): The text to censor.
            censored_words (dict, optional): Dictionary mapping forbidden words to replacements.

        Returns:
            str: Censored text.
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

    def reset(self):
        """
        Resets the chatbot state, clearing vocabulary, training dataset, history, and metadata.
        """
        self.total_vocabulary = {}
        self.training_dataset = []
        self.tokens = []
        self.chatbot_name = "Chatbot"
        self.chatbot_description = "This chatbot does not yet have a description."

        self.translated_input_and_output_examples = []
        self.last_user_prompt = ""
        self.last_bot_output = ""
        self.conversation_history = []

    def _normalize_memory_limit(self, max_inflenced_memory=3):
        """
        Normalizes the maximum influenced conversation memory limit.

        Args:
            max_inflenced_memory (int, optional): The raw memory limit value. Defaults to 3.

        Returns:
            int: Valid non-negative integer memory limit.
        """
        try:
            memory_limit = int(max_inflenced_memory)
        except Exception:
            memory_limit = 3
        return max(0, memory_limit)

    def _get_recent_conversation_turns(self, max_inflenced_memory=3):
        """
        Retrieves recent conversation turns from memory history.

        Args:
            max_inflenced_memory (int, optional): Number of recent turns to retrieve. Defaults to 3.

        Returns:
            list: List of recent conversation turn dictionaries.
        """
        memory_limit = self._normalize_memory_limit(max_inflenced_memory)
        history = getattr(self, "conversation_history", []) or []
        if memory_limit <= 0:
            return []
        if history:
            return history[-memory_limit:]

        last_user = str(getattr(self, "last_user_prompt", "") or "")
        last_bot = str(getattr(self, "last_bot_output", "") or "")
        if last_user or last_bot:
            return [{
                "user_prompt": last_user,
                "bot_output": last_bot,
                "user_words": [word for word in last_user.lower().split() if word],
                "bot_words": [word for word in last_bot.lower().split() if word],
                "created_on": "",
            }]

        return []

    def _get_recent_conversation_words(self, max_inflenced_memory=3):
        """
        Extracts words from recent conversation turns for context weighting.

        Args:
            max_inflenced_memory (int, optional): Memory limit of turns to consider. Defaults to 3.

        Returns:
            tuple: Lists of user words and bot words from recent history.
        """
        recent_turns = self._get_recent_conversation_turns(max_inflenced_memory)
        user_words = []
        bot_words = []

        if recent_turns:
            for turn in recent_turns:
                if not isinstance(turn, dict):
                    continue
                user_words.extend([
                    str(word) for word in turn.get("user_words", [])
                    if str(word).strip()
                ])
                bot_words.extend([
                    str(word) for word in turn.get("bot_words", [])
                    if str(word).strip()
                ])
        else:
            last_user = str(getattr(self, "last_user_prompt", "") or "")
            last_bot = str(getattr(self, "last_bot_output", "") or "")
            user_words = [word for word in last_user.lower().split() if word]
            bot_words = [word for word in last_bot.lower().split() if word]

        return user_words, bot_words
    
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

    def _remember_conversation_turn(self, user_prompt, bot_output, with_memory: bool = True):
        """
        Records a new conversation turn into history and updates last prompt/output states.

        Args:
            user_prompt (str): The user's input prompt.
            bot_output (str): The bot's generated response.
            with_memory (bool, optional): Whether to store the turn. Defaults to True.
        """
        if not with_memory:
            return

        if not hasattr(self, "conversation_history") or self.conversation_history is None:
            self.conversation_history = []

        user_text = "" if user_prompt is None else str(user_prompt)
        bot_text = "" if bot_output is None else str(bot_output)
        entry = {
            "user_prompt": user_text,
            "bot_output": bot_text,
            "user_words": [word for word in user_text.lower().split() if word],
            "bot_words": [word for word in bot_text.lower().split() if word],
            "created_on": datetime.now().isoformat(timespec="seconds"),
        }
        self.conversation_history.append(entry)

        self.last_user_prompt = user_text
        self.last_bot_output = bot_text

    def reply_at(
            self, 
            prompt: str, 
            engine_name="modern", 
            sensitivity: int = 1, 
            with_memory: bool = True, 
            max_inflenced_memory: int = 3,
            fallback_language="english", 
            fallback_empty_string_message="", 
            fallback_no_understanded_message="", 
            fallback_not_sure_message="", 
            temperature: float = 0.0,
            show_thinking=False,
            allow_long_text_thinking=True,
            show_debug=False,
            new_lines_system: bool = True,
            censored_words: dict = {},
            show_total_time_of_generating_when_ends: bool = False,
            translate_mode=False,
            prompt_language="en",
            translate_input_in="en",
            translate_output_in="es"):
        """
        Generates a reply from the chatbot based on a user prompt using a specified engine.

        Args:
            prompt (str): The input text from the user.
            engine_name (str, optional): The engine to use ('modern', 'stable', 'chaos', etc.). Defaults to "modern".
            sensitivity (int, optional): Response sensitivity level. Defaults to 1.
            with_memory (bool, optional): Whether to record conversation memory. Defaults to True.
            max_inflenced_memory (int, optional): Number of past turns influencing context. Defaults to 3.
            fallback_language (string, optional): Language for fallbacks. Defaults to "english".
            fallback_empty_string_message (str, optional): Message when prompt is empty.
            fallback_no_understanded_message (str, optional): Message when input is not understood.
            fallback_not_sure_message (str, optional): Message when unsure.
            temperature (float, optional): Sampling temperature. Defaults to 0.0.
            show_thinking (bool, optional): Print thinking steps. Defaults to False.
            allow_long_text_thinking (bool, optional): Allow full thinking output. Defaults to True.
            show_debug (bool, optional): Print debug logs. Defaults to False.
            new_lines_system (bool, optional): Preserve system newlines. Defaults to True.
            censored_words (dict, optional): Dictionary of words to censor.
            show_total_time_of_generating_when_ends (bool, optional): Displays the total number of seconds spent generating a response. Defaults to False.
            translate_mode (bool, optional): Enable translation mode so that the chatbot can understand you or speak directly in your language, if available. Make sure to adjust the `prompt_language`/`translate_input_in`/`translate_output_in` parameters accordingly, based on your needs. Defaults to False.
            prompt_language (str, optional): Specify the language in which the prompt is written. This is necessary so that the translator knows the source language of the prompt, allowing it to be translated into the language set in the `translate_input_in` parameter. Defaults to 'en'
            translate_input_in (str, optional): Configure the translator to translate your prompt into a specific language, so that the chatbot can understand you even if you don't speak its language. Defaults to 'en'
            translate_output_in (str, optional): Configure the translator to translate the chatbot's response into a specific language, so that you can understand what the chatbot is saying, even if the chatbot does not know your language. Defaults to 'es'
        Returns:
            str: The generated chatbot response.
        """
        # Convertire parametru 'temperature', pentru a fi compatibil cu logica engine-urilor
        import math
        import random
        
        if translate_mode:
            self._ensure_argos_package(prompt_language, translate_input_in, index_updated=True)
            self._ensure_argos_package(translate_input_in, translate_output_in, index_updated=True)
            argostranslate.package.update_package_index()
            

        def _choose_by_temperature(candidates, temp):
            """
            Helper method for temperature-based sampling of candidate responses.

            Args:
                candidates (list): List of candidate tuples or scores.
                temp (float): Temperature value for sampling randomness.

            Returns:
                Any: The selected candidate based on temperature probability.
            """

            # candidates: list of (score, response_obj)
            if not candidates:
                return None
            # deterministic if temp is None or 0.0
            try:
                t = float(temp)
            except Exception:
                t = 0.0
            if t <= 0.0:
                # choose max score (stable behaviour)
                best = max(candidates, key=lambda x: x[0])
                return best[1]

            # convert scores into probabilities via softmax(score / temp)
            scores = [c[0] for c in candidates]
            # numerical stability: subtract max
            max_score = max(scores)
            exps = [math.exp((s - max_score) / t) for s in scores]
            ssum = sum(exps)
            if ssum <= 0:
                return candidates[0][1]
            probs = [e / ssum for e in exps]
            idx = random.choices(range(len(candidates)), weights=probs, k=1)[0]
            return candidates[idx][1]

        def _thinking(message: str):
            """
            Helper method to print thinking messages to the console during generation.

            Args:
                message (str): The thinking process message.
                show_thinking (bool): Flag indicating whether to show thinking.
                allow_long_text_thinking (bool): Flag indicating whether to allow long thinking text.
            """

            if not show_thinking:
                return
            msg = str(message)
            if allow_long_text_thinking:
                print(f"[THINKING] {msg}")
            else:
                short = msg.splitlines()[0] if msg else ""
                if len(short) > 180:
                    short = short[:177] + "..."
                print(f"[THINKING] {short}")

        def _debug(category: str, message: str, show_debug: bool):
            """
            Helper method to print debug messages to the console.

            Args:
                category (str): The debug category.
                message (str): The debug message.
                show_debug (bool): Flag indicating whether to show debug messages.
            """

            if not show_debug:
                return
            print(f"[DEBUG] {category}: {message}")

        def _stop_thinking():
            """
            Helper method to end the thinking output sequence in the console.

            Args:
                show_thinking (bool): Flag indicating whether thinking was active.
            """

            if show_thinking:
                print("[STOP THINKING]")
                print("---")

        if show_debug and show_thinking:
            from .errors import SameNotAllowedError
            raise SameNotAllowedError("The parameters 'show_debug' and 'show_thinking' should not have the value 'True' at the same time. Please set one of the parameters mentioned to the value 'False' and try again.")
        if show_thinking == True:
            print("---\n")
            print("[START THINKING] \n\n")
        
        if show_debug == True:
            print("---\n")
            print("[START DEBUG] \n\n")

        timer_start = time.perf_counter()

        if engine_name.lower() == "stable":
            
            from .Reply_Engines import stable

            try:
                if translate_mode and prompt_language != translate_input_in:
                    prompt = argostranslate.translate.translate(prompt, prompt_language, translate_input_in)

                result = stable.use_engine(self, 
                    prompt=prompt, 
                    sensitivity=sensitivity, 
                    with_memory=with_memory, 
                    max_inflenced_memory=max_inflenced_memory,
                    new_lines_system=new_lines_system,
                    fallback_language=fallback_language, 
                    fallback_empty_string_message=fallback_empty_string_message, 
                    fallback_no_understanded_message=fallback_no_understanded_message, 
                    fallback_not_sure_message=fallback_not_sure_message, 
                    temperature=temperature,
                    show_thinking=show_thinking,
                    allow_long_text_thinking=allow_long_text_thinking,
                    show_debug=show_debug
                )
                result = self._decode_new_lines(result, new_lines_system=new_lines_system)
                result = self._apply_censored_words(result, censored_words=censored_words)
                self._remember_conversation_turn(prompt, result, with_memory=with_memory)
                
                if translate_mode and translate_input_in != translate_output_in:
                    result = argostranslate.translate.translate(result, translate_input_in, translate_output_in)

                if show_total_time_of_generating_when_ends == True:
                    timer_end = time.perf_counter()
                    print(f"[TIMER] Response generated successfully. The generation process took {timer_end - timer_start:.3f} seconds.")
                return result
            
            except Exception as e:
                raise("An error occurred: {e}")


        elif engine_name.lower() == "chaos":
            from .Reply_Engines import chaos

            try:
                if translate_mode and prompt_language != translate_input_in:
                    prompt = argostranslate.translate.translate(prompt, prompt_language, translate_input_in)

                result = chaos.use_engine(self, 
                    prompt=prompt, 
                    sensitivity=sensitivity, 
                    with_memory=with_memory, 
                    max_inflenced_memory=max_inflenced_memory,
                    new_lines_system=new_lines_system,
                    fallback_language=fallback_language, 
                    fallback_empty_string_message=fallback_empty_string_message, 
                    fallback_no_understanded_message=fallback_no_understanded_message, 
                    fallback_not_sure_message=fallback_not_sure_message, 
                    temperature=temperature,
                    show_thinking=show_thinking,
                    allow_long_text_thinking=allow_long_text_thinking,
                    show_debug=show_debug
                )
                result = self._decode_new_lines(result, new_lines_system=new_lines_system)
                result = self._apply_censored_words(result, censored_words=censored_words)
                self._remember_conversation_turn(prompt, result, with_memory=with_memory)

                if translate_mode and translate_input_in != translate_output_in:
                    result = argostranslate.translate.translate(result, translate_input_in, translate_output_in)

                if show_total_time_of_generating_when_ends == True:
                    timer_end = time.perf_counter()
                    print(f"[TIMER] Response generated successfully. The generation process took {timer_end - timer_start:.3f} seconds.")
                return result
            
            except Exception as e:
                raise("An error occurred: {e}")

        elif engine_name.lower() == "modern":
            from .Reply_Engines import modern

            try:
                if translate_mode and prompt_language != translate_input_in:
                    prompt = argostranslate.translate.translate(prompt, prompt_language, translate_input_in)

                result = modern.use_engine(self, 
                    prompt=prompt, 
                    sensitivity=sensitivity, 
                    with_memory=with_memory, 
                    max_inflenced_memory=max_inflenced_memory,
                    new_lines_system=new_lines_system,
                    fallback_language=fallback_language, 
                    fallback_empty_string_message=fallback_empty_string_message, 
                    fallback_no_understanded_message=fallback_no_understanded_message, 
                    fallback_not_sure_message=fallback_not_sure_message, 
                    temperature=temperature,
                    show_thinking=show_thinking,
                    allow_long_text_thinking=allow_long_text_thinking,
                    show_debug=show_debug
                )
                result = self._decode_new_lines(result, new_lines_system=new_lines_system)
                result = self._apply_censored_words(result, censored_words=censored_words)
                self._remember_conversation_turn(prompt, result, with_memory=with_memory)

                if translate_mode and translate_input_in != translate_output_in:
                    result = argostranslate.translate.translate(result, translate_input_in, translate_output_in)

                if show_total_time_of_generating_when_ends == True:
                    timer_end = time.perf_counter()
                    print(f"[TIMER] Response generated successfully. The generation process took {timer_end - timer_start:.3f} seconds.")
                return result
            
            except Exception as e:
                raise("An error occurred: {e}")

        elif engine_name.lower() == "optimized":
            from .Reply_Engines import optimized

            try:
                if translate_mode and prompt_language != translate_input_in:
                    prompt = argostranslate.translate.translate(prompt, prompt_language, translate_input_in)

                result = optimized.use_engine(self, 
                    prompt=prompt, 
                    sensitivity=sensitivity, 
                    with_memory=with_memory, 
                    max_inflenced_memory=max_inflenced_memory,
                    new_lines_system=new_lines_system,
                    fallback_language=fallback_language, 
                    fallback_empty_string_message=fallback_empty_string_message, 
                    fallback_no_understanded_message=fallback_no_understanded_message, 
                    fallback_not_sure_message=fallback_not_sure_message, 
                    temperature=temperature,
                    show_thinking=show_thinking,
                    allow_long_text_thinking=allow_long_text_thinking,
                    show_debug=show_debug
                )
                result = self._decode_new_lines(result, new_lines_system=new_lines_system)
                result = self._apply_censored_words(result, censored_words=censored_words)
                self._remember_conversation_turn(prompt, result, with_memory=with_memory)

                if translate_mode and translate_input_in != translate_output_in:
                    result = argostranslate.translate.translate(result, translate_input_in, translate_output_in)

                if show_total_time_of_generating_when_ends == True:
                    timer_end = time.perf_counter()
                    print(f"[TIMER] Response generated successfully. The generation process took {timer_end - timer_start:.3f} seconds.")
                return result
            
            except Exception as e:
                raise("An error occurred: {e}")
            
        elif engine_name.lower() == "unsmarty":
            from .Reply_Engines import unsmarty

            try:
                if translate_mode and prompt_language != translate_input_in:
                    prompt = argostranslate.translate.translate(prompt, prompt_language, translate_input_in)

                result = unsmarty.use_engine(self, 
                    prompt=prompt, 
                    sensitivity=sensitivity, 
                    with_memory=with_memory, 
                    max_inflenced_memory=max_inflenced_memory,
                    new_lines_system=new_lines_system,
                    fallback_language=fallback_language, 
                    fallback_empty_string_message=fallback_empty_string_message, 
                    fallback_no_understanded_message=fallback_no_understanded_message, 
                    fallback_not_sure_message=fallback_not_sure_message, 
                    temperature=temperature,
                    show_thinking=show_thinking,
                    allow_long_text_thinking=allow_long_text_thinking,
                    show_debug=show_debug
                )
                result = self._decode_new_lines(result, new_lines_system=new_lines_system)
                result = self._apply_censored_words(result, censored_words=censored_words)
                self._remember_conversation_turn(prompt, result, with_memory=with_memory)

                
                if translate_mode and translate_input_in != translate_output_in:
                    result = argostranslate.translate.translate(result, translate_input_in, translate_output_in)


                if show_total_time_of_generating_when_ends == True:
                    timer_end = time.perf_counter()
                    print(f"[TIMER] Response generated successfully. The generation process took {timer_end - timer_start:.3f} seconds.")
                return result
            
            except Exception as e:
                raise("An error occurred: {e}")


    def reply_with_audio(self, prompt, engine_name="modern", sensitivity: int = 1, with_memory: bool = True, max_inflenced_memory: int = 3, fallback_language="english", fallback_empty_string_message="", fallback_no_understanded_message="", fallback_not_sure_message="", temperature: float = 0.0, show_thinking=False, allow_long_text_thinking=True, show_debug=False, new_lines_system: bool = True, censored_words: dict = {}, show_total_time_of_generating_when_ends: bool = False,
                         audio_engine="gTTS", audio_language='en', elevenlabs_voice_id="21m00Tcm4TlvDq8ikWAM", elevenlabs_api_key="", elevenlabs_model_id="eleven_multilingual_v2"):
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

        # Text generat de chatbot, salvat într-o variabilă
        text = self.reply_at(
            prompt=prompt,
            engine_name=engine_name,
            sensitivity=sensitivity,
            with_memory=with_memory,
            max_inflenced_memory=max_inflenced_memory,
            new_lines_system=new_lines_system,
            temperature=temperature,
            fallback_language=fallback_language,
            fallback_empty_string_message=fallback_empty_string_message,
            fallback_no_understanded_message=fallback_no_understanded_message,
            fallback_not_sure_message=fallback_not_sure_message,
            show_thinking=show_thinking,
            allow_long_text_thinking=allow_long_text_thinking,
            show_debug=show_debug,
            censored_words=censored_words,
            show_total_time_of_generating_when_ends=show_total_time_of_generating_when_ends
        )

        speak(
            text_to_procces=text,
            engine=audio_engine,
            language=audio_language,
            elevenlabs_api_key=elevenlabs_api_key,
            elevenlabs_model_id=elevenlabs_model_id,
            elevenlabs_voice_id=elevenlabs_voice_id
        )

        return text