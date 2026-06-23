"""Application: wires together ConfigStore, PlaybackController, ConfigWindow, SlideshowWindow."""
from __future__ import annotations
import logging
import sys
from PySide6.QtWidgets import QApplication
from slideshow.config import Config
from slideshow.config_store import ConfigStore
from slideshow.image_cache import ImageCache
from slideshow.image_loader import ImageLoader
from slideshow.controller import PlaybackController
from slideshow.config_window import ConfigWindow
from slideshow.slideshow_window import SlideshowWindow
from slideshow.logger import configure_logging

log = logging.getLogger(__name__)


class App:
    def __init__(self):
        configure_logging()
        self.qapp = QApplication.instance() or QApplication(sys.argv)
        self.qapp.setApplicationName("PictureSlideshow")
        self.qapp.setQuitOnLastWindowClosed(False)

        self._store = ConfigStore()
        self._config = self._store.load()

        self._loader = ImageLoader()
        self._cache = ImageCache(capacity=3, loader=self._loader.load)
        self._controller = PlaybackController(cache=self._cache)
        self._controller.set_playlist(self._config.playlist)
        self._controller.set_interval(self._config.interval_seconds)
        self._controller.set_last_index(self._config.last_index)
        self._controller.stateChanged.connect(self._on_state_changed)
        self._controller.indexChanged.connect(self._on_index_changed)

        self._config_window = ConfigWindow(
            controller=self._controller,
            config_store=self._store,
            config=self._config,
            on_start_playback=self._start_playback,
        )
        self._slideshow_window = SlideshowWindow(controller=self._controller)
        # Listen to `exited` (user pressed ESC/Q/双击/退出按钮) NOT `destroyed`
        # because hide() does not emit destroyed. Otherwise ConfigWindow
        # would never reappear after user exits fullscreen.
        self._slideshow_window.exited.connect(self._on_slideshow_closed)

    def run(self) -> int:
        if not self._config.playlist:
            log.info("No playlist; showing config window")
            self._config_window.show()
        else:
            log.info("Restoring %d images, starting at index %d",
                     len(self._config.playlist), self._config.last_index)
            self._start_playback()
        return self.qapp.exec()

    def _start_playback(self) -> None:
        self._config_window.hide()
        self._controller.set_playlist(self._config.playlist)
        self._controller.set_last_index(self._config.last_index)
        self._controller.play()
        self._slideshow_window.show_fullscreen()

    def _on_slideshow_closed(self) -> None:
        log.info("Slideshow closed; returning to config window")
        self._controller.stop()
        self._config.last_index = 0
        self._store.save(self._config)
        self._config_window.show()

    def _on_state_changed(self, state) -> None:
        log.debug("State changed: %s", state)

    def _on_index_changed(self, idx: int) -> None:
        self._config.last_index = idx


def main() -> int:
    app = App()
    return app.run()


if __name__ == "__main__":
    sys.exit(main())
