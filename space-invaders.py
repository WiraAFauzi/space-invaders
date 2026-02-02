import turtle
import time
import random
import sys

# =====================
# Screen
# =====================
wn = turtle.Screen()
wn.bgcolor("black")
wn.title("Space Invaders")
wn.setup(800, 600)
wn.tracer(0)

# =====================
# Game state
# =====================
score = 0
lives = 3
level = 1
game_running = True
waiting_input = False

power_up = None
power_up_end = 0

# =====================
# Difficulty base
# =====================
BASE_ALIEN_SPEED = 6
BASE_FIRE_CHANCE = 0.003

alien_speed = BASE_ALIEN_SPEED
alien_fire_chance = BASE_FIRE_CHANCE
alien_direction = 1

# =====================
# Player
# =====================
player = turtle.Turtle()
player.shape("triangle")
player.color("cyan")
player.penup()
player.goto(0, -250)
player.setheading(90)
player.shapesize(0.8, 1.2)

PLAYER_SPEED = 20

# =====================
# Bullets
# =====================
bullets = []
BULLET_SPEED = 35

def create_bullet(x, y, angle=90):
    b = turtle.Turtle()
    b.shape("square")
    b.color("yellow")
    b.penup()
    b.goto(x, y)
    b.setheading(angle)
    b.shapesize(0.2, 0.6)
    bullets.append(b)

# =====================
# Aliens
# =====================
aliens = []

def spawn_aliens():
    aliens.clear()
    for row in range(5):
        for col in range(11):
            a = turtle.Turtle()
            a.shape("circle")
            a.color("magenta")
            a.penup()
            a.shapesize(0.4, 0.4)
            a.goto(-260 + col * 35, 200 - row * 25)
            aliens.append(a)

spawn_aliens()

# =====================
# Alien bullets
# =====================
alien_bullets = []

def alien_fire():
    if not aliens:
        return
    shooter = random.choice(aliens)
    ab = turtle.Turtle()
    ab.shape("square")
    ab.color("white")
    ab.penup()
    ab.goto(shooter.xcor(), shooter.ycor() - 10)
    ab.shapesize(0.2, 0.6)
    alien_bullets.append(ab)

# =====================
# Mystery ship
# =====================
mystery = turtle.Turtle()
mystery.shape("square")
mystery.color("red")
mystery.penup()
mystery.goto(-420, 250)
mystery.hideturtle()

def spawn_mystery():
    if not mystery.isvisible():
        mystery.goto(-420, 250)
        mystery.showturtle()

# =====================
# UI
# =====================
score_ui = turtle.Turtle()
score_ui.color("white")
score_ui.penup()
score_ui.hideturtle()
score_ui.goto(-380, 260)

lives_ui = turtle.Turtle()
lives_ui.color("white")
lives_ui.penup()
lives_ui.hideturtle()
lives_ui.goto(280, 260)

level_ui = turtle.Turtle()
level_ui.color("white")
level_ui.penup()
level_ui.hideturtle()
level_ui.goto(-40, 260)

message_ui = turtle.Turtle()
message_ui.color("lime")
message_ui.penup()
message_ui.hideturtle()

def update_ui():
    score_ui.clear()
    lives_ui.clear()
    level_ui.clear()
    score_ui.write(f"Score: {score}", font=("Arial", 14, "normal"))
    lives_ui.write(f"Lives: {lives}", font=("Arial", 14, "normal"))
    level_ui.write(f"Level: {level}", font=("Arial", 14, "normal"))

update_ui()

# =====================
# Controls
# =====================
def move_left():
    if game_running:
        player.setx(max(player.xcor() - PLAYER_SPEED, -370))

def move_right():
    if game_running:
        player.setx(min(player.xcor() + PLAYER_SPEED, 370))

def fire():
    if not game_running:
        return
    if power_up == "spread":
        for ang in (75, 90, 105):
            create_bullet(player.xcor(), player.ycor() + 10, ang)
    else:
        create_bullet(player.xcor(), player.ycor() + 10)

wn.listen()
wn.onkeypress(move_left, "Left")
wn.onkeypress(move_right, "Right")
wn.onkeypress(fire, "space")

# =====================
# Helpers
# =====================
def collision(a, b, d=15):
    return a.distance(b) < d

def activate_power():
    global power_up, power_up_end
    power_up = random.choice(["rapid", "spread", "pierce"])
    power_up_end = time.time() + 8

# =====================
# Level flow
# =====================
def level_cleared():
    global game_running, waiting_input
    game_running = False
    waiting_input = True
    message_ui.goto(0, 0)
    message_ui.write(
        f"LEVEL {level} CLEARED!\nPress Y to continue\nPress N to quit",
        align="center",
        font=("Arial", 22, "bold")
    )

def next_level():
    global level, alien_speed, alien_fire_chance, game_running, waiting_input
    message_ui.clear()
    level += 1
    alien_speed = BASE_ALIEN_SPEED + level * 2
    alien_fire_chance = BASE_FIRE_CHANCE + level * 0.001
    spawn_aliens()
    update_ui()
    game_running = True
    waiting_input = False

def quit_game():
    wn.bye()
    sys.exit()

wn.onkeypress(next_level, "y")
wn.onkeypress(quit_game, "n")

# =====================
# Game loop (SAFE)
# =====================
def game_loop():
    global lives, alien_direction

    if game_running:
        # Power-up timeout
        if power_up and time.time() > power_up_end:
            pass

        # Move aliens
        edge = False
        for a in aliens:
            a.setx(a.xcor() + alien_speed * alien_direction)
            if abs(a.xcor()) > 370:
                edge = True

        if edge:
            alien_direction *= -1
            for a in aliens:
                a.sety(a.ycor() - 20)
                if a.ycor() < -240:
                    lives -= 1
                    update_ui()
                    if lives <= 0:
                        message_ui.goto(0, 0)
                        message_ui.write("GAME OVER", align="center",
                                         font=("Arial", 28, "bold"))
                        return

        # Alien fire
        if random.random() < alien_fire_chance:
            alien_fire()

        # Alien bullets
        for ab in alien_bullets[:]:
            ab.sety(ab.ycor() - 15)
            if ab.ycor() < -300:
                ab.hideturtle()
                alien_bullets.remove(ab)
            elif collision(ab, player, 20):
                ab.hideturtle()
                alien_bullets.remove(ab)
                lives -= 1
                update_ui()

        # Player bullets
        for b in bullets[:]:
            speed = BULLET_SPEED + 20 if power_up == "rapid" else BULLET_SPEED
            b.forward(speed)

            if b.ycor() > 300:
                b.hideturtle()
                bullets.remove(b)
                continue

            for a in aliens[:]:
                if collision(b, a):
                    a.goto(1000, 1000)
                    aliens.remove(a)
                    update_ui()
                    if power_up != "pierce":
                        b.hideturtle()
                        bullets.remove(b)
                    break

            if mystery.isvisible() and collision(b, mystery, 25):
                mystery.hideturtle()
                activate_power()
                b.hideturtle()
                bullets.remove(b)

        # Mystery ship
        if mystery.isvisible():
            mystery.setx(mystery.xcor() + 5)
            if mystery.xcor() > 420:
                mystery.hideturtle()

        if random.random() < 0.001:
            spawn_mystery()

        if not aliens and not waiting_input:
            level_cleared()

    wn.update()
    wn.ontimer(game_loop, 30)

game_loop()
wn.mainloop()
