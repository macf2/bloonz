import json

from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path

import arcade
import arcade.color as Color
import arcade.gui
from pyglet.math import Vec2

from bloons.black import BlackBloon
from bloons.blue import BlueBloon
from bloons.green import GreenBloon
from bloons.red import RedBloon
from bloons.white import WhiteBloon
from bloons.yellow import YellowBloon
from monkeys.bomb_tower import BombTower
from monkeys.dart import DartMonkey
from monkeys.ice import IceMonkey
from monkeys.monkey import MonkeyTargetMode
from monkeys.supermonkey import SuperMonkey
from monkeys.tack_shooter import TackShooter
from score_screen import ScoreScreen
from track import Track
from round_engine import RoundEngine
from sprite_utils import make_texture_grayscale
BLOON_BY_NAME = {
    "red": RedBloon,
    "blue": BlueBloon,
    "green": GreenBloon,
    "yellow": YellowBloon,
    "black": BlackBloon,
    "white": WhiteBloon,
}

MONKEY_TYPES = [DartMonkey, TackShooter, BombTower, IceMonkey, SuperMonkey]
BLOON_TYPES = [RedBloon, BlueBloon, GreenBloon,
               YellowBloon, BlackBloon, WhiteBloon]


@dataclass
class MenuItem:
    '''
        MF:
        One buyable monkey in the shop on the right
    '''
    monkey_type: type
    cost: int
    widget: arcade.gui.UIWidget
    icon: arcade.gui.UIImage
    label: arcade.gui.UILabel
    texture: arcade.Texture
    grayed_texture: arcade.Texture


class Stage(Enum):
    '''
        MF:
        This represents what stage the world is in.

        PRE_ROUND:
        The round has not started, monkeys are idle, no bloons.
        You can place/sell monkeys.

        MID_ROUND:
        You are in the middle of the round. Bloons are spawning.
        You can place/sell monkeys.

        This is used in the world.update() method to switch between
        updating the pre/mid round
    '''
    PRE_ROUND = auto()
    MID_ROUND = auto()


