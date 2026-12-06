import math

import arcade
from PIL import Image, ImageOps
from pyglet.math import Vec2


def start_position_as_vec2(sprite):
    # MF: All sprites position should use this for consitency to avoid the
    # Vec2(*vector) syntax everywhere
    # I ran into a weird problem where the position was a tuple type
    # which means it did not support math operations
    # so for consitency, do this in every sprite constructor
    sprite._position = Vec2(*sprite._position)


def make_texture_grayscale(texture):
    image = texture.image.convert("RGBA")
    gray = ImageOps.grayscale(image)
    return arcade.Texture(Image.merge("RGBA", (gray, gray, gray, image.getchannel("A"))))


def load_frames(sprite_path):
    sheet = arcade.load_spritesheet(sprite_path)
    frame_size = sheet.image.height
    frame_count = sheet.image.width // frame_size
    return sheet.get_texture_grid(
        size=(frame_size, frame_size), columns=frame_count, count=frame_count)


def look_at(sprite, position):
    x_diff = position[0] - sprite.center_x
    y_diff = position[1] - sprite.center_y
    angle_rad = math.atan2(y_diff, x_diff)
    # MF: This is jank, all assets are facing up in local space but
    # the math wants them to face right. So we add 90 degrees
    sprite.angle = -math.degrees(angle_rad) + 90


def is_off_screen(sprite):
    window = arcade.get_window()
    off_screen = False
    off_screen |= sprite.right < 0
    off_screen |= window.width < sprite.left
    off_screen |= sprite.top < 0
    off_screen |= window.height < sprite.bottom
    return off_screen
