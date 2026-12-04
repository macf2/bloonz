# import json
# from pathlib import Path
# import sys
# import shutil
# import tkinter as tk
# from tkinter import filedialog
# import subprocess
# import platform
# import re

# # Add the parent 'bloonz' folder to search path
# parent_dir = Path(__file__).resolve().parent.parent
# sys.path.append(str(parent_dir))

# import arcade
# import arcade.gui
# from track import Track

# WINDOW_WIDTH = 960
# WINDOW_HEIGHT = 540
# WINDOW_TITLE = "Bloonz Map Editor"

# SIDEBAR_WIDTH = 250
# MAP_WIDTH = WINDOW_WIDTH - SIDEBAR_WIDTH
# SELECTION_DISTANCE = 15
# MAX_EXCLUSION_RADIUS = 40.0

# # Class representing the map editor window 
# # where the spline is placed and custom map image is uploaded
# class MapEditor(arcade.Window):

#     def __init__(self):
#         super().__init__(
#             WINDOW_WIDTH,
#             WINDOW_HEIGHT,
#             WINDOW_TITLE
#         )

#         arcade.resources.add_resource_handle(
#             "assets",
#             parent_dir / "assets"
#         )

#         # Main maps directory
#         self.maps_folder = parent_dir / "assets" / "maps"
#         self.maps_folder.mkdir(parents=True, exist_ok=True)

#         # Default background shown when editor starts
#         self.default_background_path = (
#             self.maps_folder / "default_map_select.png"
#         )

#         if not self.default_background_path.exists():
#             raise FileNotFoundError(
#                 f"Default map image not found: "
#                 f"{self.default_background_path}"
#             )

#         self.background = arcade.load_texture(
#             str(self.default_background_path)
#         )

#         # Currently selected image
#         self.selected_image_path = None
#         self.map_image_name = None

#         # Map information
#         self.map_title = "Untitled Map"

#         # Track and tower-placement exclusion zone
#         self.track = Track()
#         self.dragging = False
#         self.exclusion_radius = 40.0

#         # Main UI manager
#         self.ui_manager = arcade.gui.UIManager()
#         self.ui_manager.enable()

#         # Side bar 
#         anchor = arcade.gui.UIAnchorLayout()

#         # Map title label
#         title_label = arcade.gui.UILabel(
#             text="Map Title",
#             width=210,
#             height=25,
#             font_size=16
#         )

#         anchor.add(
#             title_label,
#             anchor_x="left",
#             anchor_y="top",
#             align_x=20,
#             align_y=-55
#         )

#         # Map title input
#         self.title_input = arcade.gui.UIInputText(
#             text=self.map_title,
#             width=210,
#             height=35
#         )

#         anchor.add(
#             self.title_input,
#             anchor_x="left",
#             anchor_y="top",
#             align_x=20,
#             align_y=-95
#         )

#         # Select image button
#         image_button = arcade.gui.UIFlatButton(
#             text="Select Image",
#             width=210,
#             height=40
#         )

#         @image_button.event("on_click")
#         def on_image(event):
#             self.select_image()

#         anchor.add(
#             image_button,
#             anchor_x="left",
#             anchor_y="top",
#             align_x=20,
#             align_y=-155
#         )

#         # Tower exclusion radius label
#         radius_label = arcade.gui.UILabel(
#             text="Tower Exclusion Radius (pixels)",
#             width=210,
#             height=25,
#             font_size=13
#         )

#         anchor.add(
#             radius_label,
#             anchor_x="left",
#             anchor_y="top",
#             align_x=20,
#             align_y=-215
#         )

#         # Editable exclusion radius
#         self.radius_input = arcade.gui.UIInputText(
#             text=str(int(self.exclusion_radius)),
#             width=210,
#             height=35
#         )

#         anchor.add(
#             self.radius_input,
#             anchor_x="left",
#             anchor_y="top",
#             align_x=20,
#             align_y=-250
#         )

#         # Save map button
#         save_button = arcade.gui.UIFlatButton(
#             text="Save Map",
#             width=210,
#             height=40
#         )

#         @save_button.event("on_click")
#         def on_save(event):
#             self.save_map()

