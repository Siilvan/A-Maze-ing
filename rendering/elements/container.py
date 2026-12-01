from ..canvas import CanvasElement, Vector2, Rect
from typing import override


class CanvasContainer(CanvasElement):
    """
    Positions children elements based on the arguments.

    Args:
        spacing: the amount of space between each child.
        padding: amount of space between content and the container's border.
    """
    def __init__(
        self, spacing: int = 10, padding: int = 100, vertical: bool = False
    ) -> None:
        self.vertical = vertical
        self.padding = padding
        self.spacing = spacing
        super().__init__()

    def _layout(self) -> Vector2:
        """
        Positions all the children, based on spacing and padding.

        Returns:
            total: The new size of the container.
        """
        main = self.padding
        cross = 0

        for i, c in enumerate(self.children):
            if i != 0:
                main += self.spacing

            size = c.get_rect().size
            if self.vertical:
                c.position = Vector2(self.padding, main)
                main += size.y
                cross = max(cross, size.x)
            else:
                c.position = Vector2(main, self.padding)
                main += size.x
                cross = max(cross, size.y)

        main += self.padding
        cross += self.padding * 2

        total = Vector2(cross, main) if self.vertical else Vector2(main, cross)
        self.rect = Rect(total, self.global_position)
        return total

    @override
    def get_rect(self) -> Rect:
        self._layout()
        return self.rect

    @override
    def _pre_draw(self) -> None:
        self._layout()
