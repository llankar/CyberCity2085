from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from game.gamestate import GameState

DEFAULT_SAVE_PATH = Path("savegame.json")
SAVE_SLOT_COUNT = 5


@dataclass(frozen=True)
class SaveSystemResult:
    ok: bool
    message: str


class SaveSystem:
    """Small save-slot service for JSON campaign persistence."""

    @staticmethod
    def slot_path(slot: int) -> Path:
        if not 1 <= slot <= SAVE_SLOT_COUNT:
            raise ValueError(f"Save slot must be between 1 and {SAVE_SLOT_COUNT}.")
        return Path("saves") / f"slot_{slot}.json"

    @staticmethod
    def save_game(game_state: GameState, path: Path | str = DEFAULT_SAVE_PATH) -> SaveSystemResult:
        save_path = Path(path)
        try:
            save_path.parent.mkdir(parents=True, exist_ok=True)
            game_state.save(str(save_path))
        except (OSError, TypeError, ValueError):
            return SaveSystemResult(False, f"Campaign could not be saved to {save_path}.")
        return SaveSystemResult(True, f"Campaign saved to {save_path}.")

    @staticmethod
    def load_game(path: Path | str = DEFAULT_SAVE_PATH) -> tuple[GameState | None, SaveSystemResult]:
        save_path = Path(path)
        try:
            game_state = GameState.load(str(save_path))
        except FileNotFoundError:
            return None, SaveSystemResult(False, f"No save file at {save_path}.")
        except OSError:
            return None, SaveSystemResult(False, f"Campaign save could not be read at {save_path}.")
        except (AttributeError, KeyError, TypeError, ValueError, OverflowError):
            return None, SaveSystemResult(False, f"Invalid campaign save at {save_path}.")
        return game_state, SaveSystemResult(True, f"Campaign loaded from {save_path}.")
