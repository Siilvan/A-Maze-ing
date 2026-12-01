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
