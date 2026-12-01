from ..canvas import CanvasElement, Rect
from ..colors import Colors
from ..maze import CanvasMaze
from ..vector import Vector2
from typing import override
from pathlib import Path
from ..window import MlxImage

IMG_DIR = Path(__file__).resolve().parent / "../static/images/forest"


class PathOverlay(CanvasElement):
    """
    An overlay to show/hide the provided path over the maze.

    Args:
        maze: Contains the needed values to make the path scale properly.
        solution: List of coordinates, the path that is displayed.
    """
    def __init__(
            self,
            maze: CanvasMaze,
            solution: list[tuple[int, int]] | None = None
            ) -> None:
        super().__init__()
        self.show_solution = False
        self._trail: MlxImage | None = None
        self.set_vars(maze)
        self.set_solution(maze, solution)

    def set_vars(self, maze: CanvasMaze) -> None:
        """
        Sets the attributes.

        Args:
            maze: The object on which the new attributes will be based.
        """
        new_scale = maze.cell_scale
        new_side = maze.cell_size[0]
        if (self._trail is not None and
            (new_scale != getattr(self, "scale", None) or
             new_side != getattr(self, "side", None))):
            self._trail.destroy(self.window.mlx, self.window.mptr)
            self._trail = None
        self.cell_size = maze.cell_size
        self.side = new_side
        self.scale = new_scale
        self.width = len(maze.grid[0])
        self.height = len(maze.grid)

    def _get_trail(self) -> MlxImage | None:
        if self._trail is None:
            self._trail = MlxImage.from_image(
                self.window.mlx, self.window.mptr,
                str(IMG_DIR / "empty.png"),
                self.scale, Colors.RED,
                round(self.side / 1.8)
            )
        return self._trail

    @override
    def get_rect(self) -> Rect:
        size = Vector2(
            self.width * self.cell_size[0],
            self.height * self.cell_size[1],
        )
        self.rect = Rect(size, self.global_position)
        return self.rect

    def set_solution(
            self,
            maze: CanvasMaze,
            solution: list[tuple[int, int]] | None
            ) -> None:
        """
        Updates the solution to show.

        Args:
            maze: maze object to update the attributes.
            solution: The new solution to display.
        """
        self.set_vars(maze)
        self.solution: list[Vector2] | None = None
        if (solution is not None):
            self.solution = [
                    Vector2.from_tuple(c) for c in solution
                    ]

    def draw_solution(self) -> None:
        """
        Draws the solution over the maze.

        Marks part of a cell red for each coordinate in the solution,
        excluding entry and exit.
        """
        if (self.solution is None):
            return None
        marker = self._get_trail()
        if (marker is None):
            return None
        for step in self.solution[1:-1]:
            pos = Vector2(
                (step.x * self.cell_size[0]) + self.global_position.x,
                (step.y * self.cell_size[1]) + self.global_position.y)
            self.window.put_image(marker, pos.x, pos.y)

    @override
    def _draw(self) -> None:
        self.get_rect()
        if self.show_solution:
            self.draw_solution()
        else:
            self.clear()

    @override
    def _destroy(self) -> None:
        if self._trail is not None:
            self._trail.destroy(self.window.mlx, self.window.mptr)
            self._trail = None

    @override
    def clear(self) -> None:
        if not self.dirty or self.solution is None:
            return
        clear = MlxImage.from_image(
            self.window.mlx, self.window.mptr,
            str(IMG_DIR / "empty.png"), self.scale,
            self.window.bg, round(self.side / 1.8))
        if (clear is None):
            return
        for step in self.solution[1:-1]:
            pos = Vector2(
                (step.x * self.cell_size[0]) + self.global_position.x,
                (step.y * self.cell_size[1]) + self.global_position.y)
            self.window.put_image(clear, pos.x, pos.y)
        clear.destroy(self.window.mlx, self.window.mptr)
