"""A simple turtle arcade game.

You control the green turtle and try to dodge the moving enemies.
Use the menu buttons to start, change difficulty, or view help.
"""

import turtle
import random
import time


WIDTH, HEIGHT = 900, 600  # Window size
COLORS = [
	"red",
	"blue",
	"green",
	"orange",
	"purple",
	"yellow",
	"cyan",
	"magenta",
]


# Button is a clickable rectangle drawn with turtle.
# We use it for the menu UI (Play, Difficulty, Help, Quit).


class Button:
	def __init__(self, x, y, w, h, label, bg="#333", fg="white"):
		# Save position, size, text, and colors.
		self.x, self.y, self.w, self.h = x, y, w, h
		self.label = label
		self.bg, self.fg = bg, fg
		# A hidden turtle used only to draw the button.
		self.drawer = turtle.Turtle(visible=False)
		self.drawer.penup()

	def draw(self):
		# Draw the button box and the label text.
		d = self.drawer
		d.clear()
		d.goto(self.x - self.w / 2, self.y - self.h / 2)
		d.color(self.bg)
		d.begin_fill()
		d.pendown()
		for _ in range(2):
			d.forward(self.w)
			d.left(90)
			d.forward(self.h)
			d.left(90)
		d.end_fill()
		d.penup()
		d.color(self.fg)
		d.goto(self.x, self.y - 10)
		d.write(self.label, align="center", font=("Arial", 18, "bold"))

	def contains(self, px, py):
		# Return True if a click point (px, py) is inside this button.
		return (self.x - self.w / 2 <= px <= self.x + self.w / 2) and (
			self.y - self.h / 2 <= py <= self.y + self.h / 2
		)


