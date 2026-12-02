import random
from typing import Generator, override

from maze_generator.utils import solution_to_directions, tuple_op

from .helpers import Logger
from .config import MazeConfig
from .logo import Logos
from abc import ABC, abstractmethod

N, E, S, W = 1, 2, 4, 8


class MazeGenerator(ABC):
    """
    Base class for the maze generators.

    Holds values that are needed by every maze generator.
    Contains functions which are useful for every maze generator.
    """

    def __init__(self, conf: MazeConfig) -> None:
        """Sets up the size, a grid full of walls (15), and the logo mask."""
        self.config = conf
        self.width = conf.width
        self.height = conf.height
        self.perfect = conf.perfect
        self.generated: bool = False
        self.logo = Logos(conf.logo.strip("\n"), conf, False)
        self.blocked = self.logo.make_logo()

    def remove_wall_between(
        self, cell_a: tuple[int, int], cell_b: tuple[int, int]
    ) -> None:
        """
        Removes the wall between two cells.

        For some reason east and west is inverted ?
        """
        c_a: int = self._get_cell_at(cell_a)
        c_b: int = self._get_cell_at(cell_b)
        direction: tuple[int, int] = tuple_op(
            cell_a, cell_b, lambda a, b: a - b
        )
        match direction:
            case (0, 1):
                self._set_cell_at(cell_a, c_a & ~N)
                self._set_cell_at(cell_b, c_b & ~S)
            case (1, 0):
                self._set_cell_at(cell_a, c_a & ~W)
                self._set_cell_at(cell_b, c_b & ~E)
            case (0, -1):
                self._set_cell_at(cell_a, c_a & ~S)
                self._set_cell_at(cell_b, c_b & ~N)
            case (-1, 0):
                self._set_cell_at(cell_a, c_a & ~E)
                self._set_cell_at(cell_b, c_b & ~W)

    def get_maze(self) -> list[list[int]]:
        """
        Gives back the grid.

        Returns:
            list[list[int]]: The value of each cell in the grid.
        """
        return self.grid

    def generate_maze(self) -> None:
        """Resets the grid, builds the maze
        and removes dead ends if perfect isnt true."""
        seed: int = self.config.get_seed()
        Logger.get().i(f"Generating maze with seed: {seed}")
        random.seed(seed)
        self.grid = [
            [15 for _ in range(self.width)] for _ in range(self.height)
        ]
        self.initial_grid()
        if not self.perfect:
            self.remove_dead_ends()
        self.generated = True

    @abstractmethod
    def initial_grid(self) -> None:
        """
        Creates a perfect maze.

        Sets self.grid to the result.
        """
        pass

    def edit_wall(self, row: int, col: int, pwr: int, remove: bool) -> None:
        """
        Edits the given wall.

        Edits a wall of the given cell,
        also changes the opposing wall on the opposing cell.
        Does nothing if the cell is part of the logo.

        Args:
            row: The row of the cell.
            col: The column of the cell.
            pwr: The index of the bit you want to remove.
            remove: True to remove a wall. False to place a wall.
        """
        nbr = pow(2, pwr)
        row_dir = row + (pwr % 2 == 0) * (pwr - 1)
        cell_dir = col + (pwr % 2) * (2 - pwr)
        opposite = 1 << ((pwr + 2) % 4)
        if self.is_blocked(row, col):
            return
        if remove:
            self.grid[row][col] &= ~nbr
            self.grid[row_dir][cell_dir] &= ~opposite
        else:
            self.grid[row][col] |= nbr
            self.grid[row_dir][cell_dir] |= opposite

    def get_allowed_walls(self, r_idx: int, c_idx: int, cell: int) -> int:
        """
        Checks which walls are allowed to be removed, for dead ends.

        Borders of the maze and borders of the logo aren't allowed.

        Args:
            r_idx: Index of the current row.
            c_idk: Index of the current column.
            cell: The value of the current cell.

        Returns:
            int: An int where the set bits are the allowed walls.
        """
        cnt = 0
        n = cell
        while n > 0:
            n &= n - 1
            cnt += 1
        if cnt == 3:
            allow = 15
            if r_idx == 0:
                allow &= ~N
            if c_idx == self.width - 1:
                allow &= ~E
            if r_idx == self.height - 1:
                allow &= ~S
            if c_idx == 0:
                allow &= ~W
            if self.is_blocked(r_idx - 1, c_idx):
                allow &= ~N
            if self.is_blocked(r_idx, c_idx + 1):
                allow &= ~E
            if self.is_blocked(r_idx + 1, c_idx):
                allow &= ~S
            if self.is_blocked(r_idx, c_idx - 1):
                allow &= ~W
        else:
            allow = 0
        return allow

    def _get_cell_at(self, pos: tuple[int, int]) -> int:
        """
        Returns the cell at the provided position.

        raises index error if there is no cell.

        Args:
            pos: Coordinates of the cell to get.

        Returns:
            int: value of the provided cell
        """
        return self.grid[pos[1]][pos[0]]

    def _set_cell_at(self, pos: tuple[int, int], cell: int) -> None:
        """
        Sets the cell at the provided position.
        raises index error if there is no cell
        """
        self.grid[pos[1]][pos[0]] = cell

    def get_set_bits(self, nbr: int) -> list[int]:
        """Returns the positions of the 1 bits, e.g. 10 (0b1010) -> [1, 3]."""
        positions = []
        position = 0
        while nbr > 0:
            if nbr & N:
                positions.append(position)
            nbr >>= 1
            position += 1
        return positions

    def is_open_3x3(self, r: int, c: int) -> bool:
        """
        Checks whether the 3x3 area starting at (r, c) is fully open.

        Args:
            r: the row of the starting cell.
            c: the column of the starting cell.

        Returns:
            bool: True if the area has no walls.
                False if it has walls, or the starting cell is out of bounds.
        """
        if r > self.height - 3 or c > self.width - 3:
            return False
        if r < 0 or c < 0:
            return False
        for rr in range(r, r + 3):
            for cc in range(c, c + 2):
                if self.grid[rr][cc] & E:
                    return False
        for rr in range(r, r + E):
            for cc in range(c, c + 3):
                if self.grid[rr][cc] & S:
                    return False
        return True

    def creates_open_3x3(self, r: int, c: int) -> tuple[bool, int, int]:
        """
        Checks whether any of the 9 3x3 areas containing given cell are open.

        Args:
            r: The row of the cell to check.
            c: The column of the cell to check.

        Returns:
            tuple[bool, int, int]: True or false if it found an open area.
                If it did, returns the coordinates
                of the topleft cell of that area,
                otherwise return the coordinates
                of the given cell.
        """
        for wr in range(r - 2, r + 1):
            for wc in range(c - 2, c + 1):
                if self.is_open_3x3(wr, wc):
                    return (True, wr, wc)
        return (False, r, c)

    def check_3x3(self, r: int, c: int) -> None:
        """
        Puts 2 random walls in an open area containing the given cell.

        Keeps placing walls while the 3x3 area is open.

        Args:
            r: The row of the cell to check.
            c: The column of the cell to check.
        """
        check_open, wr, wc = self.creates_open_3x3(r, c)
        while check_open:
            middle_walls = [3, 5, 6, 9, 10, 12]
            choice = random.choice(middle_walls)
            set_bits = self.get_set_bits(choice)
            for bit in set_bits:
                self.edit_wall(wr + 1, wc + 1, bit, False)
            check_open, wr, wc = self.creates_open_3x3(r, c)

    def remove_dead_ends(self) -> None:
        """
        Removes a random allowed wall from all dead ends.

        Repairs any 3x3 open areas the removal may have created.
        """
        for r_idx, row in enumerate(self.grid):
            for c_idx, cell in enumerate(row):
                allowed: int = self.get_allowed_walls(r_idx, c_idx, cell)
                overlap = allowed & cell
                if picks := self.get_set_bits(overlap):
                    pwr = random.choice(picks)
                    self.edit_wall(r_idx, c_idx, pwr, True)
                    self.check_3x3(r_idx, c_idx)

    def is_blocked(self, y: int, x: int) -> bool:
        """
        Checks if the given cell is part of the logo.

        Args:
            r: The row of the cell to check.
            c: The column of the cell to check.

        Returns:
            bool: True if the cell is part of the logo, False otherwise.
        """
        if (self.blocked is None):
            return (False)
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.blocked[y][x]
        return False

    def grid_iterate(self) -> Generator[tuple[int, int, int]]:
        """
        Returns a generator that iterates over the grid, each item being:
        tuple[int, int, int]
        with (x, y, cell)
        """
        if not self.generated:
            Logger.get().w(
                "Caution, iterating over the grid of an ungenerated maze"
            )
        for y in range(self.height):
            for x in range(self.width):
                yield (x, y, self.grid[y][x])

    def write_grid_to_file(self) -> None:
        logger = Logger.get()
        if not self.generated:
            return logger.e(
                "Cannot write to file, "
                + "the grid has not been generated yet!"
            )
        solution: list[tuple[int, int]] | None = self.get_solution()
        if solution is None:
            return logger.e(
                "Cannot write to file, " + "Failed to solve the maze!"
            )
        string_solution: str | None = solution_to_directions(solution)
        if string_solution is None:
            return logger.e(
                "Cannot write to file, " + "Failed to parse solution!"
            )
        with open(self.config.output_path, "w") as f:
            for x, y, cell in self.grid_iterate():
                f.write(hex(cell)[2:])
                if x == self.width - 1:
                    f.write("\n")
            f.write(f"""
{self.config.entry_pos[0]}, {self.config.entry_pos[1]}
{self.config.exit_pos[0]}, {self.config.exit_pos[1]}
{string_solution}
""")
        Logger.get().i(
            f"Successfully wrote maze to file: {self.config.output_path}"
        )

    def get_solution(self) -> list[tuple[int, int]] | None:
        """
        Returns the solution of this maze. returns the path as a list of
        tuples each representing the coordinates of the cells.
        None on failure.
        """
        from .solver import SolverBot

        if not self.generated:
            Logger.get().w("Caution, trying to solve an ungenerated maze.")
        return SolverBot(self.grid, self.config).solve(True)


