<<<<<<< Updated upstream
# Project Requirements
- Maze generation should be part of a unique class "MazeGenerator"
- Unique maze generation class must be within a standalone module
- The entire reusable module must be available in a single file for later pip install
- Use .tar.gz or .whl format for module
- LICENSE.md

# TODO
- [x] Maze modeling
    - [x] Cell representation (code)
    - [x] Maze representation (code)
- [x] Configuration parsing
    - [x] Key value pair setting
    - [x] Invalid pair handling
    - [x] Comment handling
- [x] Perfect maze gen algorithm
- [x] Non-perfect maze gen algorithm
- [x] Visual maze representation (MiniLibX or ASCII) (arguably)
- [x] Visual display user interaction
    - [x] Maze regeneration 
    - [x] Show/hide shortest path to exit
    - [ ] Change wall colors
    - [ ] (optional) set specific color for the 42 pattern

# Edge cases

- [ ] Ensure entry and exit are different
- [x] Ensure full connectivity and no unreachable cells (omitting the 42)
- [x] Ensure border cells all have walls
- [x] Ensure corridors can't be larger than 2 cells.
- [x] Ensure maze contains **exactly** one path on "PERFECT"
=======
*This project has been created as part of the 42 curriculum by ngero, sgroenve.*

# Description

This project consists of two parts:
1. A Maze generation library, which allows a user to generate a maze according to variables (e.g. width, height, perfect...)
2. A Front end, which serves as an interface to the maze generation library.

The module is shipped already built inside the `dist/` folder, but can also be built from source, more on this in the [Instruction section](#instructions).

The front end was built using the MiniLibX library to present the user with an optimal viewing experience, and a blowingly fast and responsive UI at about 7.2fps (on a good day).

# Instructions

## Running the entire project
To simply run the project (and the front-end), use `make`:
```sh
$ make install
$ make run
```

The argument `CONF` can be passed to the make command to specify the config with which to generate the maze, see the [configuration section](#configuration).:
```sh
$ make run CONF=./my_conf.txt
```

## Building the module from source
The `maze-generator` module can also be built from source by using `make`:
```sh
$ make build
```
The resulting wheel file will be stored in `dist/`

## Using the library
see [Usage](#usage)

# Usage

Example usage of the library:
```python
from maze_generator import MazeConfig, RowByRowMazeGenerator

generator = RowByRowMazeGenerator(MazeConfig(output_path="my_file.txt"))
generator.generate_maze()
generator.write_grid_to_file()
```

The above example generates a maze using the *RowByRow* generator, and writes that maze to the file specified inside the maze config instance: `my_file.txt`.

For further configuration of the maze, see the [configuration section](#configuration).

# Configuration
The `maze_generator` module supports configuration for the generation algorithm, most notably the unique width and height parameters, which allow for setting: the width and height of the maze.

Here are the possible configuration options
- `width : int` -> the width of the maze (amount of cells)
- `height : int` -> the height of the maze (amount of cells)
- `exit_pos : tuple[int, int]` -> The exit position within the maze
- `entry_pos : tuple[int, int]` -> The entry position within the maze
- `perfect : bool` -> Wether the maze is perfect or not (only one path to exit)
- `logo : str` -> The characters to draw within the maze
- `seed : str` -> The seed used to generate the maze
- `output_path : str` -> The path of the file to which to write the maze in.

## Loading a configuration from file
`MazeConfig` also supports getting instantiated from a file
*here is an example:*
```python
return MazeConfig.from_file(conf_path)
```
*End of the example.*

here is an example config:
```conf
SEED=None
WIDTH=20
HEIGHT=20
ENTRY=19,19
EXIT=1, 1
OUTPUT_PATH=output.mz
PERFECT=True
LOGO=42
```

MazeConfig also supports comments, inline or not and the parsing is not case sensitive:
```
# this works
PeRfeCT=tRuE # <- this too!
```

If any line inside the configuration file is unparseable, or tries to assign an unexpected value to one of the parameters, a `MazeConfig.ParsingError` will be raised with the message and line number. Different exceptions will then be raised based on the feasability of those parameters within the requested maze generation; The names are extremely clear and totally self explanatory.

The following is an example implementation of a try and except block for config parsing:
```python
try:
    return MazeConfig.from_file(conf_path)
except MazeConfig.ParseError as e:
    Logger.get().e(
        f"Parse error: {e.msg}\n\n\t{e.line_n}: {e.line[:-1]} << HERE\n"
    )
except MazeSizeException as e:
    Logger.get().e(f"{e}") # 
except MazeGenerationException as e:
    Logger.get().e(f"{e}")
except ManualExit as e:
    Logger.get().e(f"{e}")
except Exception as e:
    Logger.get().e(f"{e}")
return None
```

# Algorithms
The `maze_generator` module supports two algorithms for maze generation: Eller's and DFS Algorithm. Seperate explanation about both algorithms can be found below.

## Eller's algorithm
Eller's algorithm is implemented inside the `RowByRowGenerator` class, with tweaks to make it work for this project.

This algorithm was chosen mostly for the following reasons:
- **Low memory footprint**: Compared to other algorithms, Eller's algorithm uses way less memory, making it ideal for big mazes. This mostly comes from it needing only the state of the current and previous row, unlike other algorithms like DFS which store the entire grid in memory. (Who would ever use DFS anyways.)
- **Linear time**: Processing a row of `width` takes (hopefully) `O(width)` time.
- **Perfect maze**: Eller's algorithm always results in a perfect maze.

## DFS algorithm
The DFS algorithm is implemented in the `DFSMazeGenerator` class.

This algorith was chosen mostly for the following reasons:
- **Easy to implement**: DFS algorithm, is one of the easiest maze generators to implement. Which makes coding and needed debugging a lot easier.
- **Long corridors**: Since DFS uses backtracking, the resulting paths are often longer with less branches.

# Team/project management


## Roles
Since this project was made by only two people, we didn't feel it was necessary to have strict per person roles. Both of us just chose what we wanted to work on.
What was done by who:
- **Eller's algorithm**: Silvan
- **DFS algorithm**: Nolan
- **Our own rendering build on mlx**: Nolan & Silvan (80/20)
- **Algorithms for solving the maze**: Silvan
- **Makefile**: Nolan
- **Putting the project together**: Nolan & Silvan (30/70)
- **Game**: Silvan
- **Config handling**: Nolan

## Planning
We did not have an exact time frame in mind for this project. Since the bonus of this project essentially was "Do what you want". We did exactly that and worked on the project until we grew tired of it. Both of us are pretty happy with the final result and the amount of time it took.

## Improvements
The thing that needs the most improvement out of everything is the rendering (or mlx).

## Tools
For this project we use the following tools:
- **Pillow**
- **concurrent.futures**
- **pixilart**

# License
This project, and the maze generator module are both both protected under the GNU GPLv3 License, more in [LICENSE.md](./LICENSE.md)
>>>>>>> Stashed changes
