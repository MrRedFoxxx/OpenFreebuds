"""
Tiny animated-image widget for OpenFreebuds.

Plays a pre-rendered animation (animated WebP, produced by scripts/lottie_to_webp.py)
through QMovie, so no extra runtime dependency and no QML stack is needed:
Qt 6.9+ has no QtLottieAnimation module, but QMovie plays animated WebP natively.

Typical use inside a popup card:

    view = LottieView(assets_path / "lottie" / "noise_on.webp", size=72)
    layout.addWidget(view, alignment=Qt.AlignmentFlag.AlignHCenter)
    view.start()
"""
from pathlib import Path

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QMovie
from PyQt6.QtWidgets import QLabel, QWidget


class LottieView(QLabel):
    def __init__(
            self,
            path: str | Path,
            size: int | tuple[int, int] | None = None,
            loop: bool = True,
            parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self._movie: QMovie | None = None
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("background: transparent;")

        if size is not None:
            if isinstance(size, int):
                self.setFixedSize(QSize(size, size))
            else:
                self.setFixedSize(QSize(size[0], size[1]))

        self.load(path, loop)

    def load(self, path: str | Path, loop: bool = True) -> bool:
        self.stop()
        movie = QMovie(str(path))
        if not movie.isValid():
            # missing or unsupported asset: keep the widget, just stay empty
            self._movie = None
            return False

        movie.setCacheMode(QMovie.CacheMode.CacheAll)
        if not loop:
            # QMovie has no loop setter: stop it once the file's own loop ends
            movie.finished.connect(movie.stop)
        if self.width() > 0 and self.height() > 0:
            movie.setScaledSize(self.size())

        self._movie = movie
        self.setMovie(movie)
        return True

    def start(self):
        if self._movie is not None:
            self._movie.start()

    def stop(self):
        if self._movie is not None:
            self._movie.stop()

    @property
    def is_playing(self) -> bool:
        return self._movie is not None and self._movie.state() == QMovie.MovieState.Running

    @property
    def frame_size(self) -> QSize:
        """Intrinsic size of the animation's first frame."""
        if self._movie is None:
            return QSize()
        size = self._movie.currentPixmap().size()
        return size if size.isValid() else QSize()
