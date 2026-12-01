import time

from mlx import Mlx
from PIL import Image

from rendering.colors import Color, Colors


class MlxImage:
    """
    Class to store an Mlx image
    """

    def __init__(
        self,
        pixels: memoryview,
        bppixels: int,
        sizeline: int,
        iformat: int,
        width: int,
        height: int,
        pointer: int,
    ) -> None:
        self.pixels: memoryview = pixels
        self.bppixels: int = bppixels
        self.sizeline: int = sizeline
        self.iformat: int = iformat
        self.width: int = width
        self.height: int = height
        self.pointer: int = pointer

    @classmethod
    def new_image(
        cls, mlx: Mlx, mlxptr: int, width: int, height: int
    ) -> "MlxImage":
        """
        Returns a new ImageData object from image at the specified
        pointer
        """
        ptr: int | None = mlx.mlx_new_image(mlxptr, width, height)
        if ptr is None:
            raise RuntimeError("Unexpected error, failed to create an image.")
        p, bpp, sl, f = mlx.mlx_get_data_addr(ptr)
        return MlxImage(
            pixels=p,
            bppixels=bpp,
            sizeline=sl,
            iformat=f,
            width=width,
            height=height,
            pointer=ptr,
        )

    @classmethod
    def from_bytes(cls,
                   mlx: Mlx,
                   mlxptr: int,
                   data: bytes,
                   width: int,
                   height: int,
                   bg: Color = Colors.TRANSPARENT,
                   bg_padding: int = 0,
                   modulate: Color = Colors.WHITE,
        ) -> "MlxImage | None":
        image = MlxImage.new_image(mlx, mlxptr, width, height)
        if (modulate != Colors.WHITE):
            mod: bytes = modulate.to_bytes(image.iformat)
        for y in range(height):
            src_start = y * width * 4
            dst_start = y * image.sizeline
            row = bytearray(data[src_start:src_start + width * 4])
            for x in range(width):
                i = x * 4
                alpha: int = row[i + 3]
                if (
                    alpha <= 0
                    and bg.a != 0
                    and (x > bg_padding and x < width - bg_padding)
                    and (y > bg_padding and y < height - bg_padding)
                ):
                    bg_bytes: bytes = bg.to_bytes(image.iformat)
                    for b in range(4):
                        row[i + b] = bg_bytes[b]
                elif image.iformat == 0:
                    # RGBA -> BGRA (little endian)
                    row[i], row[i + 2] = row[i + 2], row[i]
                else:
                    # RGBA -> ARGB (big endian)
                    row[i:i + 4] = row[i + 3:i + 4] + row[i:i + 3]
                if (modulate != Colors.WHITE
                    and alpha > 0):
                    for b in range(4):
                        row[i + b] = int(row[i + b] * mod[b]/255)
            image.pixels[dst_start:dst_start + width * 4] = row
        return image

    @classmethod
    def from_image(
        cls,
        mlx: Mlx,
        mlxptr: int,
        image_path: str,
        scale: float = 1,
        bg: Color = Colors.TRANSPARENT,
        bg_padding: int = 0,
        modulate: Color = Colors.WHITE,
    ) -> "MlxImage | None":
        """
        Creates a new MlxImage instance from an existing image
        """
        pimg = Image.open(image_path).convert("RGBA")
        if scale != 1:
            width = round(pimg.width * scale)
            height = round(pimg.height * scale)
            pimg = pimg.resize((width, height), Image.Resampling.NEAREST)
        width, height = pimg.size
        src = pimg.tobytes()
        return (MlxImage.from_bytes(mlx,
                                    mlxptr,
                                    data=src,
                                    width=width,
                                    height=height,
                                    bg=bg,
                                    bg_padding=bg_padding,
                                    modulate=modulate))

    def destroy(self, mlx: Mlx, mptr: int) -> None:
        """
        frees the memory associated with the image.
        Renders this image unusable.
        """
        mlx.mlx_destroy_image(mptr, self.pointer)

    def set_pixel(self, x: int, y: int, color: Color) -> None:
        """
        Sets the pixel at pos x, y of an image
        """
        offset = y * self.sizeline + x * (self.bppixels // 8)
        self.pixels[offset:offset + 4] = color.to_bytes(cformat=self.iformat)

    def clear_image(self, color: Color = Colors.BLACK) -> None:
        """
        Sets all the pixels of an image to one color
        """
        bcolor: bytes = color.to_bytes(cformat=self.iformat)
        bpp: int = self.bppixels // 8
        rowcolor: bytes = bcolor * self.width
        if (self.sizeline == len(rowcolor)):
            self.pixels[: len(rowcolor) * self.height] = rowcolor * self.height
        for y in range(self.height):
            start = y * self.sizeline
            self.pixels[start:start + len(rowcolor)] = rowcolor
