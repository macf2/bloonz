import arcade
import arcade.gui
from map_editor.map_editor_landing_page import LandingView

from world import World


from map_store import get_map_list, download_map


class Title(arcade.View):
    '''
        MF: 
        This is the title view.
        This classes hold all the logic for when the game is in the title. 
        Its responsible for selecting maps and transitioning to the world.
        It is the initial landing screen for the game.
    '''

    def __init__(self):
        super().__init__(background_color=(20, 20, 40))

        self.maps = get_map_list()
        options = list(self.maps) or ["No maps found"]
        self.selected_map = options[0]

        self.background = arcade.load_texture("assets/title_screen.jpeg")

        self.ui = arcade.gui.UIManager()
        anchor = self.ui.add(arcade.gui.UIAnchorLayout())
        _box = anchor.add(arcade.gui.UIBoxLayout(space_between=20))

        # Map dropdown menu
        map_dropdown = anchor.add(
            arcade.gui.UIDropdown(
                default=self.selected_map,
                options=options,
                width=300,
                height=45,
            ),
            anchor_x="right",
            anchor_y="center",
            align_y=140,
            align_x=-100
        )
        @map_dropdown.event("on_change")
        def on_map_change(event):
            self.selected_map = event.new_value

        # Play button
        play_button = anchor.add(
            arcade.gui.UIFlatButton(
                text="Play Selected",
                width=200,
                height=45
            ),
            anchor_x="right",
            anchor_y="center",
            align_y=40,
            align_x=-150
        )

        @play_button.event("on_click")
        def play_button_click(_event):
            if self.selected_map not in self.maps:
                return
            map_folder = download_map(self.selected_map)
            self.window.show_view(World(map_folder))

        # Map editor button
        map_editor_button = anchor.add(
            arcade.gui.UIFlatButton(
                text="Map Editor",
                width=200,
                height=45
            ),
            anchor_x="right",
            anchor_y="center",
            align_y=90,
            align_x=-150
        )

        @map_editor_button.event("on_click")
        def on_map_editor_click(_event):
            self.window.show_view(LandingView(Title))

    def on_show_view(self):
        self.ui.enable()

    def on_hide_view(self):
        self.ui.disable()

    def on_draw(self):
        self.clear()

        arcade.draw_texture_rect(
            self.background,
            arcade.LBWH(0, 0, self.window.width, self.window.height)
        )

        self.ui.draw()
