import turtle
import time
import random
import winsound

solid_walls = []
wallbang_walls = []
ct_fire_cooldown = 0  
ct_fire_interval = 30
ct_bullets = []

ct_waypoints = [(0, 200), (50, 150), (150, 60), (-100, 50)]
ct_target_index = 0

player_health = 100
ct_health = 200
ct_alive = True
game_over = False

delay = 0.07
ct_step = 2
ct_bullet_speed = 10

wn = turtle.Screen()
wn.title("Turtle-Strike")
wn.bgcolor("tan")
wn.setup(width=600, height=600)
wn.tracer(0)

bomb_site = turtle.Turtle()
bomb_site.speed(0)
bomb_site.shape("square")
bomb_site.color("red")
bomb_site.shapesize(stretch_wid=3, stretch_len=3)
bomb_site.penup()
bomb_site.goto(0, 100)

bomb_planted = False
bomb_timer = 10
bomb_display = turtle.Turtle()
bomb_display.hideturtle()
bomb_display.penup()
bomb_display.goto(0, 250)

bomb = turtle.Turtle()
bomb.shape("circle")
bomb.color("black")
bomb.shapesize(0.5, 0.5)
bomb.penup()
bomb.hideturtle()

t = turtle.Turtle()
t.speed(0)
t.shape("square")
t.color("brown")
t.penup()
t.goto(0, -40)

ct = turtle.Turtle()
ct.speed(0)
ct.shape("square")
ct.color("navy")
ct.penup()
ct.goto(0, 200)

bullet = turtle.Turtle()
bullet.shape("circle")
bullet.color("red")
bullet.shapesize(0.3, 0.3)
bullet.penup()
bullet.hideturtle()
bullet_speed = 40
bullet_state = "ready"

ct_bullet = turtle.Turtle()
ct_bullet.shape("circle")
ct_bullet.color("blue")
ct_bullet.shapesize(0.3, 0.3)
ct_bullet.penup()
ct_bullet.hideturtle()
ct_bullet_dx = 0
ct_bullet_dy = 0
ct_bullet_state = "ready"

health_display = turtle.Turtle()
health_display.hideturtle()
health_display.penup()
health_display.goto(0, 270)

def bombhasbeenplanted():
    winsound.PlaySound("Recording (13).wav", winsound.SND_FILENAME)

def boom():
        winsound.PlaySound("medium-explosion-40472.wav", winsound.SND_FILENAME | winsound.SND_ASYNC)


def update_health_display():
    health_display.clear()
    health_display.write(f"Player HP: {player_health}  |  CT HP: {ct_health}", align="center", font=("Arial", 14, "bold"))

def create_wall(x, y, width, height, color="saddlebrown"):
    wall = turtle.Turtle()
    wall.speed(0)
    wall.shape("square")
    wall.color(color)
    wall.shapesize(stretch_wid=height/20, stretch_len=width/20)
    wall.penup()
    wall.goto(x + width/2, y + height/2)
    return {"x_min": x, "x_max": x + width, "y_min": y, "y_max": y + height, "turtle": wall}

solid_walls.append(create_wall(-200, -50, 20, 100))
solid_walls.append(create_wall(100, 150, 150, 20))
solid_walls.append(create_wall(50, 50, 30, 30))
solid_walls.append(create_wall(100, 50, 30, 30))
solid_walls.append(create_wall(150, 50, 30, 30))
solid_walls.append(create_wall(180, 60, 30, 60))
solid_walls.append(create_wall(-200, 0, 20, 100))
solid_walls.append(create_wall(100, 150, 200, 20))

wallbang_walls.append(create_wall(-150, -80, 300, 20, "burlywood4"))

def collides_with_wall(x, y):
    for wall in solid_walls:
        if wall["x_min"] <= x <= wall["x_max"] and wall["y_min"] <= y <= wall["y_max"]:
            return True
    return False

def is_collision(t1, t2):
    return t1.distance(t2) < 20

def is_colliding_with_wall(x, y):
    for wall in solid_walls:
        if wall["x_min"] <= x <= wall["x_max"] and wall["y_min"] <= y <= wall["y_max"]:
            return True
    return False

def move_up():
    x, y = t.position()
    new_y = y + 20
    if new_y < 290 and not is_colliding_with_wall(x, new_y):
        t.sety(new_y)

def move_down():
    x, y = t.position()
    new_y = y - 20
    if new_y > -290 and not is_colliding_with_wall(x, new_y):
        t.sety(new_y)

def move_left():
    x, y = t.position()
    new_x = x - 20
    if new_x > -290 and not is_colliding_with_wall(new_x, y):
        t.setx(new_x)

def move_right():
    x, y = t.position()
    new_x = x + 20
    if new_x < 290 and not is_colliding_with_wall(new_x, y):
        t.setx(new_x)

def fire_bullet():
    global bullet_state
    if bullet_state == "ready" and not game_over:
        bullet_state = "fire"
        bullet.goto(t.xcor(), t.ycor() + 20)
        bullet.showturtle()

def move_bullet():
    global bullet_state, ct_health, ct_alive, game_over
    if bullet_state == "fire":
        bullet.sety(bullet.ycor() + bullet_speed)

        for wall in solid_walls:
            if wall["x_min"] <= bullet.xcor() <= wall["x_max"] and wall["y_min"] <= bullet.ycor() <= wall["y_max"]:
                bullet.hideturtle()
                bullet_state = "ready"
                bullet.color("red")
                return

        for wall in wallbang_walls:
            if wall["x_min"] <= bullet.xcor() <= wall["x_max"] and wall["y_min"] <= bullet.ycor() <= wall["y_max"]:
                bullet.color("orange")

        if ct_alive and is_collision(bullet, ct):
            bullet.hideturtle()
            bullet_state = "ready"
            bullet.goto(0, -400)
            ct_health -= 20
            update_health_display()
            print("CT hit!")
            if ct_health <= 0:
                ct_alive = False
                ct.hideturtle()
                end_game("T")

        if bullet.ycor() > 300:
            bullet.hideturtle()
            bullet_state = "ready"
            bullet.color("red")

