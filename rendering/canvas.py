from abc import ABC, abstractmethod
from enum import Enum
from typing import Callable

from maze_generator import Logger, ManualExit
from rendering.colors import Colors
from rendering.image import MlxImage
from rendering.vector import Vector2
from rendering.window import MlxWindow


class Rect:
    """
    Contains the dimensions of the border of an element.

    Args:
        size: The size the rect should be.
        start: The coordinates of where the rect should start on the screen.
    """
    def __init__(self, size: Vector2, start: Vector2) -> None:
        self.size = size
        self.start = start
        self.end: Vector2 = Vector2(
            self.start.x + self.size.x, self.start.y + self.size.y
        )
        pass

    @classmethod
    def empty(cls) -> "Rect":
        """
        Returns a new empty rect
        """
        return Rect(Vector2(0, 0), Vector2(0, 0))

    def has_point(self, point: Vector2) -> bool:
        """
        Returns wether or not the specified point is within the bounds
        of the rect
        """
        return point >= self.start and point <= self.end

    def __repr__(self) -> str:
        return self.__str__()

    def __str__(self) -> str:
        return f"Rect(size={self.size}, start={self.start}, end={self.end})"


class CanvasElement(ABC):
    """
    The parent class of other elements.

    Contains functions which almost all other elements need.

    Contains abstract functions which every element needs
    for the program to behave properly.
    """
    def __init__(self) -> None:
        self._always_clear_children: bool = False
        self._initialized: bool = False
        self.parent: CanvasElement | None = None
        self._dirty: bool = True
        # Position on screen
        self._global_position: Vector2 = Vector2(0, 0)
        self.rect: Rect = Rect.empty()
        self.children: list[CanvasElement] = []
        self.hovered: bool = False
        super().__init__()

    @property
    def dirty(self) -> bool:
        return self._dirty

    @dirty.setter
    def dirty(self, value: bool) -> None:
        self._dirty = value

    @property
    def global_position(self) -> Vector2:
        return self._global_position

    @global_position.setter
    def global_position(self, a: Vector2) -> None:
        if a != self._global_position:
            delta = a - self._global_position
            self._global_position = a
            self.dirty = True
            for c in self.children:
                c.global_position = c.global_position + delta

    @property
    def position(self) -> Vector2:
        if self.parent is None:
            return self.global_position
        return self.global_position - self.parent.global_position

    @position.setter
    def position(self, p: Vector2) -> None:
        if self.parent is not None:
            self.global_position = self.parent.global_position + p
        else:
            self.global_position = p

    def initialize(self, window: MlxWindow) -> None:
        if self._initialized:
            return Logger.get().w(
                "Attempted to initialize an "
                + "already initialized canvas element."
            )
        self.window = window
        self._initialized = True
        self._initialize()

    def dirty_tree(self) -> None:
        """
        Sets this element to dirty.
        Propagates down to children.
        """
        self.dirty = True
        for c in self.children:
            c.dirty_tree()

    def draw(self, debug: bool = False) -> None:
        """
        Draws this canvas element on image.
        expects an image of size, screen size
        """
        if not self._initialized:
            return Logger.get().e("Cannot draw an uninitialized element.")
        if self.dirty:
            self._pre_draw()
            self._draw()
            self.dirty = False
        for c in self.children:
            c.draw()
        if debug:
            self.draw_rect()

    def clear(self) -> None:
        """
        Clears the elements rect.

        Propagates down to children.
        Sets the elements rect to the window background color,
        if the element is dirty.
        """
        if self.rect.size == Vector2(0, 0):
            return
        for c in self.children:
            if (not self.rect.has_point(c.global_position)
                    or self._always_clear_children):
                c.clear()
        if not self.dirty:
            return
        image: MlxImage = MlxImage.new_image(
            self.window.mlx,
            self.window.mptr,
            self.rect.size.x,
            self.rect.size.y,
        )
        image.clear_image(self.window.bg)
        self.window.put_image(
            image, self.global_position.x, self.global_position.y
        )
        image.destroy(self.window.mlx, self.window.mptr)

    def tick(self) -> None:
        """
        Gets called every frame, do not override.
        """
        self._tick()
        for c in self.children:
            c.tick()

    @abstractmethod
    def get_rect(self) -> Rect:
        """
        Calculates the rect of the item and sets it to self.rect.

        Returns: The rect of the item
        """
        ...

    def on_mouse_press(self, button: int, pos: Vector2) -> None:
        self._on_mouse_press(button, pos)
        for c in list(self.children):
            c.on_mouse_press(button, pos)

    def on_key_press(self, button: int) -> None:
        self._on_key_press(button)
        for c in list(self.children):
            c.on_key_press(button)

    def on_key_release(self, button: int) -> None:
        self._on_key_release(button)
        for c in list(self.children):
            c.on_key_release(button)

    def draw_rect(self) -> None:
        """
        Draws the borders of this object. Used for debug purposes
        """
        if not self._initialized:
            return Logger.get().e(
                "Cannot draw rect of an uninitialized element."
            )
        image: MlxImage = MlxImage.new_image(
            self.window.mlx,
            self.window.mptr,
            self.rect.size.x,
            self.rect.size.y,
        )
        image.clear_image(Colors.TRANSPARENT)
        for x in range(self.rect.size.x):
            for y in range(self.rect.size.y):
                if (
                    x == 0
                    or x == self.rect.size.x - 1
                    or y == 0
                    or y == self.rect.size.y - 1
                ):
                    image.set_pixel(x, y, Colors.BLACK)
        self.window.put_image(
            image, self.global_position.x, self.global_position.y
        )
        image.destroy(self.window.mlx, self.window.mptr)

    def _on_key_press(self, button: int) -> None:
        """
        On key press
        """
        return

    def _on_mouse_press(self, button: int, pos: Vector2) -> None:
        """
        Handles mouse presses with `button` being the button, and `pos`
        the position of the cursor
        """
        return

    def _on_key_release(self, button: int) -> None:
        """On key release"""
        return

    def _initialize(self) -> None:
        """
        _initialize method gets called when the child element is added
        as a child
        """
        return

    def _pre_draw(self) -> None:
        pass

    def _draw(self) -> None:
        """
        Renders this object on screen
        """
        for c in self.children:
            c.draw()

    def _tick(self) -> None:
        """
        Gets called every frame
        """
        return

    def _destroy(self) -> None:
        """Destroy the elements resources. Override in subclasses."""
        return

    def add_child(self, child: "CanvasElement") -> None:
        """
        Adds a child to this canvas element
        """
        if not self._initialized:
            return Logger.get().e(
                f"({self})Cannot add child to uninitialized element."
            )
        child.global_position = self.global_position
        self.children.append(child)
        child.parent = self
        child.initialize(self.window)
        self._pre_draw()

    def remove_child(self, child: "CanvasElement") -> None:
        """
        Removes a child to this canvas element
        """
        self.children.remove(child)
        child.dirty = True
        child.clear()
        child.destroy()
        child.parent = None

    def destroy(self) -> None:
        """
        Calls _destroy on the element, propagates down to children elements.
        """
        for c in self.children:
            c.destroy()
        self._destroy()

    def is_hovering(self, mouse_pos: Vector2) -> bool:
        """
        Checks whether the current elements is being hovered.

        Returns:
            bool: Decided on whether the element is being hovered or not.
        """
        return self.rect.has_point(mouse_pos)

    def update_hover(self, mouse_pos: Vector2) -> None:
        """
        Updates the current elements hover state, propagates down to children.

        Args:
            mouse_pos: The position of the mouse.
        """
        now = self.is_hovering(mouse_pos)
        if now and not self.hovered:
            self.hovered = True
            self._on_hover_enter()
        elif not now and self.hovered:
            self.hovered = False
            self._on_hover_exit()
        for c in list(self.children):
            c.update_hover(mouse_pos)

    def _on_hover_enter(self) -> None:
        """
        Contains how the element should behave when
        the user starts hovering it.
        """
        pass

    def _on_hover_exit(self) -> None:
        """
        Contains how the element should behave when the user stops hovering it.
        """
        pass

    def close_window(self, mptr: int) -> None:
        """
        Closes the window.

        Args:
            mptr: Pointer of the window to close.
        """
        self.destroy()
        self.window.mlx.mlx_loop_exit(mptr)
        Logger.get().i("Window got closed successfully!")
        return


