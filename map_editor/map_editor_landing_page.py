import json
import platform
import sys
import re
import math
import subprocess
import shutil
from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import arcade.gui
import arcade

from track import Track
from map_store import upload_map_to_firebase

# Add the parent bloonz folder to Python's search path
parent_dir = Path(__file__).resolve().parent.parent
sys.path.append(str(parent_dir))


WINDOW_WIDTH = 960
WINDOW_HEIGHT = 540
WINDOW_TITLE = "Bloonz Map Editor"

SIDEBAR_WIDTH = 250
MAP_WIDTH = WINDOW_WIDTH - SIDEBAR_WIDTH
NODE_RADIUS = 15
MAX_EXCLUSION_RADIUS = 40.0

MAPS_FOLDER = parent_dir / "assets" / "maps"
DEFAULT_BACKGROUND = MAPS_FOLDER / "default_map_select.png"

# Return folders containing saved maps


def get_saved_maps():

    MAPS_FOLDER.mkdir(parents=True, exist_ok=True)

    maps = []

    for folder in MAPS_FOLDER.iterdir():
        if folder.is_dir():
            info_file = folder / "map_info.json"

            if info_file.exists():
                maps.append(folder.name)

    return sorted(maps)

# Remove characters that cannot be used in folder names


def clean_map_name(name):

    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", name)
    return name.strip(" .") or "Untitled Map"

# What is seen when the landing page is loaded


class LandingView(arcade.View):

    """
        MF: 
        The page that shows up when people click the map editor button on the main menu
        You are met with a menu of maps to edit, or you can make a new one
        Creating a new map or editing an existing one will bring you to the map editor
    """

    def __init__(self, title_view_class):
        super().__init__()
        self.title_view_class = title_view_class
        self.ui_manager = arcade.gui.UIManager()
        self.selected_map = None

        self.setup_ui()

    def setup_ui(self):

        self.ui_manager.clear()

        maps = get_saved_maps()

        if maps:
            default_map = maps[0]
        else:
            default_map = "No saved maps"

        anchor = arcade.gui.UIAnchorLayout()

        heading = arcade.gui.UILabel(
            text="BLOONZ",
            width=400,
            height=65,
            font_size=38,
            bold=True,
            text_color=arcade.color.WHITE
        )

        # Position of heading
        anchor.add(
            heading,
            anchor_x="center",
            anchor_y="center",
            align_y=145
        )

        subtitle = arcade.gui.UILabel(
            text="MAP EDITOR",
            width=400,
            height=35,
            font_size=20,
            text_color=arcade.color.LIGHT_GREEN
        )

        # Position of subtitle
        anchor.add(
            subtitle,
            anchor_x="center",
            anchor_y="center",
            align_y=105
        )

        map_label = arcade.gui.UILabel(
            text="Select an existing map",
            width=300,
            height=30,
            font_size=16,
            text_color=arcade.color.WHITE
        )

        # Position of map label
        anchor.add(
            map_label,
            anchor_x="center",
            anchor_y="center",
            align_y=35
        )

        # Existing maps dropdown
        self.map_dropdown = arcade.gui.UIDropdown(
            default=default_map,
            options=maps if maps else ["No saved maps"],
            width=300,
            height=40
        )

        @self.map_dropdown.event()
        def on_change(event):
            self.selected_map = event.new_value

        if maps:
            self.selected_map = maps[0]

        anchor.add(
            self.map_dropdown,
            anchor_x="center",
            anchor_y="center",
            align_y=-5
        )

        # Edit selected map button
        edit_button = arcade.gui.UIFlatButton(
            text="Edit Selected Map",
            width=300,
            height=45
        )

        @edit_button.event("on_click")
        def on_edit(_event):
            selected = self.map_dropdown.value

            if selected in get_saved_maps():
                self.window.show_view(
                    MapEditorView(
                        map_name=selected,
                        title_view_class=self.title_view_class
                    )
                )

        # Position of edit button
        anchor.add(
            edit_button,
            anchor_x="center",
            anchor_y="center",
            align_y=-75
        )

        new_button = arcade.gui.UIFlatButton(
            text="+ New Map",
            width=300,
            height=50
        )

        @new_button.event("on_click")
        def on_new(_event):
            self.window.show_view(
                MapEditorView(
                    title_view_class=self.title_view_class
                )
            )

        # Position of new map button
        anchor.add(
            new_button,
            anchor_x="center",
            anchor_y="center",
            align_y=-155
        )

        back_button = arcade.gui.UIFlatButton(
            text="Back to Title",
            width=200,
            height=40
        )

        @back_button.event("on_click")
        def on_back(_event):
            self.window.show_view(self.title_view_class())

        # Position of back to title button
        anchor.add(
            back_button,
            anchor_x="center",
            anchor_y="bottom",
            align_y=20
        )

        self.ui_manager.add(anchor)

    def on_show_view(self):
        arcade.set_background_color(arcade.color.DARK_GREEN)
        self.ui_manager.enable()

    def on_hide_view(self):
        self.ui_manager.disable()

    def on_draw(self):
        self.clear()

        # Background
        arcade.draw_rect_filled(
            arcade.XYWH(
                WINDOW_WIDTH / 2,
                WINDOW_HEIGHT / 2,
                WINDOW_WIDTH,
                WINDOW_HEIGHT
            ),
            arcade.color.DARK_GREEN
        )

        # Decorative panel
        arcade.draw_rect_filled(
            arcade.XYWH(
                WINDOW_WIDTH / 2,
                WINDOW_HEIGHT / 2,
                460,
                390
            ),
            arcade.color.BLACK
        )

        self.ui_manager.draw()


