from pathlib import Path
from typing import override
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from maze_generator import Logger
from rendering.canvas import CanvasElement, Rect
from rendering.colors import Color, Colors
from rendering.image import MlxImage
from rendering.vector import Vector2

logger = Logger.get()
FONT_PATH = Path(__file__).resolve().parent / "../static/fonts/rainyhearts.ttf"


@lru_cache(maxsize=None)
def get_font(size: int) -> ImageFont.FreeTypeFont:
    """
    Loads the font with the given size and caches it on first call.

    Args:
        size: In what size the font should be loaded.
    """
    return ImageFont.truetype(FONT_PATH, size)


@lru_cache(maxsize=4096)
def measure_text(string: str, size: int) -> tuple[int, int]:
    """
    Gets the measurments of the given string.

    Measurments are cached in a LRU dict, with a cap of 4096 entries.

    Args:
        string: The text to get the measurements from.
        size: The size of the string.
    """
    font = get_font(size)
    ascent, descent = font.getmetrics()
    return max(1, round(font.getlength(string))), ascent + descent


class CanvasText(CanvasElement):
    """
    Renders the given text as an image on the screen.

    Args:
        text: The text to display.
        font_size: The font size the text should be.
        color: The color of the text.
    """
    def __init__(
        self, text: str, font_size: int = 12, color: Color = Colors.BLACK
    ) -> None:
        self._text = text
        self._font_size = font_size
        self._color = color
        self._image: MlxImage | None = None
        super().__init__()

    @property
    def text(self) -> str:
        return self._text

    @text.setter
    def text(self, value: str) -> None:
        if value != self._text:
            self._text = value
            self._invalidate()

    @property
    def font_size(self) -> int:
        return self._font_size

    @font_size.setter
    def font_size(self, value: int) -> None:
        if value != self._font_size:
            self._font_size = value
            self._invalidate()

    @property
    def color(self) -> Color:
        return self._color

    @color.setter
    def color(self, value: Color) -> None:
        if value != self._color:
            self._color = value
            self._invalidate()

    def _free_image(self) -> None:
        """
        Frees an image
        """
        if self._image is not None:
            self._image.destroy(self.window.mlx, self.window.mptr)
            self._image = None

    def _invalidate(self) -> None:
        """
        Invalidates a thing
        """
        self._free_image()
        self.dirty = True

    @override
    def _destroy(self) -> None:
        self._free_image()

    @override
    def get_rect(self) -> Rect:
        width, height = measure_text(self.text, self.font_size)
        self.rect = Rect(Vector2(width, height), self.global_position)
        return self.rect

    @override
    def _draw(self) -> None:
        if self._image is None:
            self._image = self._get_string_image(self._text)
            if self._image is None:
                logger.e(f"Failed to generate image for string '{self._text}'")
                return
        self.get_rect()
        self.window.put_image(
            self._image, self.global_position.x, self.global_position.y
        )

    def _get_string_image(self, string: str) -> MlxImage | None:
        """
        Builds an image out of a string and a given font, returns that
        MlxImage.

        Returns:
            An MlxImage instance that holds the string's data
        """
        font = get_font(self.font_size)
        width, height = measure_text(string, self.font_size)
        ascent, _ = font.getmetrics()
        im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        draw.text(
            (0, ascent - font.getbbox(string)[3]),
            string,
            font=font,
            fill=self.color.to_tuple(),
        )
        return (MlxImage.from_bytes(self.window.mlx,
                                    self.window.mptr,
                                    data=im.convert('RGBA').tobytes(),
                                    width=width,
                                    height=height))