class RowByRowMazeGenerator(MazeGenerator):
    """
    Maze generator based on Eller's algorithm.

    Builds the maze one row at a time, using sets to track which cells
    are already connected so no loops appear. Works around the logo cells
    so nothing gets trapped.
    """

    def __init__(self, conf: MazeConfig) -> None:
        """Same as the base setup, with the extra needed set tracking stuff."""
        super().__init__(conf)
        self.sets: list[int] = []
        self.new_sets: list[int] = []
        self.next_id = 1

    @override
    def initial_grid(self) -> None:
        self.compute_can_continue()
        for y in range(self.height):
            self.sets = self.new_sets
            self.new_sets = []
            merge_chance: float = 0.55 if y != self.height - 1 else 1
            if y != 0:
                self.initialise_sets(self.grid[y - 1])
                self.h_corridors(
                    self.grid[y], y, merge_chance, self.grid[y - 1]
                )
            else:
                self.initialise_sets()
                self.h_corridors(self.grid[y], y, merge_chance)
            if y != self.height - 1:
                self.force_valid_sets(self.grid[y], y)
                self.v_corridors(self.grid[y], y)

    def compute_can_continue(self) -> None:
        """
        Check for each cell if it can reach the bottom of the grid.

        Checks from bottom to top, skipping the bottom row.
        Keeps track of segments (neighbouring cells that aren't interrupted
        by a logo cell).
        Checks if any cell in the segment has a cell below it that can
        reach the bottom.
        If so, all the cells in the segment can reach the bottom.
        Gets saved in self.ok
        """
        h, w = self.height, self.width
        ok = [[False] * w for _ in range(h)]
        for x in range(w):
            ok[h - 1][x] = not self.is_blocked(h - 1, x)
        for y in range(h - 2, -1, -1):
            x = 0
            while x < w:
                if self.is_blocked(y, x):
                    x += 1
                    continue
                start = x
                while x < w and not self.is_blocked(y, x):
                    x += 1
                segment = range(start, x)
                if any(
                    not self.is_blocked(y + 1, c) and ok[y + 1][c]
                    for c in segment
                ):
                    for c in segment:
                        ok[y][c] = True
        self.ok = ok

    def can_go_down(self, r: int, c: int) -> bool:
        """
        Checks whether the given cell can go down into a cell that
        can reach the bottom.

        Args:
            r: The row of the cell to check.
            c: The column of the cell to check.
        """
        return (
            not self.is_blocked(r, c)
            and not self.is_blocked(r + 1, c)
            and self.ok[r + 1][c]
        )

    def force_valid_sets(self, row: list[int], y: int) -> None:
        """
        Makes sure every set in the row has a cell that can go down.

        If a set doesn't have a cell that can go down,
        it's merged with a neighbouring set.
        Raises if a cell is fully enclosed.

        Args:
            row: The current row's cells.
            y: The index of the row.
        """
        if y == self.height - 1:
            return
        while True:
            set_dict: dict[int, list[int]] = {}
            for x in range(self.width):
                s_id = self.new_sets[x]
                if self.is_blocked(y, x):
                    continue
                if s_id not in set_dict.keys():
                    set_dict[s_id] = []
                set_dict[s_id].append(x)
            stuck_sets = []
            for s_id, cell_list in set_dict.items():
                valid_cells = [c for c in cell_list if self.can_go_down(y, c)]
                if not valid_cells:
                    stuck_sets.append(s_id)
            if not stuck_sets:
                break
            fixed = False
            for s_id in stuck_sets:
                for x in set_dict[s_id]:
                    if (
                        x > 0
                        and self.new_sets[x - 1] != s_id
                        and not self.is_blocked(y, x - 1)
                    ):
                        neighbour_set = self.new_sets[x - 1]
                        row[x - 1] &= ~E
                        row[x] &= ~W
                        self.merge_sets(s_id, neighbour_set)
                        fixed = True
                        break
                    elif (
                        x < self.width - 1
                        and self.new_sets[x + 1] != s_id
                        and not self.is_blocked(y, x + 1)
                    ):
                        neighbour_set = self.new_sets[x + 1]
                        row[x + 1] &= ~W
                        row[x] &= ~E
                        self.merge_sets(s_id, neighbour_set)
                        fixed = True
                        break
                if fixed:
                    break
            if not fixed:
                raise ValueError(f"set {stuck_sets[0]} is fully enclosed")

    def initialise_sets(self, row_above: list[int] = []) -> None:
        """
        Initialises the sets of the new row.

        If the cell above the current cell merged downwards,
        the current cell inherits that set id.
        Builds the members dict.

        Args:
            row_above: The cells of the row above the current one.
        """
        self.members: dict[int, list[int]] = {}
        for x in range(self.width):
            if row_above and (row_above[x] & S) == 0:
                s_id = self.sets[x]
            else:
                s_id = self.next_id
                self.next_id += 1
            self.new_sets.append(s_id)
            self.members.setdefault(s_id, []).append(x)

    def merge_sets(self, set_a: int, set_b: int) -> None:
        """
        Merges the two given sets.

        Relabels variables so the smaller set always gets
        merged into the bigger one.

        Args:
            set_a: One of the sets to merge.
            set_b: The other set to merge.
        """
        if set_a == set_b:
            return
        a, b = self.members[set_a], self.members[set_b]
        if len(a) < len(b):
            set_a, set_b = set_b, set_a
            a, b = b, a
        for x in b:
            self.new_sets[x] = set_a
        a.extend(b)
        del self.members[set_b]

    def v_corridors(self, row: list[int], y: int) -> None:
        """
        Opens the south walls.

        Every set is guaranteed one way down, with a 42% chance for extra.
        Cells above a dead pocket are always merged.

        Args:
            row: The current row's cells.
            y: The index of the current row.
        """
        set_dict: dict[int, list[int]] = {}
        for x in range(self.width):
            if self.new_sets[x] in set_dict.keys():
                set_dict[self.new_sets[x]].append(x)
            else:
                set_dict[self.new_sets[x]] = [x]
        for cell_list in set_dict.values():
            valid_cells = [
                cell for cell in cell_list if self.can_go_down(y, cell)
            ]
            if not valid_cells:
                continue

            forced = random.choice(valid_cells)
            for cell in cell_list:
                if self.is_blocked(y, cell) or self.is_blocked(y + 1, cell):
                    continue
                dead_pocket_below = not self.ok[y + 1][cell]
                if (
                    cell == forced
                    or dead_pocket_below
                    or random.random() < 0.42
                ):
                    row[cell] &= ~S

    def h_corridors(
        self,
        row: list[int],
        y: int,
        merge_chance: float,
        row_above: list[int] = [],
    ) -> None:
        """
        Merges cells horizontally, if both cells are in different sets.

        Does not merge through logo.
        Opens the north wall if the cell above connects down.

        Args:
            row: The current row's cells.
            y: The index of the current row.
            merge_chance: The chance for sets to merge.
            row_above: The cells of the row, above the current one.
        """
        for x in range(self.width - 1):
            if (
                self.new_sets[x] != self.new_sets[x + 1]
                and random.random() < merge_chance
                and not self.is_blocked(y, x)
                and not self.is_blocked(y, x + 1)
            ):
                row[x] &= ~E
                row[x + 1] &= ~W
                self.merge_sets(self.new_sets[x], self.new_sets[x + 1])

        for x in range(self.width):
            if row_above and (row_above[x] & S) == 0:
                row[x] &= ~N