class World(arcade.View):

    '''
        MF:
        This class holds all the logic for the game world.
        It is the main screen the player will be in.
        Its what you probably think of when you imagine actually 'playing the game'.
    '''

    def __init__(self, map_folder):
        super().__init__()

        self.map_name = Path(map_folder).name
        self.load_map(map_folder)

        self.bloons = arcade.SpriteList()
        self.monkeys = arcade.SpriteList()
        self.projectiles = arcade.SpriteList()

        self.stage = Stage.PRE_ROUND
        self.round = 1
        self.money = 650
        self.lives = 40
        self.money_spent = 0

        self.mouse_position = Vec2()

        self.round_engine = RoundEngine.from_file(
            "rounds.json", self.spawn_bloon)

        self.init_ui()

    def load_map(self, map_folder):
        self.background = arcade.load_texture(
            str(map_folder / "background.jpg"))

        points = json.loads((map_folder / "track.json").read_text())["points"]

        map_info = json.loads((map_folder / "map_info.json").read_text())

        self.track = Track(map_info["tower_exclusion_radius"])

        # MF: SInce points are stored in normalized coordinates relative to window size
        # we have to convert them to pixels
        for x, y in points:
            self.track.add_node(
                (x * self.window.width, y * self.window.height))

    def init_ui(self):
        self.selected_monkey = None
        self.placing = None
        self.ghost = None
        self.ui = arcade.gui.UIManager()
        anchor = self.ui.add(arcade.gui.UIAnchorLayout())

        # MF: FIXME: Jankeyness: the tower menu takes up the right side, so anything
        # in the right corners is pushed left of it by this much
        # this cna probably be fixed by using a camera object
        side_menu_offset = -(150 + 10)

        self.money_label = anchor.add(
            arcade.gui.UILabel(
                text="",
                width=260,
                height=34,
                font_size=20,
                bold=True
            ),
            anchor_x="left",
            anchor_y="top",
            align_x=10,
            align_y=-10
        )

        self.lives_label = anchor.add(
            arcade.gui.UILabel(
                text="",
                width=260,
                height=34,
                font_size=20,
                bold=True
            ),
            anchor_x="left",
            anchor_y="top",
            align_x=10,
            align_y=-44
        )

        self.round_label = anchor.add(
            arcade.gui.UILabel(
                text="",
                width=260,
                height=34,
                font_size=20,
                bold=True
            ),
            anchor_x="left",
            anchor_y="top",
            align_x=10,
            align_y=-78
        )

        # MF: Start button
        self.start_button = anchor.add(
            arcade.gui.UIFlatButton(
                text="Start round",
                width=150,
                height=100
            ),
            anchor_x="right",
            align_x=side_menu_offset,
            anchor_y="bottom",
            align_y=10,
        )

        @self.start_button.event("on_click")
        def start_button_click(_event):
            self.start_round()

        # MF: Back to title button
        self.title_button = anchor.add(
            arcade.gui.UIFlatButton(
                text="Back to title",
                width=150,
                height=50
            ),
            anchor_x="right",
            align_x=side_menu_offset,
            anchor_y="top",
            align_y=-10,
        )

        @self.title_button.event("on_click")
        def title_button_click(_event):
            self.go_to_title()

        # Nico: The menu on the right that holds the buyable towers
        self.side_menu = anchor.add(
            arcade.gui.UIGridLayout(
                column_count=2,
                row_count=(len(MONKEY_TYPES)+1) // 2,
                horizontal_spacing=10,
                vertical_spacing=10,
                align_vertical="top",
                width=150,
                height=540,
                size_hint=None
            ).with_background(color=(40, 40, 40)).with_padding(all=10),
            anchor_x="right",
            anchor_y="center",
        )

        # Nico: For each tower, add an icon to the menu
        self.menu_items = []
        for i, monkey_type in enumerate(MONKEY_TYPES):
            # MF: Because each monkey is a subclass, we have to create a dummy instance
            # to get constant attributes like cost, radius, sprite path, etc
            dummy_instance = monkey_type(Vec2())

            icon = arcade.gui.UIImage(
                texture=dummy_instance.texture,
                height=48,
                width=48
            )
            label = arcade.gui.UILabel(
                text=f"${dummy_instance.cost}",
                font_size=14
            )
            buyable_tower = arcade.gui.UIBoxLayout(
                children=[icon, label]
            )

            self.side_menu.add(buyable_tower, column=i % 2, row=i // 2)
            self.menu_items.append(MenuItem(
                monkey_type=monkey_type,
                cost=dummy_instance.cost,
                widget=buyable_tower,
                icon=icon,
                label=label,
                texture=dummy_instance.texture,
                grayed_texture=make_texture_grayscale(dummy_instance.texture),
            ))

        # upgrade menu

        self.upgrade_title = arcade.gui.UILabel(
            "Tower Upgrades", width=130, font_size=14, bold=True)
        self.upgrade_buttons = []
        self.sell_label = arcade.gui.UILabel(
            "", width=130, height=20, font_size=14, bold=True)
        self.sell_hint = arcade.gui.UILabel(
            "Right-click tower to sell", width=130, height=30, font_size=10,
            text_color=(170, 170, 170), multiline=True)

        for i in range(2):
            upgrade_button = arcade.gui.UIFlatButton(
                text="Upgrade", width=130, height=130, multiline=True)
            self.upgrade_buttons.append(upgrade_button)
            self.bind_upgrade_button(upgrade_button, i)

        self.target_button = arcade.gui.UIFlatButton(
            text="Target: Close", width=130, height=40)

        @self.target_button.event("on_click")
        def target_button_click(_event):
            self.cycle_targeting_mode()

        self.upgrade_menu = anchor.add(arcade.gui.UIBoxLayout(
            children=[self.upgrade_title, *
                      self.upgrade_buttons, self.target_button, self.sell_label,
                      self.sell_hint],
            space_between=10,
            width=150,
            height=540,
            size_hint=None).with_background(color=(40, 40, 40)).with_padding(all=10),
            anchor_x="right",
            anchor_y="center",
        )

        self.upgrade_menu.visible = False

    def bind_upgrade_button(self, button, slot):
        # so ugrades go in the right slot
        @button.event("on_click")
        def upgrade_button_click(_event):
            self.buy_upgrade(slot)

    def buy_upgrade(self, slot):
        monkey = self.selected_monkey
        if monkey is None or slot >= len(monkey.UPGRADES):
            return

        upgrade = monkey.UPGRADES[slot]
        if upgrade in monkey.purchased_upgrades or self.money < upgrade.cost:
            return

        self.money -= upgrade.cost
        self.money_spent += upgrade.cost
        upgrade.apply(monkey)
        monkey.purchased_upgrades.add(upgrade)
        self.update_ui()

    def on_update(self, delta_time):
        self.update_ui()

        # MF: Per stage updates
        match self.stage:
            case Stage.PRE_ROUND:
                pass

            case Stage.MID_ROUND:
                self.update_mid_round(delta_time)

    def on_draw(self):
        self.clear()

        # Isaac: Draws Background image
        arcade.draw_texture_rect(
            self.background,
            arcade.LBWH(
                0,
                0,
                self.window.width,
                self.window.height
            )
        )

        self.track.draw()

        self.bloons.draw(pixelated=True)
        self.monkeys.draw(pixelated=True)
        self.projectiles.draw(pixelated=True)

        # Nico: Draw the selected monkey's shoot radius
        if self.selected_monkey:
            m = self.selected_monkey
            arcade.draw_circle_outline(
                m.position.x,
                m.position.y,
                m.target_range,
                Color.YELLOW)

        # Nico: Color the ghost monkey RED if its unable to be placed
        if self.placing:
            self.ghost.position = self.mouse_position

            if self.check_if_monkey_collides_with_something(self.ghost, self.ghost.position):
                self.ghost.color = Color.RED
            else:
                self.ghost.color = Color.WHITE

            arcade.draw_sprite(self.ghost, pixelated=True)
            arcade.draw_circle_outline(
                self.ghost.position.x,
                self.ghost.position.y,
                self.ghost.target_range,
                Color.YELLOW)

        self.ui.draw()

    def update_ui(self):
        self.money_label.text = f"Money: {self.money}"
        self.lives_label.text = f"Lives: {self.lives}"
        self.round_label.text = f"Round: {self.round} / {len(self.round_engine.rounds)}"

        # MF: color monkeys in shop gray if oyu cant afford them
        for item in self.menu_items:
            affordable = item.cost <= self.money
            item.icon.texture = item.texture if affordable else item.grayed_texture
            item.label.update_font(
                font_color=Color.WHITE if affordable else Color.GRAY)

        # Money changes mid round, so what is affordable can change at any time
        if self.selected_monkey:
            self.update_upgrade_buttons()

    def select_monkey(self, monkey=None):
        self.selected_monkey = monkey
        self.upgrade_menu.visible = monkey is not None
        self.side_menu.visible = monkey is None

        if monkey is None:
            return
        self.upgrade_title.text = type(monkey).__name__
        self.update_upgrade_buttons()

    def cycle_targeting_mode(self):
        monkey = self.selected_monkey
        if monkey is None:
            return
        modes = list(MonkeyTargetMode)
        index = modes.index(monkey.targeting_mode)
        monkey.targeting_mode = modes[(index + 1) % len(modes)]
        self.update_upgrade_buttons()

    def update_upgrade_buttons(self):
        monkey = self.selected_monkey
        self.target_button.text = f"Target: {monkey.targeting_mode.name.title()}"
        self.sell_label.text = f"Sell: ${monkey.sell_value()}"

        for i, button in enumerate(self.upgrade_buttons):
            if i >= len(monkey.UPGRADES):
                button.text = "No upgrade"
                button.disabled = True
                continue

            upgrade = monkey.UPGRADES[i]
            bought = upgrade in monkey.purchased_upgrades
            price = "Bought" if bought else f"${upgrade.cost}"
            button.text = f"{upgrade.name}\n{price}"
            button.disabled = bought or self.money < upgrade.cost

    def show_score_screen(self, won):
        score = (self.round - 1) * 100 + max(self.lives, 0) * 10
        self.window.show_view(ScoreScreen(
            self.map_name, score, won, max(self.lives, 0), self.money_spent))

    def go_to_title(self):
        # MF: TODO: do something about circular dependency
        from title import Title
        self.window.show_view(Title())

    def start_round(self):
        if not self.round_engine.start_next_round():
            print("No more rounds")
            return

        print("Started round")
        self.stage = Stage.MID_ROUND
        self.start_button.visible = False

    def check_if_monkey_collides_with_something(self, monkey, position):

        can_place = True

        # MF: Check intersection with track
        d = monkey.collision_radius + self.track.collision_radius
        can_place &= d < self.track.distance_to(position)

        # MF: Check collision with other monkey
        can_place &= not arcade.check_for_collision_with_list(
            monkey, self.monkeys)

        return not can_place

    def try_place_monkey(self, monkey_class, position):
        monkey = monkey_class(position)

        if self.money < monkey.cost:
            return

        if self.check_if_monkey_collides_with_something(monkey, position):
            print("Too close")
        else:
            self.monkeys.append(monkey)
            self.money -= monkey.cost
            self.money_spent += monkey.cost

    def update_mid_round(self, dt):
        if self.lives <= 0:
            print("you are dead!")
            self.show_score_screen(won=False)
            return

        # Round engine
        self.round_engine.update(dt)

        self.monkeys.update(dt, self.bloons, self.projectiles)
        self.monkeys.update_animation(dt)
        self.bloons.update(dt, self.track)
        self.projectiles.update(dt, self.bloons)

        self.remove_dead_entities()

        if self.round_engine.spawning_done() and len(self.bloons) == 0:
            self.end_round()

    def spawn_bloon(self, bloon_type):  # Nico: spawning with round engine
        self.bloons.append(BLOON_BY_NAME[bloon_type](0.0))

    def end_round(self):
        self.projectiles.clear()
        self.money += (100 - self.round)
        self.round += 1
        self.stage = Stage.PRE_ROUND
        self.start_button.visible = True

        if not self.round_engine.has_next_round():
            print("You win!")
            self.show_score_screen(won=True)

    def remove_dead_entities(self):
        for bloon in list(self.bloons):
            if bloon.dead:
                self.money += 1
                for child in bloon.get_children(self.track):
                    self.bloons.append(child)
                bloon.remove_from_sprite_lists()
            if bloon.leaked:
                self.lives -= bloon.rbe
                bloon.remove_from_sprite_lists()

        for projectile in list(self.projectiles):
            if projectile.dead:
                projectile.remove_from_sprite_lists()

    def on_show_view(self):
        self.ui.enable()

    def on_hide_view(self):
        self.ui.disable()

    def on_mouse_press(self, x, y, button, modifiers):

        # Nico: First check for deleting a monkey
        if button == arcade.MOUSE_BUTTON_RIGHT:

            hits = arcade.get_sprites_at_point((x, y), self.monkeys)

            if hits:
                monkey = hits[0]
                self.money += monkey.sell_value()
                monkey.kill()
                self.select_monkey()

            return

        # Nico: Next check if clicking menu
        if self.side_menu.visible:
            for item in self.menu_items:
                monkey_type = item.monkey_type
                if item.widget.rect.point_in_rect((x, y)):
                    if self.money >= item.cost:
                        self.placing = monkey_type
                        self.ghost = monkey_type(self.mouse_position)
                        self.ghost.alpha = 128
                        self.select_monkey()
                        print(self.placing)
                    return

        # Clicks on the upgrade panel's background should not deselect
        if self.upgrade_menu.visible and self.upgrade_menu.rect.point_in_rect((x, y)):
            return

        # Nico: Otherwise try to select a monkey on the map
        hits = arcade.get_sprites_at_point((x, y), self.monkeys)
        self.select_monkey(hits[0] if hits else None)

    def on_mouse_motion(self, x, y, dx, dy):
        self.mouse_position = Vec2(x, y)

    def on_mouse_drag(self, x, y, _dx, _dy, _buttons, _modifiers):
        self.mouse_position = Vec2(x, y)

    def on_mouse_release(self, x, y, button, modifiers):
        if self.placing:
            if (x, y) not in self.side_menu.rect:
                self.try_place_monkey(self.placing, self.mouse_position)

            self.placing = None