class HUD:
	def __init__(self):
		# A hidden turtle used for writing text (title, help, score).
		self.writer = turtle.Turtle(visible=False)
		self.writer.penup()
		self.writer.color("#111")

	def title(self, text):
		# Show a big title near the top.
		self.writer.goto(0, HEIGHT // 2 - 60)
		self.writer.write(text, align="center", font=("Arial", 28, "bold"))

	def info(self, text):
		# Show smaller info text under the title.
		self.writer.goto(0, HEIGHT // 2 - 100)
		self.writer.write(text, align="center", font=("Arial", 14, "normal"))

	def clear(self):
		# Remove any text currently on screen.
		self.writer.clear()

	def status(self, score, level, lives):
		# Show the live game status (score/level/lives) in the corner.
		self.writer.goto(-WIDTH // 2 + 20, HEIGHT // 2 - 40)
		self.writer.write(
			f"Score: {score}    Level: {level}    Lives: {lives}",
			align="left",
			font=("Arial", 14, "bold"),
		)


class Player:
	def __init__(self):
		# The player is a green turtle you control.
		self.t = turtle.Turtle(shape="turtle")
		self.t.color("#2c7")
		self.t.penup()
		self.t.speed(0)
		self.t.goto(-WIDTH // 4, 0)
		# Movement speed and direction (dx/dy is -1, 0, or 1).
		self.speed = 7
		self.dx, self.dy = 0, 0

	def set_dir(self, dx, dy):
		# Set the direction the player should move.
		self.dx, self.dy = dx, dy

	def stop(self):
		# Stop moving.
		self.dx, self.dy = 0, 0

	def move(self):
		# Move the turtle and keep it inside the window.
		x, y = self.t.xcor() + self.dx * self.speed, self.t.ycor() + self.dy * self.speed
		x = max(-WIDTH // 2 + 20, min(WIDTH // 2 - 20, x))
		y = max(-HEIGHT // 2 + 20, min(HEIGHT // 2 - 20, y))
		self.t.goto(x, y)

	def collide(self, other):
		# Simple collision check (distance between turtles).
		return self.t.distance(other.t) < 20


class Enemy:
	def __init__(self, level):
		# Enemies are colored circles that move across the screen.
		self.t = turtle.Turtle(shape="circle")
		self.t.color(random.choice(COLORS))
		self.t.penup()
		self.t.speed(0)
		# Higher level makes enemies faster.
		self.level = level
		self.reset()

	def reset(self):
		# Put an enemy on a random edge and give it a movement direction.
		side = random.choice(["left", "right", "top", "bottom"])
		if side == "left":
			self.t.goto(-WIDTH // 2 + 10, random.randint(-HEIGHT // 2 + 30, HEIGHT // 2 - 30))
			self.dx, self.dy = random.uniform(2, 4) + self.level * 0.6, random.uniform(-2, 2)
		elif side == "right":
			self.t.goto(WIDTH // 2 - 10, random.randint(-HEIGHT // 2 + 30, HEIGHT // 2 - 30))
			self.dx, self.dy = -(random.uniform(2, 4) + self.level * 0.6), random.uniform(-2, 2)
		elif side == "top":
			self.t.goto(random.randint(-WIDTH // 2 + 30, WIDTH // 2 - 30), HEIGHT // 2 - 10)
			self.dx, self.dy = random.uniform(-2, 2), -(random.uniform(2, 4) + self.level * 0.6)
		else:
			self.t.goto(random.randint(-WIDTH // 2 + 30, WIDTH // 2 - 30), -HEIGHT // 2 + 10)
			self.dx, self.dy = random.uniform(-2, 2), random.uniform(2, 4) + self.level * 0.6

	def move(self):
		# Move the enemy. If it goes off-screen, respawn it.
		x, y = self.t.xcor() + self.dx, self.t.ycor() + self.dy
		if x < -WIDTH // 2 + 5 or x > WIDTH // 2 - 5 or y < -HEIGHT // 2 + 5 or y > HEIGHT // 2 - 5:
			self.reset()
		else:
			self.t.goto(x, y)


class Game:
	def __init__(self):
		# Create the turtle window and initialize game data.
		self.screen = turtle.Screen()
		self.screen.setup(WIDTH, HEIGHT)
		self.screen.title("Turtle Arcade: Dodge!")
		self.screen.bgcolor("#f7f7f7")
		# tracer(False) lets us control screen updates (faster + less flicker).
		self.screen.tracer(False)
		# Game states: MENU, PLAYING, PAUSED, HELP, GAMEOVER
		self.state = "MENU"
		self.hud = HUD()
		self.player = None
		self.enemies = []
		self.score = 0
		self.level = 1
		self.lives = 3
		# Used to update score based on time passed.
		self.last_tick = time.perf_counter()
		# Difficulty changes lives, starting level, and enemy count.
		self.difficulty = "Normal"
		self.buttons = []
		self._bind_controls()

	def _bind_controls(self):
		# Keyboard movement + mouse clicks for menu.
		s = self.screen
		s.listen()
		s.onkeypress(lambda: self._dir(-1, 0), "Left")
		s.onkeypress(lambda: self._dir(1, 0), "Right")
		s.onkeypress(lambda: self._dir(0, 1), "Up")
		s.onkeypress(lambda: self._dir(0, -1), "Down")
		s.onkeypress(self._stop, "space")
		s.onkeypress(self._pause_toggle, "p")
		s.onclick(self._on_click, btn=1)

	def _dir(self, dx, dy):
		# Only allow movement while actually playing.
		if self.state == "PLAYING" and self.player:
			self.player.set_dir(dx, dy)

	def _stop(self):
		# Stop moving while playing.
		if self.state == "PLAYING" and self.player:
			self.player.stop()

	def _pause_toggle(self):
		# Press P to pause/resume.
		if self.state == "PLAYING":
			self.state = "PAUSED"
		elif self.state == "PAUSED":
			self.state = "PLAYING"

	def _on_click(self, x, y):
		# Handle menu clicks and "click to go back" screens.
		if self.state == "MENU":
			for b in self.buttons:
				if b.contains(x, y):
					if b.label == "Play":
						self.start_game()
					elif b.label == "Difficulty":
						self.cycle_difficulty()
						self.draw_menu()
					elif b.label == "Help":
						self.show_help()
					elif b.label == "Quit":
						self.screen.bye()
		elif self.state in ("HELP", "GAMEOVER"):
			self.state = "MENU"
			self.draw_menu()

	def draw_menu(self):
		# Clear the screen and draw the main menu buttons.
		self.screen.clear()
		self.screen.bgcolor("#f0f4ff")
		self.screen.tracer(False)
		self.hud.clear()
		self.hud.title("Turtle Arcade")
		self.hud.info("Click a button below. Difficulty: " + self.difficulty)

		self.buttons = [
			Button(0, 70, 220, 60, "Play", bg="#2b8a3e"),
			Button(0, 0, 220, 60, "Difficulty", bg="#1c7ed6"),
			Button(0, -70, 220, 60, "Help", bg="#845ef7"),
			Button(0, -140, 220, 60, "Quit", bg="#e03131"),
		]
		for b in self.buttons:
			b.draw()

		# Ensure controls remain bound after clears
		self._bind_controls()
		self.screen.tracer(True)

	def cycle_difficulty(self):
		# Switch difficulty in a loop: Easy -> Normal -> Hard -> Easy
		order = ["Easy", "Normal", "Hard"]
		i = order.index(self.difficulty)
		self.difficulty = order[(i + 1) % len(order)]

	def start_game(self):
		# Start/restart the game using the current difficulty settings.
		self.screen.clear()
		self.screen.bgcolor("#ffffff")
		self.screen.tracer(False)
		self.hud.clear()
		self.player = Player()
		self.enemies = []
		self.score = 0
		# Difficulty changes starting level, lives, and number of enemies.
		self.level = {"Easy": 1, "Normal": 2, "Hard": 3}[self.difficulty]
		self.lives = {"Easy": 5, "Normal": 3, "Hard": 2}[self.difficulty]
		count = {"Easy": 6, "Normal": 9, "Hard": 12}[self.difficulty]
		for _ in range(count):
			self.enemies.append(Enemy(self.level))
		self.state = "PLAYING"
		# Rebind controls in case clear removed handlers
		self._bind_controls()
		self.screen.tracer(True)
		self.last_tick = time.perf_counter()
		self.tick()

	def show_help(self):
		# Show the instructions screen.
		self.screen.clear()
		self.screen.bgcolor("#f7fff7")
		self.screen.tracer(False)
		self.hud.clear()
		self.hud.title("How to Play")
		helper = turtle.Turtle(visible=False)
		helper.penup()
		helper.color("#222")
		lines = [
			"Arrow keys: Move",
			"Space: Stop",
			"P: Pause/Resume",
			"Avoid colored enemies and survive for a high score.",
			"Click anywhere to return to menu.",
		]
		y = HEIGHT // 2 - 160
		for line in lines:
			helper.goto(0, y)
			helper.write(line, align="center", font=("Arial", 14, "normal"))
			y -= 30
		# Rebind click handler to return to menu
		self._bind_controls()
		self.screen.tracer(True)
		self.state = "HELP"

	def end_game(self, reason="hit"):
		# Show the game over screen.
		self.state = "GAMEOVER"
		self.screen.tracer(False)
		self.hud.clear()
		banner = turtle.Turtle(visible=False)
		banner.penup()
		banner.color("#111")
		banner.goto(0, 60)
		banner.write("Game Over", align="center", font=("Arial", 28, "bold"))
		banner.goto(0, 20)
		banner.write(
			f"Score: {self.score}   Level: {self.level}   Difficulty: {self.difficulty}",
			align="center",
			font=("Arial", 14, "normal"),
		)
		banner.goto(0, -40)
		banner.write("Click to return to menu", align="center", font=("Arial", 14, "italic"))
		self.screen.tracer(True)

	def tick(self):
		# Main game loop: move things, check collisions, update score, redraw HUD.
		if self.state == "PLAYING":
			self.player.move()
			for e in self.enemies:
				e.move()
				if self.player.collide(e):
					# Player got hit: lose a life and respawn that enemy.
					self.lives -= 1
					e.reset()
					if self.lives <= 0:
						self.end_game()
						return
			# Score increases over time (the longer you survive, the higher the score).
			now = time.perf_counter()
			dt = now - self.last_tick
			self.last_tick = now
			self.score += int(dt * 100)
			self.hud.clear()
			self.hud.status(self.score, self.level, self.lives)
		# Run tick again after ~16ms (about 60 updates per second).
		self.screen.ontimer(self.tick, 16)


def main():
	# Create the game and show the menu.
	game = Game()
	game.draw_menu()
	# Keep the window open and let turtle handle events.
	turtle.mainloop()


if __name__ == "__main__":
	main()