class Canvas:
    class Anchors(tuple, Enum):
        TOP_LEFT = (0, 0)
        TOP_RIGHT = (1, 0)
        CENTER = (0.5, 0.5)
        BOT_LEFT = (0, 1)
        BOT_RIGHT = (1, 1)

    def __init__(
        self, window: MlxWindow, main: Callable | None = None
    ) -> None:
        self.window = window
        self.main = main
        self.children: list[CanvasElement] = []
        self.delta: float = 0
        self.mouse_pos: Vector2 = Vector2(-1, -1)
        self.window.hook_mouse_press(self._catch_mouse_press)
        self.window.hook_loop(self.process_loop, None)
        self.window.mlx.mlx_hook(
            self.window.wptr,
            33,
            131072,
            lambda param: self.close_window(param),
            self.window.mptr,
        )
        self.window.mlx.mlx_hook(
            self.window.wptr, 6, 64, self._catch_mouse_move, None
        )
        self.window.mlx.mlx_hook(
            self.window.wptr, 2, 1, self._catch_key_press, None
        )
        self.window.mlx.mlx_hook(
            self.window.wptr, 3, 2, self._catch_key_release, None
        )

    def process_loop(self, _p: None) -> None:
        for c in self.children:
            c.update_hover(self.mouse_pos)
        self.clear_canvas()
        self.render_canvas()

    def tick(self) -> None:
        for c in self.children:
            c.tick()

    def _catch_mouse_press(
        self, button: int, x: int, y: int, _p: None
    ) -> None:
        try:
            for c in self.children:
                c.on_mouse_press(button, Vector2(x, y))
        except ManualExit as e:
            Logger.get().e(f"{e}")
            self.close_window(self.window.mptr)

    def _catch_mouse_move(
            self, x: int, y: int, _p: None
            ) -> None:
        self.mouse_pos = Vector2(x, y)

    def _catch_key_press(self, key: int, _p: None) -> None:
        for c in self.children:
            c.on_key_press(key)

    def _catch_key_release(self, key: int, _p: None) -> None:
        for c in self.children:
            c.on_key_release(key)

    def close_window(self, mptr: int) -> None:
        self.destroy()
        self.window.mlx.mlx_loop_exit(mptr)
        Logger.get().i("Window got closed successfully!")
        return

    def add_child(self, element: CanvasElement) -> None:
        element.initialize(self.window)
        self.children.append(element)

    def clear_canvas(self) -> None:
        for c in self.children:
            c.clear()

    def render_canvas(self, debug: bool = False) -> None:
        for c in self.children:
            c.draw(debug)

    def destroy(self) -> None:
        for c in self.children:
            c.destroy()
