# Santa's Night Run
# Fly Santa's sleigh over the rooftops and drop presents down the chimneys.

import random
import sys

import pygame

# ---------------------------------------------------------------------------
# Settings: numbers you can change to tweak the game
# ---------------------------------------------------------------------------
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60  # frames per second
WHITE = (255, 255, 255)

SLEIGH_X = 120  # the sleigh stays this far from the left
GRAVITY = 0.3  # how much faster you fall each frame
THRUST = 0.6  # how much holding UP pushes you up each frame
MAX_SPEED = 6  # the fastest you can rise or fall

SCROLL_SPEED = 3  # how fast the houses move left
HOUSE_MIN_Y = 330  # the tallest a house can be
HOUSE_MAX_Y = 470  # the shortest a house can be
NUM_HOUSES = 5
HOUSE_GAP = 220  # from the left of one house to the left of the next

# Where the chimney and roof are in house.png
CHIMNEY_LEFT = 80
CHIMNEY_WIDTH = 28
ROOF_TOP = 36

LIVES = 3
SAFE_FRAMES = 90  # after a crash, you can't crash again for this many frames
TIME_LIMIT = 60  # seconds until sunrise
SPEED_UP_EVERY = 10  # seconds between speed-ups

BIRD_SPEED = 2  # birds fly this much faster than the houses move
BIRD_MIN_GAP = 60  # fewest frames between birds
BIRD_MAX_GAP = 180  # most frames between birds


# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------
class Sleigh:
    """Santa's sleigh. Gravity pulls it down and holding UP pushes it up."""

    def __init__(self, image):
        self.image = image
        self.rect = image.get_rect(topleft=(SLEIGH_X, 150))
        self.y = self.rect.y  # the exact height, with decimals
        self.velocity = 0
        self.safe_timer = 0

    def update(self, keys):
        """Fly for one frame: gravity, then UP, then stay on the screen."""
        self.velocity += GRAVITY
        if keys[pygame.K_UP]:
            self.velocity -= THRUST
        if keys[pygame.K_DOWN]:
            self.velocity += THRUST
        if self.velocity > MAX_SPEED:
            self.velocity = MAX_SPEED
        if self.velocity < -MAX_SPEED:
            self.velocity = -MAX_SPEED
        self.y += self.velocity
        if self.y < 0:
            self.y = 0
            self.velocity = 0
        if self.y > SCREEN_HEIGHT - self.rect.height:
            self.y = SCREEN_HEIGHT - self.rect.height
            self.velocity = 0
        self.rect.y = int(self.y)
        if self.safe_timer > 0:
            self.safe_timer -= 1

    def can_crash(self):
        """True unless the sleigh has just crashed."""
        return self.safe_timer == 0

    def crash(self):
        """Start the safe time after a crash."""
        self.safe_timer = SAFE_FRAMES

    def draw(self, screen):
        """Draw the sleigh. While it's safe it flashes."""
        if self.safe_timer // 5 % 2 == 0:
            screen.blit(self.image, self.rect)


class Present:
    """A present dropped from the sleigh. It falls faster and faster."""

    def __init__(self, image, sleigh_rect):
        self.image = image
        self.rect = image.get_rect(midtop=sleigh_rect.midbottom)
        self.speed = 0

    def fall(self):
        """Fall for one frame."""
        self.speed += GRAVITY
        self.rect.y += int(self.speed)

    def is_off_screen(self):
        """True once the present has fallen below the bottom of the screen."""
        return self.rect.top > SCREEN_HEIGHT

    def draw(self, screen):
        screen.blit(self.image, self.rect)


# ---------------------------------------------------------------------------
# Functions
# ---------------------------------------------------------------------------
def make_houses(image):
    """Make a row of NUM_HOUSES houses with random heights."""
    houses = []
    for i in range(NUM_HOUSES):
        x = 300 + i * HOUSE_GAP
        y = random.randint(HOUSE_MIN_Y, HOUSE_MAX_Y)
        houses.append(image.get_rect(topleft=(x, y)))
    return houses


def move_houses(houses, speed):
    """Move every house left. One that goes off the left comes back on the right."""
    for house in houses:
        house.x -= speed
        if house.right < 0:
            house.x += NUM_HOUSES * HOUSE_GAP
            house.y = random.randint(HOUSE_MIN_Y, HOUSE_MAX_Y)


def draw_houses(screen, image, houses):
    for house in houses:
        screen.blit(image, house)


def draw_text(screen, font, text, x, y):
    """Draw white text with its top left corner at (x, y)."""
    image = font.render(text, True, WHITE)
    screen.blit(image, (x, y))


