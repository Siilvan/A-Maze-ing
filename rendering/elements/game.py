from typing import override, Callable
from pathlib import Path
import time

from ..canvas import CanvasElement, Rect
from ..colors import Colors
from ..maze import CanvasMaze
from ..vector import Vector2
from ..window import MlxImage
from .player import Player
from .text import CanvasText

IMG_DIR = Path(__file__).resolve().parent / "../static/images/game"
PLAYER_IMG_SIZE = Vector2(200, 200)
EXIT_IMG_SIZE = Vector2(200, 200)


class GameOverlay(CanvasElement):
    """
    An overlay for the game.

    Draws and cleans the required elements for the game.

    Args:
        maze: The maze object on which the game should be based.
    """
    def __init__(
            self,
            maze: CanvasMaze,
            ) -> None:
        super().__init__()
        self._goal: MlxImage | None = None
        self.is_active = False
        self.set_vars(maze)
        self.completed: bool = False
        self.on_game_end: Callable | None = None

    def set_vars(self, maze: CanvasMaze) -> None:
        """
        Sets the attributes based on the given maz eobject.

        Args:
            maze: The object on which to base the new values
        """
        self.maze = maze
        self.conf = maze.conf
        self.cell_size = maze.cell_size
        self.image_side = maze.image_side

    @override
    def _destroy(self) -> None:
        if self._goal is not None:
            self._goal.destroy(self.window.mlx, self.window.mptr)
            self._goal = None

    @override
    def _on_key_press(self, button: int) -> None:
        if not self.is_active:
            return
        if button == 65362:
            self.move_player(0)
        elif button == 65363:
            self.move_player(1)
        elif button == 65364:
            self.move_player(2)
        elif button == 65361:
            self.move_player(3)

    @override
    def get_rect(self) -> Rect:
        size = Vector2(
            len(self.maze.grid[0]) * self.cell_size[0],
            len(self.maze.grid) * self.cell_size[1],
        )
        self.rect = Rect(size, self.global_position)
        return self.rect

    def _cell_origin(self, cell: tuple[int, int]) -> Vector2:
        """
        Calculates the position of the given cell on the screen.

        Args:
            cell: The coordinates of the cell.

        Returns:
            Vector2: Object containing the x and position of the given cell.
        """
        return Vector2(
            cell[0] * self.cell_size[0] + self.global_position.x,
            cell[1] * self.cell_size[1] + self.global_position.y,
        )

    def _centered_pos(
            self, cell: tuple[int, int],
            img_size: Vector2, scale: float
            ) -> Vector2:
        """
        Calculates the coordinates to place an image in the middle of the cell.

        Args:
            cell: Used to get the starting coordinates.
            img_size: The size of the image you want to place.
            scale: How much the image should be scaled up or down by.

        Returns:
            Vector2: The top left coordinates of where to
            place the image to center it.
        """
        origin = self._cell_origin(cell)
        w = round(img_size.x * scale)
        h = round(img_size.y * scale)
        return Vector2(
            origin.x + (self.image_side - w) // 2,
            origin.y + (self.image_side - h) // 2
        )

    def _get_goal(self, goal_scale: float) -> MlxImage | None:
        """
        Sets the goal image.

        Builds the goal image on the first call.
        On other calls the already built image is returned.

        Args:
            goal_scale: How much the goal should be scaled up/down by.

        Returns:
            MlxImage: The image of the goal.
        """
        if self._goal is None:
            self._goal = MlxImage.from_image(
                self.window.mlx,
                self.window.mptr,
                str(IMG_DIR / "dogg.jpeg"),
                goal_scale
            )
        return self._goal

    def start_game(self) -> None:
        """
        Initialises everything needed for the game.

        Calculates the scale of the goal and player.
        Draws the goal and adds the player as a child.
        """
        p_scale = (self.cell_size[0] / PLAYER_IMG_SIZE.x) / 2
        self.player = Player(
            "john_deliverer_2.jpg",
            p_scale,
            self.maze.grid,
            self.conf.entry_pos,
            self.cell_size
            )
        self.add_child(self.player)
        self.player.global_position = self._centered_pos(
            self.conf.entry_pos, PLAYER_IMG_SIZE,
            p_scale,
            )

        g_scale = (self.maze.cell_size[0] / EXIT_IMG_SIZE.x) / 2
        goal = self._get_goal(g_scale)
        self.g_pos = self._centered_pos(
            self.conf.exit_pos, EXIT_IMG_SIZE, g_scale
            )
        if goal is not None:
            self.window.put_image(goal, self.g_pos.x, self.g_pos.y)
        self.completed = False
        self.player.dirty = True
        self.dirty = True
        self.is_active = True
        self.start_time = time.perf_counter()

    def end_game(self) -> None:
        """
        Cleans up the game's resources.

        Displays small result text. Cleans up all the resources.
        Redraws the grid and reverts the menu.
        """
        if self.completed:
            final_time = round(self.end_time - self.start_time, 2)
            self.result(f"IT TOOK YOU {final_time} SECONDS")
        else:
            self.result("FAILED")
        self.player.erase_me()
        self.remove_child(self.player)
        if self._goal is not None:
            self._goal.clear_image(self.window.bg)
            self.window.put_image(self._goal, self.g_pos.x, self.g_pos.y)
            self._goal.destroy(self.window.mlx, self.window.mptr)
        self._goal = None
        self.is_active = False
        time.sleep(2)
        for c in list(self.children):
            self.remove_child(c)
        self.maze.dirty = True
        if self.on_game_end is not None:
            self.on_game_end()

    def move_player(self, dir: int) -> None:
        """
        Moves the player, checks if the position landed on the exit,

        Args:
            dir: The direction the player should move in.
        """
        new_pos = self.player.take_step(dir)
        if new_pos == Vector2.from_tuple(self.conf.exit_pos):
            self.end_time = time.perf_counter()
            self.completed = True
            self.end_game()

    def result(self, message: str) -> None:
        """
        Creates a text element, displaying the messsage at the
        top of the screen.

        Args:
            message: The message to display.
        """
        text_pos = Vector2(
            round(self.window.width / 2), 45
            )
        result_message = CanvasText(message, 50, Colors.RED)
        self.add_child(result_message)
        result_message.global_position = text_pos
        result_message.dirty = True
        result_message.draw()