class MapEditorView(arcade.View):
    """
        MF: 
        The map editor screen itself
    """
    def __init__(self, map_name=None, title_view_class=None):
        super().__init__()
        self.title_view_class = title_view_class

        self.maps_folder = MAPS_FOLDER

        # Save pop up variables
        self.show_save_pop_up = False
        self.save_pop_up_timer = 0.0
        self.save_pop_up_duration = 2.0

        self.map_title = "Untitled Map"
        self.selected_image_path = DEFAULT_BACKGROUND
        self.background = arcade.load_texture(
            str(DEFAULT_BACKGROUND)
        )

        self.track = Track()
        self.exclusion_radius = MAX_EXCLUSION_RADIUS

        self.dragging = False
        self.map_name = None

        self.ui_manager = arcade.gui.UIManager()

        if map_name:
            self.load_map(map_name)

        self.setup_ui()

    # UI elements
    def setup_ui(self):

        self.ui_manager.clear()

        anchor = arcade.gui.UIAnchorLayout()

        # Map title label
        title_label = arcade.gui.UILabel(
            text="Map Title",
            width=210,
            height=25,
            font_size=16
        )

        # Position of title label
        anchor.add(
            title_label,
            anchor_x="left",
            anchor_y="top",
            align_x=20,
            align_y=-35
        )

        # Map title input
        self.title_input = arcade.gui.UIInputText(
            text=self.map_title,
            width=210,
            height=35
        )

        anchor.add(
            self.title_input,
            anchor_x="left",
            anchor_y="top",
            align_x=20,
            align_y=-75
        )

        # Select image button
        image_button = arcade.gui.UIFlatButton(
            text="Select Image",
            width=210,
            height=40
        )

        @image_button.event("on_click")
        def on_image(_event):
            self.select_image()

        anchor.add(
            image_button,
            anchor_x="left",
            anchor_y="top",
            align_x=20,
            align_y=-130
        )

        # Tower exclusion radius label
        radius_label = arcade.gui.UILabel(
            text="Exclusion Radius (max 40)",
            width=210,
            height=25,
            font_size=13
        )

        anchor.add(
            radius_label,
            anchor_x="left",
            anchor_y="top",
            align_x=20,
            align_y=-185
        )

        # Editable tower exclusion radius
        self.radius_input = arcade.gui.UIInputText(
            text=str(int(self.exclusion_radius)),
            width=210,
            height=35
        )

        anchor.add(
            self.radius_input,
            anchor_x="left",
            anchor_y="top",
            align_x=20,
            align_y=-220
        )

        # Save button
        save_button = arcade.gui.UIFlatButton(
            text="Save Map",
            width=210,
            height=40
        )

        @save_button.event("on_click")
        def on_save(_event):
            self.save_map()
            
        # Position of save button
        anchor.add(
            save_button,
            anchor_x="left",
            anchor_y="top",
            align_x=20,
            align_y=-280
        )

        # Saved map pop up
        self.save_text = arcade.Text(
            text= "MAP SAVED",
            x=self.width / 2,
            y=self.height / 2,
            color=arcade.color.WHITE,
            font_size=50,
            bold=True,
            anchor_x="center",
            anchor_y="center"
        )

        # Back button
        back_button = arcade.gui.UIFlatButton(
            text="Back",
            width=210,
            height=40
        )

        @back_button.event("on_click")
        def on_back(_event):
            self.window.show_view(
                LandingView(self.title_view_class)
            )
        # Position of back button
        anchor.add(
            back_button,
            anchor_x="left",
            anchor_y="bottom",
            align_x=20,
            align_y=20
        )

        self.ui_manager.add(anchor)

    # Loading existing map
    # This might make more sense in track.py i just needed it here
    def load_map(self, map_name):
        map_folder = self.maps_folder / map_name

        info_path = map_folder / "map_info.json"
        track_path = map_folder / "track.json"

        if not info_path.exists():
            print("Map information file not found.")
            return

        with open(info_path, "r", encoding="utf-8") as file:
            map_info = json.load(file)

        self.map_title = map_info.get("title", map_name)
        self.map_name = map_name

        # Load the saved tower exclusion radius (older maps default to 40).
        try:
            saved_radius = float(map_info.get(
                "tower_exclusion_radius", MAX_EXCLUSION_RADIUS))
            self.exclusion_radius = max(
                0.0, min(saved_radius, MAX_EXCLUSION_RADIUS))
        except (TypeError, ValueError):
            self.exclusion_radius = MAX_EXCLUSION_RADIUS

        # Load background
        background_name = map_info.get("background")

        if background_name:
            background_path = map_folder / background_name

            if background_path.exists():
                self.background = arcade.load_texture(
                    str(background_path)
                )

                self.selected_image_path = background_path

        # Load spline coordinates
        self.track = Track()

        if track_path.exists():

            with open(track_path, "r", encoding="utf-8") as file:
                track_data = json.load(file)

            for point in track_data.get("points", []):

                x = SIDEBAR_WIDTH + point[0] * MAP_WIDTH
                y = point[1] * WINDOW_HEIGHT

                self.track.add_node((x, y))

        print(f"Loaded map: {map_name}")

    # Select background image
    # Should work for both Mac and Windows but only tested on Mac
    def select_image(self):
        image_path = None

        if platform.system() == "Darwin":

            result = subprocess.run(
                [
                    "osascript",
                    "-e",
                    'POSIX path of (choose file with prompt "Select Map Background")'
                ],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                image_path = result.stdout.strip()

        elif platform.system() == "Windows":

            root = tk.Tk()
            root.withdraw()

            try:
                image_path = filedialog.askopenfilename(
                    title="Select Map Background",
                    filetypes=[
                        ("Image Files", "*.png *.jpg *.jpeg"),
                        ("All Files", "*.*")
                    ]
                )
            finally:
                root.destroy()

        if image_path:
            self.load_background(image_path)
            print("Image successfully selected!")

    def load_background(self, source_path):

        source_path = Path(source_path)

        self.background = arcade.load_texture(
            str(source_path)
        )

        self.selected_image_path = source_path

        print(f"Background selected: {source_path.name}")

    # Saves map to a new folder when one is created
    # Can override map data that is changed if an existing map is edited
    def save_map(self):
        # Clamp the radius before saving, so it can never exceed 40 pixels.
        try:
            entered_radius = float(self.radius_input.text)
            self.exclusion_radius = max(
                0.0,
                min(entered_radius, MAX_EXCLUSION_RADIUS)
            )
            self.radius_input.text = str(int(self.exclusion_radius))
        except (TypeError, ValueError):
            print("Enter a valid exclusion radius between 0 and 40.")
            return

        self.map_title = self.title_input.text.strip()

        if not self.map_title:
            self.map_title = "Untitled Map"

        folder_name = clean_map_name(self.map_title)

        map_folder = self.maps_folder / folder_name
        map_folder.mkdir(parents=True, exist_ok=True)

        if self.selected_image_path is None:
            print("No background image selected.")
            return

        source = Path(self.selected_image_path)

        destination = map_folder / (
            "background" + source.suffix.lower()
        )

        if source.resolve() != destination.resolve():
            shutil.copy2(source, destination)

        # Remove previous background images
        for old_image in map_folder.glob("background.*"):
            if old_image != destination:
                old_image.unlink()

        # Save normalized spline coordinates
        track_data = {
            "points": [
                [
                    (node.x - SIDEBAR_WIDTH) / MAP_WIDTH,
                    node.y / self.height
                ]
                for node in self.track.nodes
            ]
        }

        with open(map_folder / "track.json", "w", encoding="utf-8") as file:
            json.dump(track_data, file, indent=4)

        # Save map information
        map_info = {
            "title": self.map_title,
            "background": destination.name,
            "tower_exclusion_radius": self.exclusion_radius
        }

        with open(map_folder / "map_info.json", "w", encoding="utf-8") as file:
            json.dump(map_info, file, indent=4)

        self.map_name = folder_name

        print(f"Map '{self.map_title}' saved!")
        print(f"Location: {map_folder}")

        # Change save pop up to relevant map name
        self.save_text.text = f"Map '{self.map_title}' saved!"

        # show the pop up for the set amount of time
        self.show_save_pop_up = True
        self.save_pop_up_timer = self.save_pop_up_duration

        upload_map_to_firebase(map_folder, self.map_title)

    # Updates the save pop up timer and hides the message when time runs out.
    def on_update(self, delta_time):
        if self.show_save_pop_up:
            self.save_pop_up_timer -= delta_time

            if self.save_pop_up_timer <= 0:
                self.show_save_pop_up = False

    def on_show_view(self):
        self.ui_manager.enable()

    def on_hide_view(self):
        self.ui_manager.disable()

    def get_exclusion_radius(self):
        """Return a safe preview radius, clamped to the range 0..40."""
        try:
            entered_radius = float(self.radius_input.text)
            self.exclusion_radius = max(
                0.0,
                min(entered_radius, MAX_EXCLUSION_RADIUS)
            )
        except (TypeError, ValueError, AttributeError):
            # Keep the last valid radius while the user temporarily edits the field.
            pass

        return self.exclusion_radius

    def draw_exclusion_zone(self):
        radius = self.get_exclusion_radius()

        if radius <= 0 or len(self.track.nodes) < 4:
            return

        # Sample the spline and draw a translucent red band around it.
        points = []
        t = 0.0
        step = 0.02

        while t <= self.track.get_length():
            points.append(self.track.get_point_at(t))
            t += step

        if len(points) < 2:
            return

        zone_color = (255, 0, 0, 75)

        for first, second in zip(points, points[1:]):
            arcade.draw_line(
                first.x, first.y,
                second.x, second.y,
                zone_color,
                line_width=radius * 2
            )

        for point in points:
            arcade.draw_circle_filled(
                point.x,
                point.y,
                radius,
                zone_color
            )

    def on_draw(self):

        self.clear()

        # Sidebar
        arcade.draw_rect_filled(
            arcade.XYWH(
                SIDEBAR_WIDTH / 2,
                self.height / 2,
                SIDEBAR_WIDTH,
                self.height
            ),
            arcade.color.DARK_GREEN
        )

        # Background image
        arcade.draw_texture_rect(
            self.background,
            arcade.LBWH(
                SIDEBAR_WIDTH,
                0,
                MAP_WIDTH,
                self.height
            )
        )

        # Draw the red exclusion band first so the spline stays visible.
        self.draw_exclusion_zone()

        # Draw spline
        self.track.draw(draw_editing_nodes=True)

        # Draw UI
        self.ui_manager.draw()

        # Draw save map pop up
        if self.show_save_pop_up:
            self.save_text.draw()

    # Theses are the functions that control the mouse
    # when interacting with the spline in the map editor
    def on_mouse_press(self, x, y, button, modifiers):

        if button != arcade.MOUSE_BUTTON_LEFT:
            return

        if x < SIDEBAR_WIDTH:
            # Clicking a UI control deselects the current spline node.
            self.track.selected = None
            self.dragging = False
            return

        # Find the closest existing node
        closest_index = None
        closest_distance = NODE_RADIUS

        for index, node in enumerate(self.track.nodes):

            distance = math.hypot(
                node.x - x,
                node.y - y
            )

            if distance < closest_distance:
                closest_distance = distance
                closest_index = index

        if closest_index is not None:

            self.track.selected = closest_index
            self.dragging = True

        else:

            self.track.selected = None
            self.track.add_node((x, y))

    def on_mouse_drag(self, _x, _y, dx, dy, _buttons, _modifiers):
        if self.dragging:
            self.track.move_selected(dx, dy)

    def on_mouse_release(self, x, y, button, modifiers):
        self.dragging = False

    def on_key_press(self, symbol, modifiers):
        # Let the text fields handle Delete and Backspace while they are active.
        if self.title_input.active or self.radius_input.active:
            return

        if symbol in (arcade.key.DELETE, arcade.key.BACKSPACE):
            if self.track.selected is not None:
                self.track.delete_selected()
                self.dragging = False


def main():

    window = arcade.Window(
        WINDOW_WIDTH,
        WINDOW_HEIGHT,
        WINDOW_TITLE
    )

    from title import Title

    window.show_view(LandingView(Title))

    arcade.run()


if __name__ == "__main__":
    main()