#         anchor.add(
#             save_button,
#             anchor_x="left",
#             anchor_y="top",
#             align_x=20,
#             align_y=-310
#         )

#         self.ui_manager.add(anchor)

#         print("Map editor ready.")

#     # Code that is used to run file select on MacOS and Windows
#     # TODO: This might not work on windows I haven't tested it yet I just pulled code from tkinter
#     def select_image(self):

#         image_path = None

#         if platform.system() == "Darwin":

#             # Native macOS file picker
#             result = subprocess.run(
#                 [
#                     "osascript",
#                     "-e",
#                     'POSIX path of (choose file with prompt "Select Map Background")'
#                 ],
#                 capture_output=True,
#                 text=True
#             )

#             if result.returncode == 0:
#                 image_path = result.stdout.strip()

#         elif platform.system() == "Windows":

#             # Native Windows file picker
#             root = tk.Tk()
#             root.withdraw()

#             try:
#                 image_path = filedialog.askopenfilename(
#                     title="Select Map Background",
#                     initialdir=str(Path.home() / "Desktop"),
#                     filetypes=[
#                         ("Image Files", "*.png *.jpg *.jpeg"),
#                         ("All Files", "*.*")
#                     ]
#                 )
#             finally:
#                 root.destroy()

#         if image_path:
#             self.load_background(image_path)
#             print("Image successfully selected!")
#         else:
#             print("No image selected.")

#     # Load the background image for the map
#     def load_background(self, source_path):

#         source_path = Path(source_path)

#         # Load selected image for preview
#         self.background = arcade.load_texture(str(source_path))

#         # Remember where the original image is
#         self.selected_image_path = source_path

#         print(f"Background selected: {source_path.name}")

#     def get_map_folder(self):

#         self.map_title = self.title_input.text.strip()

#         if not self.map_title:
#             self.map_title = "Untitled Map"

#         # Remove characters that cannot be used in folder names
#         folder_name = re.sub(
#             r'[<>:"/\\|?*\x00-\x1f]',
#             "",
#             self.map_title
#         ).strip(" .")

#         if not folder_name:
#             folder_name = "Untitled Map"

#         # Create a folder using the map title
#         map_folder = self.maps_folder / folder_name
#         map_folder.mkdir(parents=True, exist_ok=True)

#         return map_folder

#     # Saves the map image, spline coords, and map info
#     def save_map(self):

#         try:
#             self.exclusion_radius = max(
#                 0.0,
#                 min(float(self.radius_input.text), MAX_EXCLUSION_RADIUS)
#             )

#             # Update the text field to show the capped value
#             self.radius_input.text = str(int(self.exclusion_radius))
#         except (ValueError, AttributeError):
#             print("Enter a valid radius between 0 and 40.")
#             return

#         # Require the user to select a background first
#         if self.selected_image_path is None:
#             print("Please select a background image before saving.")
#             return

#         # Create or find the map folder
#         map_folder = self.get_map_folder()

#         # Save background image
#         source = self.selected_image_path

#         destination = map_folder / (
#             "background" + source.suffix.lower()
#         )

#         # Copy selected image into the map folder
#         if source.resolve() != destination.resolve():
#             shutil.copy2(source, destination)

#         self.map_image_name = destination.name

#         # Remove any older background with a different extension
#         for old_image in map_folder.glob("background.*"):
#             if old_image != destination:
#                 old_image.unlink()

#         # Save spline coordinates
#         data = {
#             "points": [
#                 [
#                     (node.x - SIDEBAR_WIDTH) / MAP_WIDTH,
#                     node.y / self.height
#                 ]
#                 for node in self.track.nodes
#             ]
#         }

#         with open(map_folder / "track.json", "w") as file:
#             json.dump(data, file, indent=4)

#         # Save map info
#         # TODO: We might not need this since the maps file name is its title 
#         # but could make sense to keep since it would be easier to read a JSON 
#         # if we need this information for anything
#         map_info = {
#             "title": self.map_title,
#             "background": self.map_image_name,
#             "tower_exclusion_radius": self.exclusion_radius
#         }

