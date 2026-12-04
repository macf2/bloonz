import arcade


def load_frames(sprite_path):
    sheet = arcade.load_spritesheet(sprite_path)
    frame_size = sheet.image.height
    frame_count = sheet.image.width // frame_size
    return sheet.get_texture_grid(
        size=(frame_size, frame_size), columns=frame_count, count=frame_count)
