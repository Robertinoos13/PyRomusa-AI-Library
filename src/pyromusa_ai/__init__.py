import sys
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    # Fallback pentru versiuni Python mai învechite
    import io
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    except Exception:
        pass


__version__ = "0.12.0"

from .Chatbot import Chatbot
from .RealChatbot import RealChatbot

__all__ = ["Chatbot", "RealChatbot"]
