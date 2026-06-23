"""Core playback state machine: state, current index, timer, error recovery."""
from __future__ import annotations
import logging
from enum import Enum, auto
from pathlib import Path
from typing import List, Optional
from PySide6.QtCore import QObject, QTimer, Signal

log = logging.getLogger(__name__)

MIN_INTERVAL = 1
MAX_INTERVAL = 3600
MAX_SKIP_PER_TICK = 10  # cap on consecutive skip attempts per tick


class State(Enum):
    STOPPED = auto()
    PLAYING = auto()
    PAUSED = auto()


class PlaybackController(QObject):
    indexChanged = Signal(int)
    stateChanged = Signal(State)
    errorOccurred = Signal(str)
    tick = Signal()  # emitted when current image should advance

    def __init__(self, cache, parent=None):
        super().__init__(parent)
        self._cache = cache
        self._playlist: List[Path] = []
        self._index: int = 0
        self._state: State = State.STOPPED
        self._interval: int = 3

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._on_tick)

    # ----- state accessors -----
    @property
    def state(self) -> State:
        return self._state

    @property
    def current_index(self) -> int:
        return self._index

    @property
    def interval_seconds(self) -> int:
        return self._interval

    @property
    def playlist(self) -> List[Path]:
        return list(self._playlist)

    @property
    def current_path(self) -> Optional[Path]:
        if not self._playlist:
            return None
        return self._playlist[self._index]

    # ----- configuration -----
    def set_playlist(self, paths: List[Path]) -> None:
        self._playlist = list(paths)
        self._index = 0
        self._cache.clear()
        self.indexChanged.emit(self._index)

    def set_interval(self, seconds: int) -> None:
        self._interval = max(MIN_INTERVAL, min(MAX_INTERVAL, int(seconds)))

    def set_last_index(self, idx: int) -> None:
        if not self._playlist:
            self._index = 0
        else:
            self._index = max(0, min(len(self._playlist) - 1, int(idx)))
        self.indexChanged.emit(self._index)

    # ----- control -----
    def play(self) -> None:
        if not self._playlist:
            return
        self._set_state(State.PLAYING)
        self._start_timer()

    def pause(self) -> None:
        if self._state == State.PLAYING:
            self._timer.stop()
            self._set_state(State.PAUSED)

    def stop(self) -> None:
        self._timer.stop()
        self._index = 0
        self._cache.clear()
        self._set_state(State.STOPPED)
        self.indexChanged.emit(self._index)

    def next(self) -> None:
        if not self._playlist:
            return
        self._index = (self._index + 1) % len(self._playlist)
        self.indexChanged.emit(self._index)

    def prev(self) -> None:
        if not self._playlist:
            return
        self._index = (self._index - 1) % len(self._playlist)
        self.indexChanged.emit(self._index)

    def current_pixmap(self):
        """Return current QPixmap from cache; skip missing/corrupt on failure."""
        if not self._playlist:
            return None
        for _ in range(MAX_SKIP_PER_TICK):
            path = self._playlist[self._index]
            try:
                return self._cache.get(path)
            except Exception as e:
                log.warning("Skipping %s: %s", path, e)
                self.errorOccurred.emit(f"Skipped {path.name}: {e}")
                self._index = (self._index + 1) % len(self._playlist)
                self.indexChanged.emit(self._index)
        log.error("Too many consecutive skip failures; stopping")
        self.stop()
        return None

    # ----- internals -----
    def _set_state(self, state: State) -> None:
        if state != self._state:
            self._state = state
            self.stateChanged.emit(state)

    def _start_timer(self) -> None:
        self._timer.start(self._interval * 1000)

    def _on_tick(self) -> None:
        self.next()
        if self._state == State.PLAYING:
            self._start_timer()
