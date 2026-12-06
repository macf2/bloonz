import string

import arcade

from high_scores import submit_score, get_top_scores

INITIALS_LENGTH = 3


class ScoreScreen(arcade.View):
    '''
        Arcade style high score screen to enter your initials into 
        so your score and initials can be uploaded to the firebase
    '''

    def __init__(self, map_name, score, won, lives_left, money_spent):
        super().__init__(background_color=(20, 20, 40))
        self.map_name = map_name
        self.score = score
        self.title = "You Win!" if won else "Game Over"
        self.stats = f"Lives left: {lives_left}   Money spent: {money_spent}"
        self.initials = ""
        self.submitted = False
        self.scores = []

    def on_text(self, text):
        if self.submitted:
            return
        for char in text.upper():
            if char in string.ascii_uppercase + string.digits \
                    and len(self.initials) < INITIALS_LENGTH:
                self.initials += char

    def on_key_press(self, symbol, modifiers):
        if self.submitted:
            if symbol in (arcade.key.ENTER, arcade.key.RETURN):
                from title import Title
                self.window.show_view(Title())
            return
        if symbol == arcade.key.BACKSPACE:
            self.initials = self.initials[:-1]
        elif symbol in (arcade.key.ENTER, arcade.key.RETURN) \
                and len(self.initials) == INITIALS_LENGTH:
            submit_score(self.map_name, self.initials, self.score)
            self.scores = get_top_scores(self.map_name)
            self.submitted = True

    def on_draw(self):
        self.clear()
        cx = self.window.width / 2
        top = self.window.height

        def text(msg, y, size, color=arcade.color.WHITE, bold=False):
            arcade.draw_text(msg, cx, y, color, size, bold=bold,
                             anchor_x="center", anchor_y="center")

        text(self.title, top - 60, 44, bold=True)
        text(f"Score: {self.score}", top - 110, 24, arcade.color.YELLOW)
        text(self.stats, top - 145, 16)

        if not self.submitted:
            text("ENTER YOUR INITIALS", top - 215, 22)
            shown = self.initials.ljust(INITIALS_LENGTH, "_")
            text(" ".join(shown), top - 280, 56, arcade.color.CYAN, True)
            return

        text(f"TOP SCORES - {self.map_name}", top - 200, 22)
        if not self.scores:
            text("No scores available", top - 240, 16)
        for i, (name, score) in enumerate(self.scores):
            color = arcade.color.YELLOW if i == 0 else arcade.color.WHITE
            text(f"{i + 1:>2}.  {name}   {score:>6}", top - 235 - i * 24,
                 16, color)
        text("Press Enter to return to title", 25, 14,
             arcade.color.LIGHT_GRAY)
