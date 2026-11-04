"""
Anki Generator Package for Web Tech Notes.
"""
from .model import create_web_tech_model, WEB_TECH_MODEL_ID
from .cards_javascript import JAVASCRIPT_CARDS
from .cards_typescript import TYPESCRIPT_CARDS
from .cards_react import REACT_CARDS
from .cards_backend import BACKEND_CARDS

ALL_CARDS = {
    "javascript": JAVASCRIPT_CARDS,
    "typescript": TYPESCRIPT_CARDS,
    "react": REACT_CARDS,
    "backend": BACKEND_CARDS,
}
