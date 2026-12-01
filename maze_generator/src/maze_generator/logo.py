from .config import MazeConfig
from collections import deque
import sys
from .helpers import Logger

CHARS: dict[str, list[str]] = {
    "0": ["##.", "#.#", "#.#", "#.#", ".##"],
    "1": ["##.", ".#.", ".#.", ".#.", "###"],
    "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", "###", "..#", "###"],
    "4": ["#..", "#..", "###", "..#", "..#"],
    "5": ["###", "#..", "###", "..#", "##."],
    "6": ["###", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", ".##", ".#.", ".#."],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"],
    " ": ["...", "...", "...", "...", "..."],
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": [".##", "#..", "#..", "#..", ".##"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "###", "#..", "###"],
    "F": ["###", "#..", "###", "#..", "#.."],
    "G": ["###", "#..", "#.#", "#.#", "###"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "J": ["..#", "..#", "..#", "#.#", "###"],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#.#", "###", "###", "#.#", "#.#"],
    "N": ["##.", "#.#", "#.#", "#.#", "#.#"],
    "O": ["###", "#.#", "#.#", "#.#", "###"],
    "P": ["###", "#.#", "###", "#..", "#.."],
    "Q": ["###", "#.#", "#.#", "###", "..#"],
    "R": ["###", "#.#", "##.", "#.#", "#.#"],
    "S": ["###", "#..", "###", "..#", "###"],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "W": ["#.#", "#.#", "#.#", "###", "#.#"],
    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#."],
    "Z": ["###", "..#", ".#.", "#..", "###"],
    ":": ["...", ".#.", "...", ".#.", "..."],
    "(": [".#.", "#..", "#..", "#..", ".#."],
    ")": [".#.", "..#", "..#", "..#", ".#."],
    "+": ["...", ".#.", "###", ".#.", "..."],
    "-": ["...", "...", "###", "...", "..."],
    "=": ["...", "###", "...", "###", "..."],
    "[": ["###", "#..", "#..", "#..", "###"],
    "]": ["###", "..#", "..#", "..#", "###"],
    "'": [".#.", ".#.", "...", "...", "..."],
    "!": [".#.", ".#.", ".#.", "...", ".#."],
    ".": ["...", "...", "...", "...", "#.."],
    "?": ["###", "..#", ".#.", "...", ".#."],
    "{": [".##", ".#.", "##.", ".#.", ".##"],
    "}": ["##.", ".#.", ".##", ".#.", "##."],
    "<": ["..#", ".#.", "#..", ".#.", "..#"],
    ">": ["#..", ".#.", "..#", ".#.", "#.."],
    "~": ["#.#", "###", "###", ".#.", "..."],
}


class Logos:
    """
    Manages the creation of the logo's grid.

    Args:
        logo: The string to make for the logo.
        conf: Config object to get the maze's width and height.
        ask: If the program should prompt the user in case
        of the logo being too big.
    """

    def __init__(self, logo: str, conf: MazeConfig, ask: bool) -> None:
        self.logo = logo
        self.width = conf.width
        self.height = conf.height
        self.ask = ask
        self.full_logo: list[list[bool]] = [
            [False for _ in range(self.width)] for _ in range(self.height)
        ]
        self.glyph: list[list[bool]] = [
            [False for _ in range(self.width)] for _ in range(self.height)
        ]

    def make_logo(self) -> list[list[bool]] | None:
        """
        Creates the grid of the logo.

        Returns:
            list[list[bool]]: The logo's grid.
                True if that cell is part of the logo, otherwise false.
        """
        glyph_rows = 5
        logo_grid: list[list[bool]] = [[] for _ in range(glyph_rows)]
        if not self.logo:
            return [
                [False for _ in range(self.width)] for _ in range(self.height)
            ]
        for i, char in enumerate(self.logo):
            glyph = self.GridChars(char.upper())
            for r in range(glyph_rows):
                if i > 0 and not char == " ":
                    logo_grid[r].append(False)
                logo_grid[r].extend(glyph[r])

        logo_width = len(logo_grid[0])
        result = self.check_logo_fit()
        if result == 0:
            return [
                [False for _ in range(self.width)] for _ in range(self.height)
            ]
        elif result == 1:
            pass
        elif result == 2:
            return None
        start_r = (self.height - glyph_rows) // 2
        start_c = (self.width - logo_width) // 2

        for r_idx, row in enumerate(logo_grid):
            for c_idx, val in enumerate(row):
                self.full_logo[start_r + r_idx][start_c + c_idx] = val

        self.glyph = [row[:] for row in self.full_logo]
        self.fill_pockets()
        return self.full_logo

    def check_logo_fit(self) -> int:
        """
        Check whether the maze is big enough for the logo.

        Returns an int. Which specifies what to do,
        needed since the logo is checked in both config and the maze generator.
        Asks the user whether they want to continue with an empty logo,
        if the specified logo is too small for the maze.

        Returns:
            int: Gets checked by make_logo and changes behaviour based
            on this int.
        """
        logo_len = 0
        for i in range(len(self.logo)):
            logo_len += 3
            if i < len(self.logo) - 1 and self.logo[i + 1] != " ":
                logo_len += 1

        if self.height < 7 or self.width < logo_len + 2:
            if not self.ask:
                return 0
            Logger.get().w(
                f"Maze too small for logo: must be at least {logo_len + 2}"
                f" wide and 7 high."
            )
            Logger.get().w(
                "Continue printing maze without logo? (y/n) ", end=""
            )
            sys.stdout.flush()
            y_n = sys.stdin.readline().strip()
            if y_n.lower() != "y":
                return 2
            else:
                return 0
        return 1

    def pocket_cells(self) -> set[tuple[int, int]]:
        return {
            (r, c)
            for r in range(self.height)
            for c in range(self.width)
            if self.full_logo[r][c] and not self.glyph[r][c]
        }

    def fill_pockets(self) -> None:
        seen = [[False] * self.width for _ in range(self.height)]
        queue = deque([(0, 0)])
        seen[0][0] = True
        while queue:
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < self.height
                    and 0 <= nc < self.width
                    and not seen[nr][nc]
                    and not self.full_logo[nr][nc]
                ):
                    seen[nr][nc] = True
                    queue.append((nr, nc))
        for r in range(self.height):
            for c in range(self.width):
                if not self.full_logo[r][c] and not seen[r][c]:
                    self.full_logo[r][c] = True

    def GridChars(self, char: str) -> list[list[bool]]:
        if char not in CHARS:
            Logger.get().w(f"No Glyph for: {char}. Using space instead.")
            char = " "
        return [[c == "#" for c in row] for row in CHARS[char]]
