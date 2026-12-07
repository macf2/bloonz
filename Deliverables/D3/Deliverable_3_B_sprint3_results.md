Instructions: Include also a short document describing (briefly) for each task from your list of sprint tasks either that you implemented the task, and how I can see the results; or that you did not implement the task, and describe why you did not do so.
-------
https://github.com/macf2/bloonz/tree/main
-------
# Mac: 
I did some pylint cleaning, you cant see this in the final product. I did some world UI changes by moving the stats (round, money, lives) to the top left corners, the play button to the bottom right, and made the monkeys in the shop go gray when you cant afford them. I added throwing and explosion animations to monkeys and projectiles. I also set up the firebase. I also did some more code improvement, I left a lot of code mediocre even after the first refactor. most notably the monkey/projectile interface. It was very messy even after the refactor; all the monkey subclasses duplicated code to shoot stuff.  

In our sprint 3 goals we listed custom rounds and towers as an optional nice to have. We did not implement any custom rounds or towers outside of what is in the real bloons game. However, we designed our code in a way where that is easy to do. 

# Isaac: 
I worked on improving the UI of the game adding a title screen with a better layout and some cover art. I also added the ability to put an exclusion radius around the path the balloons travel on so you can't place monkey's directly next to the balloon path. You can see this feature when you run main.py select the default map and press "Play selected" to play the game. You can also go into the map editor by running main.py selecting map editor and either select an existing map to edit or create a new one. Place the spline with your mouse and edit the exclusion radius in the side menu. To delete nodes click the node with your mouse and press backspace give the map a title and save it then go play. The max radius is 40 anything more was to wide and not putting a limit on could crash computers if you accidentally input to large of a number.

We didn't add any of our optionals because of time.

# Nico:
I worked on making the towers all have upgrades just like the real game. If you click a tower, you will see 1-2 upgrades you can unlock for it (super monkey only has one, the same as the base game). Upgrading a tower also increases it's sell on value. I also made the round engine that replicates the original 50 rounds, so now each round has different bloon spawns that it reads from a JSON and the game gets harder as it goes on, you also gain money per round completed. The round engine is built out to be expandable. I also implemented the win/loss screen with arcade style highscore recording, the highscore is calculated based on the round you reached and the amount of lives you had left. I also made it so you can switch the tower targeting mode in the side menu.

We achieved all of our main goals for the sprint but did not implement the optional add ons, such as custom rounds and more towers, however, none of these are in the base game to begin with.