def move_ct():
    global ct_target_index
    if ct_alive and not game_over:
        target_x, target_y = ct_waypoints[ct_target_index]
        dx = target_x - ct.xcor()
        dy = target_y - ct.ycor()

        move_x = ct_step if abs(dx) > ct_step else abs(dx)
        move_y = ct_step if abs(dy) > ct_step else abs(dy)

        ct.setx(ct.xcor() + move_x if dx > 0 else ct.xcor() - move_x)
        ct.sety(ct.ycor() + move_y if dy > 0 else ct.ycor() - move_y)

        if abs(dx) <= ct_step and abs(dy) <= ct_step:
            ct_target_index = (ct_target_index + 1) % len(ct_waypoints)

def ct_fire():
    if ct_alive and not game_over:
        bullet = turtle.Turtle()
        bullet.shape("circle")
        bullet.color("blue")
        bullet.shapesize(0.3,0.3)
        bullet.penup()
        bullet.goto(ct.xcor(), ct.ycor())
        bullet.showturtle()
        
        dx = t.xcor() - bullet.xcor()
        dy = t.ycor() - bullet.ycor()
        dist = (dx**2 + dy**2)**0.5
        speed = 10
        bullet.dx = dx/dist * speed if dist != 0 else 0
        bullet.dy = dy/dist * speed if dist != 0 else 0

        ct_bullets.append(bullet)

def move_ct_bullet():
    global ct_bullet_state, player_health, game_over
    if ct_bullet_state == "fire":
        if not game_over and t.isvisible():
            ct_bullet.setx(ct_bullet.xcor() + ct_bullet_dx)
            ct_bullet.sety(ct_bullet.ycor() + ct_bullet_dy)

            if is_collision(ct_bullet, t):
                ct_bullet.hideturtle()
                ct_bullet_state = "ready"
                ct_bullet.goto(0, -400)
                player_health -= 20
                update_health_display()
                print("Player hit!")
                if player_health <= 0:
                    t.hideturtle()
                    end_game("CT")
        else:
            ct_bullet.hideturtle()
            ct_bullet_state = "ready"

def move_ct_bullets():
    global player_health, game_over
    for bullet in ct_bullets[:]:
        bullet.setx(bullet.xcor() + bullet.dx)
        bullet.sety(bullet.ycor() + bullet.dy)

        if is_collision(bullet, t):
            bullet.hideturtle()
            ct_bullets.remove(bullet)
            player_health -= 20
            update_health_display()
            print("Player hit!")
            if player_health <= 0:
                t.hideturtle()
                end_game("CT")
        
        if abs(bullet.xcor()) > 300 or abs(bullet.ycor()) > 300:
            bullet.hideturtle()
            ct_bullets.remove(bullet)

def countdown():
    global bomb_timer, bomb_planted
    if bomb_timer > 0 and bomb_planted and not game_over:
        bomb_display.clear()
        bomb_display.write(f"Bomb: {bomb_timer}", align="center", font=("Arial", 16, "bold"))
        bomb_timer -= 1
        wn.ontimer(countdown, 1000)
    elif bomb_planted and not game_over:
        bomb_display.clear()
        bomb_display.write("BOOM!", align="center", font=("Arial", 20, "bold"))
        bomb.hideturtle()
        boom()
        bomb_planted = False
        end_game("T")

def plant_bomb():
    global bomb_planted, bomb_timer
    x, y = t.position()
    if (bomb_site.xcor() - 30 <= x <= bomb_site.xcor() + 30 and
        bomb_site.ycor() - 30 <= y <= bomb_site.ycor() + 30 and
        not bomb_planted):
        bomb_planted = True
        bomb_timer = 40
        bomb.goto(bomb_site.xcor(), bomb_site.ycor())
        bomb.showturtle()
        bombhasbeenplanted()
        countdown()

def end_game(winner):
    global game_over
    game_over = True
    

    if winner == "T":
        winsound.PlaySound("terrorist-wins.wav", winsound.SND_FILENAME | winsound.SND_ASYNC)
    elif winner == "CT":
        winsound.PlaySound("counter-terrorists-win.wav", winsound.SND_FILENAME | winsound.SND_ASYNC)
    
    display = turtle.Turtle()
    display.hideturtle()
    display.penup()
    display.goto(0, 0)
    display.write(f"{winner} Wins!", align="center", font=("Arial", 30, "bold"))
    wn.update()
    time.sleep(3)
    wn.bye()




wn.listen()
wn.onkeypress(move_up, "w")
wn.onkeypress(move_down, "s")
wn.onkeypress(move_left, "a")
wn.onkeypress(move_right, "d")
wn.onkeypress(fire_bullet, "e")
wn.onkeypress(plant_bomb, "b")


update_health_display()

while True:
    wn.update()
    if not game_over:
        move_bullet()
        move_ct_bullet()
        move_ct()
        move_ct_bullets()
    if ct_alive and not game_over:
        move_ct()
        move_ct_bullet()
    
    if ct_fire_cooldown <= 0:
        ct_fire()
        ct_fire_cooldown = ct_fire_interval
    else:
        ct_fire_cooldown -= 1
    if game_over:
        break
    time.sleep(delay)
