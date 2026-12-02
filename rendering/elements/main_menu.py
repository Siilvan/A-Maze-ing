from typing import override

from ..canvas import CanvasElement, Rect
from ..colors import Color, Colors
from ..maze import CanvasMaze
from .container import CanvasContainer
from .button import CanvasButton
from .path_overlay import PathOverlay
from .settings_menu import CanvasSettings
from .game import GameOverlay
from maze_generator import RowByRowMazeGenerator, MazeConfig, Logger


class CanvasMainMenu(CanvasElement):
    """
    A list of buttons, based on the options attribute.

    Each option should have a respective function
    (e.g. "Show Path" -> show_path()).

    Args:
        conf: Needed to keep track of changes made in the settings.
        conf_path: The path to which the settings should be saved.
        curr_maze: Updated when regenerate is called.
        gen: The maze Generator object to use.
        path_overlay: The overlay to show/hide the solution.
        game_overlay: The overlay to show/hide the game.
    """
    def __init__(
            self,
            conf: MazeConfig,
            conf_path: str | None,
            curr_maze: CanvasMaze,
            gen: RowByRowMazeGenerator,
            path_overlay: PathOverlay,
            game_overlay: GameOverlay
            ) -> None:
        self.main_options: list[str] = [
            "Regenerate",
            "Settings",
            "Change color",
            "Reset color",
            "Show path",
            "Game",
        ]
        self.game_options: list[str] = [
            "Give up"
        ]
        self.options = self.main_options.copy()
        self.vbox = CanvasContainer(10, 0, True)
        self.conf = conf
        self.conf_path = conf_path
        self.curr_maze = curr_maze
        self.gen = gen
        self.path_overlay = path_overlay
        self.game_overlay = game_overlay
        self.game_overlay.on_game_end = self.revert_menu
        super().__init__()

    @override
    def get_rect(self) -> Rect:
        self.rect = self.vbox.get_rect()
        return self.rect

    @override
    def _draw(self) -> None:
        self.rect = self.get_rect()
        super()._draw()

    def _set_conf_path(self, path: str) -> None:
        """
        Updates the conf_path.

        Args:
            path: The new value.
        """
        self.conf_path = path

    def settings(self) -> None:
        """
        Opens/closes the settings menu when pressed.
        """
        while len(self.vbox.children) > len(self.options):
            self.vbox.remove_child(self.vbox.children[len(self.options)])
            return
        self.settings_window = CanvasSettings(
            self.conf,
            self.conf_path,
            self._set_conf_path)
        self.vbox.add_child(self.settings_window)

    def regenerate(self) -> None:
        self._regen_maze()

    def game(self) -> None:
        """
        Starts the game, hides the the shortest route and updates the menu.
        """
        if self.game_overlay.is_active:
            return
        self.path_overlay.show_solution = False
        self.path_overlay.dirty = True
        self.game_overlay.start_game()
        self.options = self.game_options.copy()
        self.layout()
        self.dirty = True

<<<<<<< Updated upstream
    def _regen_maze(self,
                    tint: Color = Colors.WHITE) -> None:
        self.gen = new_gen = RowByRowMazeGenerator(self.conf)
        new_gen.generate_maze()
        new_gen.write_grid_to_file()
        new_grid = new_gen.get_maze()
        self.curr_maze.set_new_grid(
            new_grid,
            self.window,
            new_gen.logo.pocket_cells())
=======
    def _regen_maze(
            self,
            tint: Color = Colors.WHITE,
            redraw_only: bool = False
        ) -> None:
        if (not redraw_only):
            if (self.conf_path is not None):
                try:
                    self.conf = MazeConfig.from_file(self.conf_path)
                except MazeConfig.ParseError as e:
                    Logger.get().w(f"{e.msg}")
                except Exception as e:
                    Logger.get().w(str(e))
            self.gen = new_gen = RowByRowMazeGenerator(self.conf)
            new_gen.generate_maze()
            new_gen.write_grid_to_file()
            new_grid = new_gen.get_maze()
            self.curr_maze.set_new_grid(
                new_grid,
                self.window,
                new_gen.logo.pocket_cells())
>>>>>>> Stashed changes
        self.curr_maze.cell_tint = tint
        self.curr_maze.conf = self.conf
        self.path_overlay.set_vars(self.curr_maze)
        self.game_overlay.set_vars(self.curr_maze)
        if (self.parent is not None):
            self.parent.dirty_tree()

    def change_color(self) -> None:
        new_color: Color = Colors.random()
        new_color.a = 255
        self._regen_maze(new_color, redraw_only=True)

    def reset_color(self) -> None:
        self._regen_maze(Colors.WHITE)

    def revert_menu(self) -> None:
        """
        Reverts the menu to the starting state, called when the game ends.
        """
        self.options = self.main_options.copy()
        self.layout()
        self.dirty = True

    def give_up(self) -> None:
        """
        Ends the game when clicked.
        """
        self.game_overlay.end_game()

    def show_path(self) -> None:
        """
        Shows/hides the shortest route from entry to exit.
        """
        solution = self.gen.get_solution()
        if (solution is None):
            return None
        self.path_overlay.set_solution(self.curr_maze, solution)
        if self.path_overlay.show_solution:
            self.path_overlay.show_solution = False
        else:
            self.path_overlay.show_solution = True
        self.path_overlay.dirty = True

    def layout(self) -> None:
        """
        Builds the menu based on the options attribute.
        """
        if not self.children:
            self.add_child(self.vbox)
        for c in list(self.vbox.children):
            self.vbox.remove_child(c)
        for option in self.options:
            self.vbox.add_child(CanvasButton(
                option,
                getattr(self, option.lower().replace(" ", "_")),
                32, Colors.WHITE))

    @override
    def _initialize(self) -> None:
        self.layout()