def draw_centred(screen, font, text, y):
    """Draw white text in the middle of the screen, across, at height y."""
    image = font.render(text, True, WHITE)
    screen.blit(image, image.get_rect(center=(SCREEN_WIDTH // 2, y)))


def chimney_rect(house):
    """The rectangle of a house's chimney."""
    return pygame.Rect(house.x + CHIMNEY_LEFT, house.y, CHIMNEY_WIDTH, ROOF_TOP)


def walls_rect(house):
    """The rectangle of a house below its chimney: the roof and the walls."""
    return pygame.Rect(house.x, house.y + ROOF_TOP, house.width, house.height - ROOF_TOP)


def hit_house(rect, houses):
    """True if rect touches any house's chimney or walls."""
    for house in houses:
        if rect.colliderect(chimney_rect(house)) or rect.colliderect(walls_rect(house)):
            return True
    return False


def move_presents(presents):
    """Make each present fall. Remove any that have fallen off the screen."""
    for present in presents[:]:  # [:] is a copy, so we can remove from the list
        present.fall()
        if present.is_off_screen():
            presents.remove(present)


def draw_presents(screen, presents):
    for present in presents:
        present.draw(screen)


def rightmost(houses):
    """The house furthest to the right."""
    furthest = houses[0]
    for house in houses:
        if house.x > furthest.x:
            furthest = house
    return furthest


def move_birds(birds, speed):
    """Move every bird left. Remove any that have gone off the left."""
    for bird in birds[:]:
        bird.x -= speed
        if bird.right < 0:
            birds.remove(bird)


# ---------------------------------------------------------------------------
# Setup: open the window and load the pictures
# ---------------------------------------------------------------------------
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Santa's Night Run")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 80)

sky = pygame.image.load("sky.png").convert()
sleigh_image = pygame.image.load("sleigh.png").convert_alpha()
house_image = pygame.image.load("house.png").convert_alpha()
present_image = pygame.image.load("present.png").convert_alpha()
star_image = pygame.image.load("star.png").convert_alpha()
bird_image = pygame.image.load("bird.png").convert_alpha()

drop_sound = pygame.mixer.Sound("drop.wav")
ding_sound = pygame.mixer.Sound("ding.wav")
crash_sound = pygame.mixer.Sound("crash.wav")


# ---------------------------------------------------------------------------
# Screens
# ---------------------------------------------------------------------------
def show_screen(title, line1, line2):
    """Show a title and two lines of text on the sky, until SPACE is pressed."""
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return
        screen.blit(sky, (0, 0))
        draw_centred(screen, big_font, title, 230)
        draw_centred(screen, font, line1, 320)
        draw_centred(screen, font, line2, 370)
        pygame.display.flip()
        clock.tick(FPS)


def play_round():
    """Play one round, from the start until you crash 3 times or the sun rises."""
    # Starting values
    sleigh = Sleigh(sleigh_image)
    houses = make_houses(house_image)
    lives = LIVES
    presents = []
    score = 0
    target = rightmost(houses)  # the house to deliver to
    frames_left = TIME_LIMIT * FPS
    birds = []
    bird_timer = BIRD_MAX_GAP  # frames until the next bird
    scroll_speed = SCROLL_SPEED

    # The game loop: runs once every frame
    while lives > 0 and frames_left > 0:
        # Events: things that have happened, like a key press
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                presents.append(Present(present_image, sleigh.rect))
                drop_sound.play()

        # Update: move everything
        keys = pygame.key.get_pressed()
        sleigh.update(keys)

        move_houses(houses, scroll_speed)
        move_presents(presents)

        bird_timer -= 1
        if bird_timer == 0:
            y = random.randint(20, HOUSE_MIN_Y - 80)
            birds.append(bird_image.get_rect(topleft=(SCREEN_WIDTH, y)))
            bird_timer = random.randint(BIRD_MIN_GAP, BIRD_MAX_GAP)
        move_birds(birds, scroll_speed + BIRD_SPEED)

        # Check what has hit what
        if sleigh.can_crash() and (hit_house(sleigh.rect, houses) or sleigh.rect.collidelist(birds) != -1):
            lives -= 1
            sleigh.crash()
            sleigh.rect.inflate(-20, -10)
            crash_sound.play()

        # A present in the starred chimney is delivered. One that hits any other
        # part of a house is lost.
        for present in presents[:]:
            if present.rect.colliderect(chimney_rect(target)):
                presents.remove(present)
                score += 1
                frames_left += (3 * FPS)
                target = rightmost(houses)
                ding_sound.play()
            elif hit_house(present.rect, houses):
                presents.remove(present)
        if target.right < sleigh.rect.left:  # gone past the sleigh: too late
            target = rightmost(houses)

        frames_left -= 1
        if frames_left % (SPEED_UP_EVERY * FPS) == 0:
            scroll_speed += 1

        # Draw everything, back to front
        screen.blit(sky, (0, 0))
        draw_houses(screen, house_image, houses)
        chimney = chimney_rect(target)
        screen.blit(star_image, star_image.get_rect(midbottom=(chimney.centerx, chimney.top - 4)))
        draw_presents(screen, presents)
        for bird in birds:
            screen.blit(bird_image, bird)
        sleigh.draw(screen)
        draw_text(screen, font, f"Lives: {lives}    Presents: {score}    Time: {frames_left // FPS}", 10, 10)
        pygame.display.flip()  # show what we've drawn
        clock.tick(FPS)  # wait, so the game runs at FPS frames a second

    return lives, score


# ---------------------------------------------------------------------------
# Main program: the title screen, then round after round
# ---------------------------------------------------------------------------
show_screen("Santa's Night Run", "Hold UP to fly. Hold DOWN to unfly. Press SPACE to drop a present.", "Press SPACE to start")
high_score = 0
while True:
    lives, score = play_round()
    if lives == 0:
        title = "Crashed!"
    else:
        title = "Sunrise!"
    if score > high_score:
        high_score = score
        show_screen(title, f"Presents delivered: {score}, a new high score!", "Press SPACE to play again")
    else:
        show_screen(title, f"Presents delivered: {score}", "Press SPACE to play again")
