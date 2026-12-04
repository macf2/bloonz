import arcade
import arcade.gui
from map_editor.map_editor_landing_page import LandingView

from world import World

# MF: TODO: Eventually we will have a function called like get_maps that will
# query the firebase and add to this
MAPS = [
    'save 1',
    'save 2',
    "Bob's custom map",
    'Jimmys map v 3.0'
]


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
        self.background = arcade.load_texture("assets/title_screen.jpeg")
        # MF: TODO: this is just the defaultt map, maybe make it so that the user cannot
        # play without selecting a map, EX: the button doesnt show up until a map is
        # selected
        self.selected_map = MAPS[0]

        self.ui = arcade.gui.UIManager()
        anchor = self.ui.add(arcade.gui.UIAnchorLayout())
        box = anchor.add(arcade.gui.UIBoxLayout(space_between=20))

        # Map dropdown menu
        map_dropdown = anchor.add(
            arcade.gui.UIDropdown(
                default=self.selected_map,
                options=MAPS,
                width=300,
                height=45,
            ),
            anchor_x="right",
            anchor_y="center",
            align_y=140,
            align_x=-100
        )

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
        def on_map_editor_click(event):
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