#         with open(map_folder / "map_info.json", "w") as file:
#             json.dump(map_info, file, indent=4)

#         print(f"Map '{self.map_title}' saved!")
#         print(f"Location: {map_folder}")

#     def get_exclusion_radius(self):
#         try:
#             radius = float(self.radius_input.text)

#             # Keep the radius between 0 and 40
#             self.exclusion_radius = max(
#                 0.0,
#                 min(radius, MAX_EXCLUSION_RADIUS)
#             )
#         except (ValueError, AttributeError):
#             pass

#         return self.exclusion_radius

#     def draw_exclusion_zone(self):
#         radius = self.get_exclusion_radius()

#         if radius <= 0 or len(self.track.nodes) < 4:
#             return

#         # Sample the same spline used by Track. Draw a thick translucent line
#         # and circles to create a band with rounded joins and ends.
#         points = []
#         t = 0.0
#         step = 0.02

#         while t <= self.track.get_length():
#             point = self.track.get_point_at(t)
#             points.append(point)
#             t += step

#         if len(points) < 2:
#             return

#         zone_color = (255, 0, 0, 75)

#         for first, second in zip(points, points[1:]):
#             arcade.draw_line(
#                 first.x, first.y,
#                 second.x, second.y,
#                 zone_color,
#                 line_width=radius * 2
#             )

#         for point in points:
#             arcade.draw_circle_filled(
#                 point.x,
#                 point.y,
#                 radius,
#                 zone_color
#             )

#     def on_draw(self):

#         self.clear()

#         # Draw sidebar
#         arcade.draw_rect_filled(
#             arcade.XYWH(
#                 SIDEBAR_WIDTH / 2,
#                 self.height / 2,
#                 SIDEBAR_WIDTH,
#                 self.height
#             ),
#             arcade.color.DARK_GREEN
#         )

#         arcade.draw_text(
#             "BLOONZ MAP EDITOR",
#             20,
#             self.height - 35,
#             arcade.color.WHITE,
#             15,
#             bold=True
#         )

#         # Draw map background
#         arcade.draw_texture_rect(
#             self.background,
#             arcade.LBWH(
#                 SIDEBAR_WIDTH,
#                 0,
#                 MAP_WIDTH,
#                 self.height
#             )
#         )

#         # Draw the exclusion zone first so the spline remains visible above it.
#         self.draw_exclusion_zone()

#         # Draw spline
#         self.track.draw()

#         # Draw UI
#         self.ui_manager.draw()

#     def on_close(self):
#         self.ui_manager.disable()
#         super().on_close()

#     # Mouse controls for the map editor page for dragging the spline and clicking buttons
#     def on_mouse_press(self, x, y, button, modifiers):

#         if button != arcade.MOUSE_BUTTON_LEFT:
#             return

#         # Clicking the sidebar deselects the current spline node
#         if x < SIDEBAR_WIDTH:
#             self.track.selected = None
#             self.dragging = False
#             return

#         # Check existing nodes
#         for i, node in enumerate(self.track.nodes):

#             dx = node.x - x
#             dy = node.y - y

#             distance = (dx**2 + dy**2)**0.5

#             if distance <= SELECTION_DISTANCE:
#                 self.track.selected = i
#                 self.dragging = True
#                 return

#         # Add new node
#         self.track.add_node((x, y))
#         self.track.selected = len(self.track.nodes) - 1

#     def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):

#         if self.dragging and self.track.nodes:
#             self.track.move_selected(dx, dy)

#     def on_mouse_release(self, x, y, button, modifiers):

#         if button == arcade.MOUSE_BUTTON_LEFT:
#             self.dragging = False

#     def on_key_press(self, symbol, modifiers):
    
#         # Don't delete nodes while typing in either text field
#         if self.title_input.active or self.radius_input.active:
#             return
    
#         if symbol in (
#             arcade.key.DELETE,
#             arcade.key.BACKSPACE
#         ):
#             if self.track.selected is not None:
#                 self.track.delete_selected()
#                 self.dragging = False


# def main():
#     editor = MapEditor()
#     arcade.run()


# if __name__ == "__main__":
#     main()
