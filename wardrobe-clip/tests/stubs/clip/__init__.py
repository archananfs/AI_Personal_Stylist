"""Minimal clip stub (no torch import)."""
from __future__ import annotations

from typing import Any, Callable, List, Tuple


def tokenize(texts: List[str], truncate: bool = True) -> Any:
    """Return fake token batch."""

    class T:
        shape = (len(texts), 77)

        def to(self, _d: Any) -> T:
            return self

    return T()


def load(
    name: str,
    device: Any = None,
    download_root: Any = None,
) -> Tuple[Any, Callable[..., Any]]:
    """Return fake model and preprocess."""

    class Model:
        def eval(self) -> None:
            pass

        def encode_image(self, x: Any) -> Any:
            return x

        def encode_text(self, x: Any) -> Any:
            return x

    def preprocess(im: Any) -> Any:
        return im

    return Model(), preprocess
