import random
from typing import Any

from .utils import try_parse
from .helpers import (
    Logger, MazeGenerationException, MazeSizeException, ManualExit
    )


class MazeConfig:
    """
    Contains attributes which are set based on the config file.

    Args:
        exit_pos: Coordinates of the exit in the maze.
        entry_pos: Coordinates of the entry in the maze.
        output_path: The path to the file in which the output should be saved.
        perfect: Boolean whether the maze should be perfect or not.
        width: The width of the maze.
        height: The height of the maze.
        logo: The logo to display in the maze.
        seed: The seed of the maze.
    """
    class ParseError(Exception):
        def __init__(self, msg: str, line_n: int, line: str) -> None:
            self.msg = msg
            self.line_n = line_n
            self.line = line

    def __init__(
        self,
        exit_pos: tuple[int, int] | None = None,
        entry_pos: tuple[int, int] = (0, 0),
        output_path: str = "output.mz",
        perfect: bool = False,
        width: int = 11,
        height: int = 11,
        logo: str = "42",
        seed: int | None = None,
    ) -> None:
        # Dictionary of the expected type for each attribute
        # used for parsing
        self.expected_types: dict[str, type] = {
            "exit_pos": tuple,
            "entry_pos": tuple,
            "output_path": str,
            "perfect": bool,
            "width": int,
            "height": int,
            "logo": str,
            "seed": int,
        }
        self.seed: int | None = seed
        self.width: int = width
        self.height: int = height
        self.entry_pos: tuple[int, int] = entry_pos
        if exit_pos is None:
            self.exit_pos: tuple[int, int] = (self.width - 1, self.height - 1)
        else:
            self.exit_pos = exit_pos
        self.output_path: str = output_path
        self.perfect: bool = perfect
        self.logo: str = logo

    def get_seed(self) -> int:
        """
        Returns the config seed of the maze if it exists,
        a random seed otherwise

        Returns:
            The seed
        """
        if self.seed is None:
            return random.getrandbits(8 * 4)
        return self.seed

    def validate_config(self) -> None:
        """
        Checks if maze generation is possible with the current attributes.
        Raises if a valid maze isnt possible.

        Returns:
            Fuck all
        """
        from .logo import Logos
        try:
            with open(self.output_path, "w") as _:
                pass
        except Exception:
            raise PermissionError("Not allowed to write to output path.")
        if self.width < 2 or self.height < 2:
            raise MazeSizeException("Maze must be at least 2 wide and 2 high")
        if (not 0 <= self.entry_pos[1] < self.height or
                not 0 <= self.entry_pos[0] < self.width):
            raise MazeGenerationException("Entry position outside of maze.")
        if (not 0 <= self.exit_pos[1] < self.height or
                not 0 <= self.exit_pos[0] < self.width):
            raise MazeGenerationException("Exit position outside of maze")
        if (self.exit_pos == self.entry_pos):
            raise MazeGenerationException(
                "Entry and exit are on the same position")

        logo = Logos(self.logo.strip("\n"), self, True)
        blocked_cells = logo.make_logo()
        if blocked_cells is None:
            raise ManualExit("User exited program - quitting")
        if (blocked_cells[self.exit_pos[1]][self.exit_pos[0]] or
                blocked_cells[self.entry_pos[1]][self.entry_pos[0]]):
            raise MazeGenerationException("Exit or entry is inside logo")

    @classmethod
    def from_file(cls, path: str) -> "MazeConfig":
        """
        Attemps to parse a config object from a file of
        KEY=VALUE pairs.

        Returns:
            A MazeConfig instance on success, raises on error (ANY ERROR)
        """
        config: "MazeConfig" = cls()
        expected: dict[str, bool] = {
            "exit_pos": False,
            "entry_pos": False,
            "output_path": False,
            "perfect": False,
            "width": False,
            "height": False,
            "logo": False,
            "seed": False,
        }
        with open(path, "r") as f:
            line_n: int = 1
            line: str = f.readline()
            while line != "":
                if config._should_skip_line(line):
                    line = f.readline()
                    line_n += 1
                    continue
                key, val = config._parse_line(line, line_n)
                if not config._assign_key(key, val, expected):
                    raise MazeConfig.ParseError(
                        msg=f'Failed to assign \033[32m"{val}"\033[0m to'
                        + f" \033[33m{key}\033[0m, "
                        + "ensure the type and naming are correct.",
                        line_n=line_n,
                        line=line,
                    )
                line = f.readline()
                line_n += 1
        logger = Logger.get()
        for k, v in expected.items():
            if (not v):
                real_key: str = k
                if (k == 'entry_pos'):
                    real_key = "entry"
                if (k == 'exit_pos'):
                    real_key = "exit"
                logger.w(f"No parameter provided for {real_key}, " + 
                         f"using the default value of '{getattr(config, k)}'")
        config.validate_config()
        return config

    def _should_skip_line(self, line: str) -> bool:
        """
        Checks wether the provided line should be skipped:
        (comment or empty line)

        Returns:
            wether the provided line should be skipped.
        """
        line = line.strip()
        return line.startswith("#") or line == ""

    def _parse_line(self, line: str, line_n: int) -> tuple[str, str]:
        """
        Parses a config line, returns a tuple containing (key, val)

        Returns:
            A tuple containing (key, val)
        """
        line = line.strip()
        eq_pos: int = line.find("=")
        if eq_pos == -1:
            raise MazeConfig.ParseError(
                msg="Unparseable line", line_n=line_n, line=line
            )
        key: str = line[:eq_pos]
        comment_pos: int = line.find("#")
        val: str = ""
        if comment_pos < 0:
            val = line[eq_pos + 1:]
        else:
            val = line[eq_pos + 1:comment_pos]
        return (key, val)

    def _assign_key(
            self, 
            key: str, 
            val: Any, 
            expected: dict[str, bool] | None = None
        ) -> bool:
        """
        Assigns the key with id `key` with the value `val`.
        only attemps to do so if val is of the right type,
        and key exists.

        Returns:
            Wether or not it was able to assign the key
        """
        key = key.lower()
        # Ensure that this object has an attribute with the keyname
        if hasattr(self, key):
            if (expected is not None and key in expected):
                expected[key] = True
            parsed: Any = try_parse(val, self.expected_types[key])
            if key == "seed" and val.lower() == "none":
                setattr(self, key, None)
                return True
            if parsed is None:
                return False
            setattr(self, key, parsed)
            return True
        if key == "entry":
            if (expected is not None):
                expected["entry_pos"] = True
            return self._assign_key("entry_pos", val)
        if key == "exit":
            if (expected is not None):
                expected["exit_pos"] = True
            return self._assign_key("exit_pos", val)
        return False

    def __str__(self) -> str:
        return "\n".join([f"{k}={v}" for k, v in self.__dict__.items()])

    def __repr__(self) -> str:
        return str(self)
