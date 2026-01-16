from pygame import *          # Import all pygame modules (display, sprite, event, etc.)
from random import randint    # Import randint for random numbers


# ================= INITIALIZE PYGAME =================

init()        # Initialize all pygame modules
font.init()   # Initialize font system (text rendering)
mixer.init()  # Initialize sound system


# ================= FONTS =================

# Large font used for "YOU WIN" / "YOU LOSE"
font1 = font.Font(None, 80)

# Render "YOU WIN" text (text, anti-alias, color)
win = font1.render('YOU WIN', True, (255, 255, 255))

# Render "YOU LOSE" text
lose = font1.render('YOU LOSE', True, (180, 0, 0))

# Smaller font for score and missed counter
font2 = font.Font(None, 36)


# ================= SOUND =================

# Load background music file
mixer.music.load('space.ogg')

# Play music forever (-1 = infinite loop)
mixer.music.play(-1)

# Load shooting sound effect
fire_sound = mixer.Sound('fire.ogg')


# ================= GAME ASSETS =================

img_back = 'galaxy.jpg'      # Background image
img_bullet = 'bullet.png'    # Bullet image
img_hero = 'rocket.png'      # Player image
img_enemy = 'ufo.png'        # Enemy image
img_asteroid = 'asteroid.png'# Asteroid image


# ================= GAME VARIABLES =================

score = 0        # Number of enemies destroyed
goal = 10        # Score required to win
lost = 0         # Number of enemies missed
max_lost = 3     # Max allowed missed enemies


# ================= WINDOW SETUP =================

win_width = 700      # Window width
win_height = 500     # Window height

display.set_caption("Shooter")  # Set window title

# Create game window (WIDTH FIRST, HEIGHT SECOND)
window = display.set_mode((win_width, win_height))

# Load and resize background image to fit screen
background = transform.scale(
    image.load(img_back),
    (win_width, win_height)
)

# Create clock object to control FPS (game speed)
clock = time.Clock()


# ================= BASE SPRITE CLASS =================

class GameSprite(sprite.Sprite):
    """
    Base class for all game objects (player, enemy, bullet)
    """

    def __init__(self, player_image, x, y, w, h, speed):
        super().__init__()

        # Load and resize sprite image
        self.image = transform.scale(image.load(player_image), (w, h))

        # Store movement speed (pixels per frame)
        self.speed = speed

        # Create rectangle for position and collision
        self.rect = self.image.get_rect()

        # Set initial position
        self.rect.x = x
        self.rect.y = y

    def reset(self):
        """
        Draw sprite at its current position
        """
        window.blit(self.image, self.rect)


# ================= PLAYER =================

class Player(GameSprite):
    """
    Player spaceship controlled by keyboard
    """

    def update(self):
        keys = key.get_pressed()  # Get current keyboard state

        # Move left if LEFT key pressed
        if keys[K_LEFT] and self.rect.x > 5:
            self.rect.x -= self.speed

        # Move right if RIGHT key pressed
        if keys[K_RIGHT] and self.rect.x < win_width - 80:
            self.rect.x += self.speed

    def fire(self):
        """
        Create a bullet and add it to bullets group
        """
        bullet = Bullet(
            img_bullet,
            self.rect.centerx - 7,  # Center bullet
            self.rect.top,
            15, 20,
            -15                     # Negative speed → move up
        )
        bullets.add(bullet)


# ================= ENEMY =================

class Enemy(GameSprite):
    """
    Enemy ships and asteroids (falling down)
    """

    def update(self):
        global lost

        # Move enemy down
        self.rect.y += self.speed

        # If enemy goes off screen
        if self.rect.y > win_height:
            self.rect.y = -50                      # Reset to top
            self.rect.x = randint(80, win_width-80)
            lost += 1                              # Increase missed counter


# ================= BULLET =================

class Bullet(GameSprite):
    """
    Bullet fired by player
    """

    def update(self):
        # Move bullet upward
        self.rect.y += self.speed

        # Remove bullet if off screen
        if self.rect.y < 0:
            self.kill()


# ================= CREATE OBJECTS =================

# Create player
ship = Player(
    img_hero,
    5,
    win_height - 100,
    80,
    100,
    10
)

# Create sprite groups
monsters = sprite.Group()
asteroids = sprite.Group()
bullets = sprite.Group()

# Create initial enemies
for _ in range(2):
    monsters.add(
        Enemy(img_enemy, randint(80, win_width-80), -40, 80, 50, randint(1, 5))
    )
    asteroids.add(
        Enemy(img_asteroid, randint(80, win_width-80), -50, 80, 50, randint(3, 7))
    )


# ================= GAME STATE =================

finish = False   # True when win or lose
run = True       # Main loop flag


# ================= MAIN GAME LOOP =================

while run:
    clock.tick(60)  # Limit game to 60 FPS (controls game speed)

    # -------- EVENTS --------
    for e in event.get():
        if e.type == QUIT:
            run = False

        if e.type == KEYDOWN and e.key == K_SPACE:
            fire_sound.play()
            ship.fire()

    # -------- GAME LOGIC --------
    if not finish:
        window.blit(background, (0, 0))

        # Update game objects
        ship.update()
        monsters.update()
        asteroids.update()
        bullets.update()

        # Draw everything
        ship.reset()
        monsters.draw(window)
        asteroids.draw(window)
        bullets.draw(window)

        # Bullet collisions with enemies
        hits = sprite.groupcollide(monsters, bullets, True, True)
        sprite.groupcollide(asteroids, bullets, True, True)

        for _ in hits:
            score += 1
            monsters.add(
                Enemy(img_enemy, randint(80, win_width-80), -40, 80, 50, randint(1, 5))
            )

        # Lose condition
        if sprite.spritecollide(ship, monsters, False) or lost >= max_lost:
            finish = True
            window.blit(lose, (200, 200))
            display.update()
            time.delay(3000)

        # Win condition
        if score >= goal:
            finish = True
            window.blit(win, (200, 200))
            display.update()
            time.delay(3000)

        # UI text
        window.blit(font2.render(f"Score: {score}", True, (255,255,255)), (10, 20))
        window.blit(font2.render(f"Missed: {lost}", True, (255,255,255)), (10, 50))

        display.update()

    # -------- RESET GAME --------
    else:
        score = 0
        lost = 0
        finish = False

        bullets.empty()
        monsters.empty()
        asteroids.empty()

        for _ in range(5):
            monsters.add(
                Enemy(img_enemy, randint(80, win_width-80), -40, 80, 50, randint(1, 5))
            )
            asteroids.add(
                Enemy(img_asteroid, randint(80, win_width-80), -50, 80, 50, randint(3, 7))
            )

# Exit pygame safely
quit()
