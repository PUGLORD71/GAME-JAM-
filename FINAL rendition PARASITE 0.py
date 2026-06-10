import pygame
import math
import random
pygame.init()

Enemy_die       = pygame.mixer.Sound("Enemy_die.mp3")
Player_die      = pygame.mixer.Sound("Player_die.mp3")
Button_press    = pygame.mixer.Sound("Button_click.wav")
Door_open       = pygame.mixer.Sound("Door_open.wav")
Enemy_hit       = pygame.mixer.Sound("Enemy_hit.ogg")
Player_hit      = pygame.mixer.Sound("Player_hit.wav")
KeyCard_collect = pygame.mixer.Sound("KeyCard_collect.wav")
Slow_theme      = pygame.mixer.Sound("Space Bass.ogg")
Leech_boss      = pygame.mixer.Sound("n-Dimensions.mp3")
Mushroom_boss   = pygame.mixer.Sound("Orbital Colossus.mp3")
Mind_controller = pygame.mixer.Sound("DSSongRager.mp3")


# sounds
WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Linked")
clock = pygame.time.Clock()

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY  = (80, 80, 80)

Current_Music = "none"

def Music(sound):
    global Current_Music
    if Current_Music != sound or Current_Music == "none":
        pygame.mixer.stop()
        sound.play(-1)
        Current_Music = sound

Music(Slow_theme)




def outline(rect, typ):
    degree = 5
    if typ == "R":
        pygame.draw.rect(screen, BLACK,
            pygame.Rect(rect.x-degree, rect.y-degree, rect.w+(degree*2), rect.h+(degree*2)))
    else:
        pygame.draw.ellipse(screen, BLACK,
            pygame.Rect(rect.x-degree, rect.y-degree, rect.w+(degree*2), rect.h+(degree*2)))


# ── KeyCard system ──────────────────────────────────────────────────────────
collected_keycards = set()

class KeyCard:
    def __init__(self, x, y, color, tag, room_x, room_y):
        self.rect    = pygame.Rect(x, y, 80, 40)
        self.color   = color
        self.tag     = tag
        self.room_x  = room_x
        self.room_y  = room_y
        self.picked  = False

    def is_in_current_room(self):
        return self.room_x == room_x and self.room_y == room_y

    def update(self):
        if self.picked or not self.is_in_current_room():
            return
        if self.rect.colliderect(skeleton.rect) or self.rect.colliderect(spirit.rect):
            self.picked = True
            collected_keycards.add(self.tag)
            KeyCard_collect.play()

    def draw(self):
        if self.picked or not self.is_in_current_room():
            return
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)
        inner = pygame.Rect(self.rect.x+4, self.rect.y+4, self.rect.w-8, self.rect.h-8)
        pygame.draw.rect(screen, (min(255,self.color[0]+60),
                                   min(255,self.color[1]+60),
                                   min(255,self.color[2]+60)), inner)


class KeyCardDoor:
    def __init__(self, x, y, w, h, color, tag, room_x=None, room_y=None):
        self.rect   = pygame.Rect(x, y, w, h)
        self.color  = color
        self.tag    = tag
        self.room_x = room_x
        self.room_y = room_y

    def _in_room(self):
        if self.room_x is None:
            return True
        return self.room_x == room_x and self.room_y == room_y

    @property
    def open(self):
        return self.tag in collected_keycards

    def draw(self):
        if not self._in_room():
            return
        if self.open:
            slim = pygame.Rect(self.rect.x, self.rect.y, max(4, self.rect.w // 8), self.rect.h)
            pygame.draw.rect(screen, self.color, slim)
            pygame.draw.rect(screen, BLACK, slim, 2)
        else:
            pygame.draw.rect(screen, self.color, self.rect)
            pygame.draw.rect(screen, BLACK, self.rect, 3)
            lx = self.rect.centerx - 6
            ly = self.rect.centery - 6
            pygame.draw.rect(screen, BLACK, (lx, ly + 4, 12, 9))
            pygame.draw.arc(screen, BLACK, (lx + 1, ly - 3, 10, 12), 0, math.pi, 3)

    def collide(self, rect):
        if not self._in_room():
            return
        if not self.open and self.rect.colliderect(rect):
            ol  = rect.right  - self.rect.left
            or_ = self.rect.right - rect.left
            ot  = rect.bottom - self.rect.top
            ob  = self.rect.bottom - rect.top
            mn  = min(ol, or_, ot, ob)
            if mn == ol:    rect.right  = self.rect.left
            elif mn == or_: rect.left   = self.rect.right
            elif mn == ot:  rect.bottom = self.rect.top
            else:           rect.top    = self.rect.bottom


all_keycards = []
all_keycard_doors = []

all_keycards.extend([
    # Collected in star_boss (4,1) → unlocks entrance to puzzle4 (right gap of puzzle4)
    KeyCard(
        x=300, y=360,
        color=(255, 220, 50),
        tag="boss1",
        room_x=4, room_y=1,
    ),
    # Collected in puzzle4 (0,5) → unlocks entrance to star2 (star2 left gap)
    KeyCard(
        x=480, y=400,
        color=(180, 80, 255),
        tag="2",
        room_x=0, room_y=5,
    ),
    # Collected in puzzle3 (1,5) → unlocks entrance to moon2 (moon2 left gap)
    KeyCard(
        x=500, y=580,
        color=(100, 200, 255),
        tag="1",
        room_x=1, room_y=5,
    ),
    # Collected in puzzle2 (3,4) → unlocks entrance to sun5 (sun5 left gap)
    KeyCard(
        x=120, y=400,
        color=(255, 160, 0),
        tag="kc_puzzle2_sun5",
        room_x=4, room_y=3,
    ),
])

all_keycard_doors.extend([
    # Door in puzzle4 (0,5) right gap — star boss key needed to exit puzzle4 into puzzle3
    # puzzle4 right gap: x=1160..1280, y=280..440
    KeyCardDoor(
        x=0, y=280, w=120, h=160,
        color=(255, 220, 50),
        tag="boss1",
        room_x=1, room_y=5,
    ),
    # Door in star2 (2,1) left gap — puzzle4 key needed to enter star2 from star1
    # star2 left gap: x=0..120, y=280..440
    KeyCardDoor(
        x=WIDTH-120, y=280, w=120, h=160,
        color=(100, 200, 255),
        tag="1",
        room_x=2, room_y=1,
    ),
    # Door in moon2 (2,4) left gap — puzzle3 key needed to enter moon2 from moon1
    # moon2 left gap: x=0..120, y=280..440
    KeyCardDoor(
        x=WIDTH-120, y=280, w=120, h=160,
        color=(180, 80, 255),
        tag="2",
        room_x=1, room_y=4,
    ),
    # Door in sun5 (2,3) left gap — puzzle2 key needed to enter sun5 from human4
    # sun5 left gap: x=0..120, y=280..440
    KeyCardDoor(
        x=WIDTH-120, y=280, w=120, h=160,
        color=(255, 160, 0),
        tag="kc_puzzle2_sun5",
        room_x=1, room_y=3,
    ),
])


ENEMY_MODELS = {
    "Mushroom_base": {
        "color": (231, 0, 0),
        "max_health": 3,
        "speed": 1.2,
        "size": 31,
        "parts": [
            ("circle", (0,0,0),    (  0,   0), 31),
            ("circle", (231,0,0),  (  0,   0), 27),
            ("ellipse",(18,31,25), (-26,  -9, 53, 32)),
            ("circle", (0,0,0),    ( -1,  21), 23),
            ("circle", (44,44,44), ( -1,  21), 20),
            ("circle", (0,0,0),    (-11,  18),  8),
            ("circle", (0,0,0),    (  9,  18),  8),
            ("circle", (150,0,0),  (-11,  18),  5),
            ("circle", (150,0,0),  (  9,  18),  5),
            ("circle", (255,0,0),  (  9,  18),  3),
            ("circle", (255,0,0),  (-11,  18),  3),
        ],
    },
}


class Enemy:
    def __init__(self, x, y, model_name="Mushroom_base"):
        model = ENEMY_MODELS[model_name]
        self.model_name   = model_name
        self.parts        = model["parts"]
        self.color        = model["color"]
        self.speed        = model["speed"]
        self.size         = model["size"]
        self.max_health   = model["max_health"]
        self.health       = self.max_health
        self.dead         = False
        self.hit_flash    = 0
        self.hit_cooldown = 0
        self.rect = pygame.Rect(x, y, self.size * 2, self.size * 2)
        self.rect.center = (x, y)

    def take_damage(self, amount=1):
        if self.hit_cooldown > 0:
            return
        self.health -= amount
        self.hit_flash    = 10
        self.hit_cooldown = 20
        if self.health <= 0:
            self.dead = True
            Enemy_die.play()
        else:
            Enemy_hit.play()

    def update(self, walls):
        if self.dead:
            return
        if self.hit_cooldown > 0: self.hit_cooldown -= 1
        if self.hit_flash    > 0: self.hit_flash    -= 1

        dx = spirit.rect.centerx - self.rect.centerx
        dy = spirit.rect.centery  - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist > 0:
            dx /= dist
            dy /= dist

        self.rect.x += dx * self.speed
        self._collide_walls(walls)
        self.rect.y += dy * self.speed
        self._collide_walls(walls)

        if skeleton.attack_rect and skeleton.attack_rect.colliderect(self.rect):
            self.take_damage(1)
        for plasm in global_plasm:
            if plasm.rect.colliderect(self.rect):
                plasm.dead = True
                self.take_damage(1)
        if self.rect.colliderect(spirit.rect):
            spirit.take_damage(1)

    def _collide_walls(self, walls):
        for wall in walls:
            if self.rect.colliderect(wall):
                ol  = self.rect.right  - wall.left
                or_ = wall.right  - self.rect.left
                ot  = self.rect.bottom - wall.top
                ob  = wall.bottom  - self.rect.top
                mn  = min(ol, or_, ot, ob)
                if mn == ol:   self.rect.right  = wall.left
                elif mn == or_:self.rect.left   = wall.right
                elif mn == ot: self.rect.bottom = wall.top
                else:          self.rect.top    = wall.bottom

    def draw(self):
        if self.dead:
            return
        cx = self.rect.centerx
        cy = self.rect.centery
        flash = self.hit_flash > 0
        for part in self.parts:
            kind = part[0]
            if kind == "circle":
                _, col, (ox, oy), r = part
                draw_col = (255, 255, 255) if flash else col
                pygame.draw.circle(screen, draw_col, (cx + ox, cy + oy), r)
            elif kind == "ellipse":
                _, col, (ox, oy, w, h) = part
                draw_col = (255, 255, 255) if flash else col
                pygame.draw.ellipse(screen, draw_col,
                    pygame.Rect(cx + ox, cy + oy, w, h))
        bar_w  = self.size * 2
        bar_h  = 6
        bar_x  = cx - self.size
        bar_y  = cy - self.size - 16
        pygame.draw.rect(screen, (80, 0, 0),    (bar_x,     bar_y, bar_w,     bar_h))
        fill_w = int(bar_w * (self.health / self.max_health))
        pygame.draw.rect(screen, (220, 50, 50), (bar_x,     bar_y, fill_w,    bar_h))
        pygame.draw.rect(screen, BLACK,          (bar_x-1, bar_y-1, bar_w+2, bar_h+2), 2)


HUGGER_BODY_COLOR = (160, 100, 80)

HUGGER_PARTS = [
    ("ellipse", (0, 0, 0),       (-39, -60, 79, 120)),
    ("ellipse", (231, 76, 60),   (-35, -55, 70, 110)),
    ("circle",  (0, 0, 0),       (-14, -11), 12),
    ("circle",  (0, 0, 0),       ( 16, -11), 12),
    ("line",    (0, 0, 0),       ( 64,  -50), ( 32, -28), 20),
    ("line",    (0, 0, 0),       ( 43,   60), ( 26,  40), 20),
    ("line",    (0, 0, 0),       (-37,   58), ( -29, 42), 20),
    ("line",    (0, 0, 0),       (-57,  -50), ( -31, -30), 20),
]


def draw_npc_body(screen, cx, cy, body_color, leg_offset=0):
    walk_bob = -30
    head_x = cx
    head_y = cy - 30
    body_y = head_y + 42 + walk_bob
    left_leg_x  = head_x - 10
    right_leg_x = head_x + 10
    pygame.draw.ellipse(screen, (0,0,0),
        pygame.Rect(head_x-20, body_y-10, 40, 48))
    pygame.draw.circle(screen, BLACK, (left_leg_x-5,           body_y+25), 11)
    pygame.draw.circle(screen, BLACK, (left_leg_x+25,          body_y+25), 11)
    pygame.draw.circle(screen, BLACK, (left_leg_x-leg_offset,  body_y+35), 11)
    pygame.draw.circle(screen, BLACK, (right_leg_x+leg_offset, body_y+35), 11)
    pygame.draw.ellipse(screen, body_color,
        pygame.Rect(head_x-15, body_y-5, 30, 38))
    pygame.draw.circle(screen, body_color, (left_leg_x-leg_offset,  body_y+35), 6)
    pygame.draw.circle(screen, body_color, (left_leg_x-5,           body_y+25), 6)
    pygame.draw.circle(screen, body_color, (left_leg_x+25,          body_y+25), 6)
    pygame.draw.circle(screen, body_color, (right_leg_x+leg_offset, body_y+35), 6)
    pygame.draw.circle(screen, body_color, (head_x, head_y), 35)
    pygame.draw.circle(screen, (0,0,0), (head_x, head_y), 35, 5)


def draw_hugger_sprite(screen, cx, cy, flash=False, scale=1.0):
    def c(color):
        return (255, 255, 255) if flash else color
    for part in HUGGER_PARTS:
        kind = part[0]
        col  = part[1]
        if kind == "ellipse":
            ox, oy, w, h = part[2]
            pygame.draw.ellipse(screen, c(col),
                pygame.Rect(int(cx + ox*scale), int(cy + oy*scale),
                            int(w*scale),       int(h*scale)))
        elif kind == "circle":
            (ox, oy), r = part[2], part[3]
            pygame.draw.circle(screen, c(col),
                (int(cx + ox*scale), int(cy + oy*scale)),
                max(1, int(r*scale)))
        elif kind == "line":
            (x1, y1), (x2, y2), lw = part[2], part[3], part[4]
            pygame.draw.line(screen, c(col),
                (int(cx + x1*scale), int(cy + y1*scale)),
                (int(cx + x2*scale), int(cy + y2*scale)),
                max(1, int(lw*scale)))


class FaceHugger:
    HOST_SPEED    = 3.5
    FREE_SPEED    = 2.0
    DASH_SPEED    = 14
    DASH_FRAMES   = 18
    DASH_COOLDOWN = 90

    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.max_health   = 4
        self.health       = self.max_health
        self.dead         = False
        self.hit_flash    = 0
        self.hit_cooldown = 0
        self.mode         = "hosted"
        self.dash_timer   = 0
        self.dash_cd      = self.DASH_COOLDOWN
        self.dash_dx      = 0.0
        self.dash_dy      = 0.0
        self.walk_t       = 0
        self.rect = pygame.Rect(0, 0, 60, 80)
        self._sync_rect()

    def _sync_rect(self):
        self.rect.center = (int(self.x), int(self.y))

    def take_damage(self, amount=1):
        if self.hit_cooldown > 0:
            return
        self.health      -= amount
        self.hit_flash    = 10
        self.hit_cooldown = 20
        if self.health <= 0:
            self.dead = True
            Enemy_die.play()
        else:
            Enemy_hit.play()
        
    def _move_toward(self, tx, ty, speed):
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.x += (dx/dist) * speed
            self.y += (dy/dist) * speed

    def _collide_walls(self, walls):
        self._sync_rect()
        for wall in walls:
            if self.rect.colliderect(wall):
                ol  = self.rect.right  - wall.left
                or_ = wall.right  - self.rect.left
                ot  = self.rect.bottom - wall.top
                ob  = wall.bottom  - self.rect.top
                mn  = min(ol, or_, ot, ob)
                if mn == ol:   self.x -= ol
                elif mn == or_:self.x += or_
                elif mn == ot: self.y -= ot
                else:          self.y += ob
                self._sync_rect()

    def update(self, walls):
        if self.dead:
            return
        if self.hit_cooldown > 0: self.hit_cooldown -= 1
        if self.hit_flash    > 0: self.hit_flash    -= 1
        self.walk_t += 1

        tx = spirit.rect.centerx
        ty = spirit.rect.centery

        if self.mode == "hosted":
            self._move_toward(tx, ty, self.HOST_SPEED)
            self._collide_walls(walls)
        else:
            if self.dash_timer > 0:
                self.x += self.dash_dx * self.DASH_SPEED
                self.y += self.dash_dy * self.DASH_SPEED
                self.dash_timer -= 1
                self._collide_walls(walls)
            else:
                self._move_toward(tx, ty, self.FREE_SPEED)
                self._collide_walls(walls)
                if self.dash_cd > 0:
                    self.dash_cd -= 1
                else:
                    dx = tx - self.x
                    dy = ty - self.y
                    dist = math.hypot(dx, dy)
                    if dist > 0:
                        self.dash_dx = dx/dist
                        self.dash_dy = dy/dist
                    self.dash_timer = self.DASH_FRAMES
                    self.dash_cd    = self.DASH_COOLDOWN

        self._sync_rect()

        if skeleton.attack_rect and skeleton.attack_rect.colliderect(self.rect):
            self.take_damage(1)
            if self.mode == "hosted":
                self.mode = "free"
        for plasm in global_plasm:
            if plasm.rect.colliderect(self.rect):
                plasm.dead = True
                self.take_damage(1)
                if self.mode == "hosted":
                    self.mode = "free"
        if self.mode == "free" and self.dash_timer > 0:
            if self.rect.colliderect(spirit.rect):
                spirit.take_damage(1)
        elif self.mode == "hosted":
            if self.rect.colliderect(spirit.rect):
                spirit.take_damage(1)

    def draw(self):
        if self.dead:
            return
        cx  = int(self.x)
        cy  = int(self.y)
        flash = self.hit_flash > 0
        leg_offset = int(math.sin(self.walk_t * 0.15) * 4)
        if self.mode == "hosted":
            draw_npc_body(screen, cx, cy, HUGGER_BODY_COLOR, leg_offset)
            draw_hugger_sprite(screen, cx, cy - 30, flash, scale=0.45)
        else:
            draw_hugger_sprite(screen, cx, cy, flash, scale=0.5)
        bar_w = 50; bar_h = 5
        bar_x = cx - bar_w // 2
        bar_y = cy - 80
        pygame.draw.rect(screen, (80, 0, 0),    (bar_x, bar_y, bar_w, bar_h))
        fill_w = int(bar_w * (self.health / self.max_health))
        pygame.draw.rect(screen, (220, 50, 50), (bar_x, bar_y, fill_w, bar_h))
        pygame.draw.rect(screen, BLACK,          (bar_x-1, bar_y-1, bar_w+2, bar_h+2), 2)


# ── Globals ──
global_enemies = []
leech_shots    = []


class LeechShot:
    def __init__(self, x, y, dx, dy):
        self.dx     = dx
        self.dy     = dy
        self.speed  = 7
        self.dead   = False
        self.radius = 10
        self.rect   = pygame.Rect(x, y, self.radius*2, self.radius*2)
        self.rect.center = (x, y)

    def update(self, walls):
        self.rect.x += self.dx * self.speed
        self.rect.y += self.dy * self.speed
        if (self.rect.right < -100 or self.rect.left > WIDTH+100
                or self.rect.bottom < -100 or self.rect.top > HEIGHT+100):
            self.dead = True
        for wall in walls:
            if self.rect.colliderect(wall):
                self.dead = True
        if self.rect.colliderect(spirit.rect):
            spirit.take_damage(1)
            self.dead = True
        if self.rect.colliderect(skeleton.rect):
            self.dead = True

    def draw(self):
        x = self.rect.centerx; y = self.rect.centery
        pygame.draw.circle(screen, BLACK,         (x, y), self.radius+4)
        pygame.draw.circle(screen, (130, 76, 60), (x, y), self.radius)
        pygame.draw.circle(screen, (201, 76, 60), (x, y), self.radius-4)


class Leech:
    BURROW_TIME    = 90
    EMERGE_TIME    = 40
    SHOOT_TIME     = 80
    SINK_TIME      = 30
    SHOOT_INTERVAL = 25

    def __init__(self, x, y):
        self.x            = float(x)
        self.y            = float(y)
        self.max_health   = 3
        self.health       = self.max_health
        self.dead         = False
        self.hit_flash    = 0
        self.hit_cooldown = 0
        self.emerge_t     = 0.0
        self.state        = "burrow"
        self.timer        = self.BURROW_TIME
        self.shoot_timer  = 0
        self.rect = pygame.Rect(0, 0, 50, 50)
        self._sync_rect()

    def _sync_rect(self):
        self.rect.center = (int(self.x), int(self.y))

    def take_damage(self, amount=1):
        if self.state == "burrow":
            return
        if self.hit_cooldown > 0:
            return
        self.health      -= amount
        self.hit_flash    = 10
        self.hit_cooldown = 20
        if self.health <= 0:
            self.dead = True
            Enemy_die.play()
        else:
            Enemy_hit.play()

    def _fire(self):
        dx = spirit.rect.centerx - self.x
        dy = spirit.rect.centery  - self.y
        dist = math.hypot(dx, dy)
        if dist == 0:
            return
        leech_shots.append(LeechShot(int(self.x), int(self.y), dx/dist, dy/dist))

    def update(self, walls):
        if self.dead:
            return
        if self.hit_cooldown > 0: self.hit_cooldown -= 1
        if self.hit_flash    > 0: self.hit_flash    -= 1
        self.timer -= 1

        if self.state == "burrow":
            self.emerge_t = 0.0
            if self.timer <= 0:
                self.state = "emerge"
                self.timer = self.EMERGE_TIME
        elif self.state == "emerge":
            self.emerge_t = 1.0 - (self.timer / self.EMERGE_TIME)
            if self.timer <= 0:
                self.emerge_t = 1.0
                self.state    = "shoot"
                self.timer    = self.SHOOT_TIME
                self.shoot_timer = 0
        elif self.state == "shoot":
            self.shoot_timer -= 1
            if self.shoot_timer <= 0:
                self._fire()
                self.shoot_timer = self.SHOOT_INTERVAL
            if self.timer <= 0:
                self.state = "sink"
                self.timer = self.SINK_TIME
        elif self.state == "sink":
            self.emerge_t = self.timer / self.SINK_TIME
            if self.timer <= 0:
                self.emerge_t = 0.0
                self.state    = "burrow"
                self.timer    = self.BURROW_TIME

        if self.state in ("emerge", "shoot", "sink"):
            if skeleton.attack_rect and skeleton.attack_rect.colliderect(self.rect):
                self.take_damage(1)
            for plasm in global_plasm:
                if plasm.rect.colliderect(self.rect):
                    plasm.dead = True
                    self.take_damage(1)

        self._sync_rect()

    def draw(self):
        if self.dead:
            return
        cx = int(self.x); gy = int(self.y)
        t = self.emerge_t
        flash = self.hit_flash > 0
        S = 0.625
        body_h = int(30 * S)
        rise   = int(t * body_h)

        shadow_w = max(4, int((30 - rise*0.5) * S * 2))
        shadow_h = max(2, shadow_w // 3)
        shadow_alpha = max(60, 180 - rise*2)
        s = pygame.Surface((shadow_w+4, shadow_h+4), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (40, 20, 10, shadow_alpha), (0, 0, shadow_w, shadow_h))
        screen.blit(s, (cx - shadow_w//2, gy - shadow_h//2))

        if self.state == "burrow":
            return

        def col(c): return (255,255,255) if flash else c

        def cc(color, ox, oy, r):
            r2 = max(1, int(r*S))
            sx = cx + int(ox*S)
            sy = gy + int(oy*S) - rise
            if sy + r2 > gy: return
            pygame.draw.circle(screen, col(color), (sx, sy), r2)

        def cp(ox, oy, r): cc((0,0,0), ox, oy, r)

        def ce(color, ox, oy, w, h):
            w2 = max(1, int(w*S)); h2 = max(1, int(h*S))
            sx = cx + int(ox*S); sy = gy + int(oy*S) - rise
            if sy + h2 > gy: return
            pygame.draw.ellipse(screen, col(color), pygame.Rect(sx, sy, w2, h2))

        cc((207,76,60),  60, -1,  17); cc((130,76,60),  60, -1,  12)
        cp(              47,-20,  25); cc((161,76,60),  47,-20,  20)
        cp(              28,-44,  29); cc((201,76,60),  28,-44,  24)
        cp(               0,-75,  43); cc((207,76,60),   0,-75,  38)
        cp(-20,-80,15); cp(20,-80,15)
        cc((255,76,60),-20,-80,10); cc((255,76,60),20,-80,10)
        ce((56,0,0),-25,-65,50,25)
        cc((59,0,0),-20,-80,5); cc((77,0,0),20,-80,5)

        if rise > 5:
            bar_w = 40; bar_h = 5
            bar_x = cx - bar_w//2; bar_y = gy - rise - 12
            pygame.draw.rect(screen, (80, 0, 0),    (bar_x, bar_y, bar_w, bar_h))
            fill_w = int(bar_w * (self.health / self.max_health))
            pygame.draw.rect(screen, (220, 50, 50), (bar_x, bar_y, fill_w, bar_h))
            pygame.draw.rect(screen, BLACK,         (bar_x-1, bar_y-1, bar_w+2, bar_h+2), 2)


class Plasm:
    def __init__(self, x, y, dx, dy):
        self.dx = dx; self.dy = dy
        self.speed  = 12
        self.dead   = False
        self.radius = 15
        self.rect   = pygame.Rect(x, y, self.radius*2, self.radius*2)
        self.rect.center = (x, y)

    def update(self):
        self.rect.x += self.dx * self.speed
        self.rect.y += self.dy * self.speed
        if (self.rect.right < -100 or self.rect.left > WIDTH+100
                or self.rect.bottom < -100 or self.rect.top > HEIGHT+100):
            self.dead = True
        if self.rect.colliderect(skeleton.rect):
            self.dead = True

    def draw(self):
        x = self.rect.centerx; y = self.rect.centery
        pygame.draw.circle(screen, BLACK,       (x, y), self.radius+5)
        pygame.draw.circle(screen, (255, 0, 64),(x, y), self.radius)


global_plasm = []


def draw_spirit_hearts(health, max_health=12):
    num_hearts  = 6
    heart_size  = 28
    spacing     = 60
    start_x     = 40
    start_y     = 40
    hp = max(0, min(health, max_health))

    for i in range(num_hearts):
        left_filled  = hp >= (i * 2 + 1)
        right_filled = hp >= (i * 2 + 2)
        cx = start_x + i * spacing
        cy = start_y
        filled_col  = (220, 40, 60)
        empty_col   = BLACK
        outline_col = (0, 0, 0)
        s = heart_size
        left_rect  = pygame.Rect(cx - s - 4, cy - s - 4, s + 4,  s * 2 + 18)
        right_rect = pygame.Rect(cx,          cy - s - 4, s + 4,  s * 2 + 18)

        def draw_heart_shape(surf, ox, oy, col, clip_rect=None):
            if clip_rect:
                old_clip = surf.get_clip()
                surf.set_clip(clip_rect)
            r = s // 2
            pygame.draw.circle(surf, col, (ox - r, oy - r + 2), r)
            pygame.draw.circle(surf, col, (ox + r, oy - r + 2), r)
            pygame.draw.polygon(surf, col, [
                (ox - s + 2, oy - 2), (ox + s - 2, oy - 2), (ox, oy + s - 4)])
            if clip_rect:
                surf.set_clip(old_clip)

        def draw_heart_outline(surf, ox, oy, col):
            r = s // 2 + 3
            pygame.draw.circle(surf, col, (ox - s//2, oy - s//2 + 2), r)
            pygame.draw.circle(surf, col, (ox + s//2, oy - s//2 + 2), r)
            pygame.draw.polygon(surf, col, [
                (ox - s - 1, oy - 2), (ox + s + 1, oy - 2), (ox, oy + s - 1)])

        draw_heart_outline(screen, cx, cy, outline_col)
        draw_heart_shape(screen, cx, cy, filled_col if left_filled  else empty_col, left_rect)
        draw_heart_shape(screen, cx, cy, filled_col if right_filled else empty_col, right_rect)


class Spirit:
    def __init__(self):
        self.rect         = pygame.Rect(WIDTH//2 - 50, HEIGHT//2, 40, 60)
        self.speed        = 6
        self.max_cool     = 20
        self.cooldown     = 0
        self.range        = 40
        self.max_health   = 12
        self.health       = self.max_health
        self.hit_cooldown = 0
        self.hit_flash    = 0
        self.dead         = False

    def take_damage(self, amount=1):
        if self.hit_cooldown > 0:
            return
        self.health -= amount
        self.hit_flash    = 12
        self.hit_cooldown = 60
        Player_hit.play()
        if self.health <= 0:
            self.health = 0
            self.dead = True
            Player_die.play()

    def shoot(self, dx, dy):
        if self.cooldown > 0:
            return
        self.cooldown = self.max_cool
        global_plasm.append(Plasm(self.rect.centerx, self.rect.centery, dx, dy))

    def update(self):
        keys = pygame.key.get_pressed()
        mx = 0; my = 0
        if keys[pygame.K_a]: mx -= 1
        if keys[pygame.K_d]: mx += 1
        if keys[pygame.K_w]: my -= 1
        if keys[pygame.K_s]: my += 1
        if keys[pygame.K_f]: self.shoot(-1, 0)
        if keys[pygame.K_h]: self.shoot(1,  0)
        if keys[pygame.K_t]: self.shoot(0, -1)
        if keys[pygame.K_g]: self.shoot(0,  1)
        self.rect.x += mx * self.speed
        self.rect.y += my * self.speed
        if self.cooldown     > 0: self.cooldown     -= 1
        if self.hit_cooldown > 0: self.hit_cooldown -= 1
        if self.hit_flash    > 0: self.hit_flash    -= 1

    def draw(self):
        keys   = pygame.key.get_pressed()
        moving = keys[pygame.K_w] or keys[pygame.K_a] or keys[pygame.K_s] or keys[pygame.K_d]
        invul  = self.hit_cooldown > 0

        def col(c):
            return (255, 255, 255) if invul else c

        walk_bob    = -30
        head_x      = self.rect.x + self.rect.w // 2
        head_y      = self.rect.y + self.rect.h // 2 - 30
        body_y      = head_y + 42 + walk_bob
        left_leg_x  = head_x - 10
        right_leg_x = head_x + 10
        leg_offset  = 0
        if moving:
            leg_offset = math.sin(pygame.time.get_ticks() * 0.01) * 4

        pygame.draw.ellipse(screen, col((0,0,0)),
            pygame.Rect(head_x-20, body_y-10+leg_offset, 40, 48))
        pygame.draw.ellipse(screen, col((234, 50, 60)),
            pygame.Rect(head_x-15, body_y-5+leg_offset, 30, 38))
        pygame.draw.circle(screen, col((234, 50, 60)), (head_x, head_y), 35)

        if not keys[pygame.K_h] and not keys[pygame.K_t] or keys[pygame.K_g]:
            pygame.draw.circle(screen, col((246, 202, 159)), (self.rect.x+4, self.rect.y), 12)
            pygame.draw.circle(screen, col((249, 230, 207)), (self.rect.x+1, self.rect.y-3), 6)
        if not keys[pygame.K_f] and not keys[pygame.K_t] or keys[pygame.K_g]:
            pygame.draw.circle(screen, col((246, 202, 159)), (self.rect.x+self.rect.w-5, self.rect.y), 12)
            pygame.draw.circle(screen, col((249, 230, 207)), (self.rect.x+self.rect.w-1, self.rect.y-3), 6)

        pygame.draw.circle(screen, col((0,0,0)), (head_x, head_y), 35, 5)


class Skeleton:
    def __init__(self):
        self.rect            = pygame.Rect(WIDTH//2, HEIGHT//2, 40, 60)
        self.speed           = 8#4
        self.attack_rect     = None
        self.range           = 40
        self.attack_cooldown = 0
        self.attack_duration = 0
        self.attacking       = False
        self.attack_dir      = (1, 0)

    def attack(self, dx, dy):
        self.attack_cooldown = 40
        self.attack_duration = 6
        self.attack_dir      = (dx, dy)
        self.attacking       = True

    def update(self):
        keys = pygame.key.get_pressed()
        mx = 0; my = 0
        if self.attack_cooldown > 0: self.attack_cooldown -= 1
        if self.attack_duration > 0: self.attack_duration -= 1
        else: self.attack_rect = None
        if keys[pygame.K_j]: mx -= 1
        if keys[pygame.K_l]: mx += 1
        if keys[pygame.K_i]: my -= 1
        if keys[pygame.K_k]: my += 1
        self.rect.x += mx * self.speed
        self.rect.y += my * self.speed
        self.attacking = False
        if self.attack_cooldown <= 0:
            if   keys[pygame.K_RIGHT]: self.attack( 1,  0)
            elif keys[pygame.K_LEFT]:  self.attack(-1,  0)
            elif keys[pygame.K_DOWN]:  self.attack( 0,  1)
            elif keys[pygame.K_UP]:    self.attack( 0, -1)
        if self.attack_cooldown > 30:
            dx, dy = self.attack_dir
            if dx ==  1: self.attack_rect = pygame.Rect(self.rect.right+self.range,      self.rect.centery-60,  40, 120)
            elif dx==-1: self.attack_rect = pygame.Rect(self.rect.x-40-self.range,       self.rect.centery-60,  40, 120)
            elif dy== 1: self.attack_rect = pygame.Rect(self.rect.centerx-60,            self.rect.bottom+self.range, 120, 40)
            elif dy==-1: self.attack_rect = pygame.Rect(self.rect.centerx-60,            self.rect.y-40-self.range,   120, 40)

    def draw(self):
        keys   = pygame.key.get_pressed()
        moving = keys[pygame.K_i] or keys[pygame.K_j] or keys[pygame.K_k] or keys[pygame.K_l]
        attak  = keys[pygame.K_UP] or keys[pygame.K_DOWN] or keys[pygame.K_LEFT] or keys[pygame.K_RIGHT]
        walk_bob    = -30
        head_x      = self.rect.x + self.rect.w // 2
        head_y      = self.rect.y + self.rect.h // 2 - 30
        body_y      = head_y + 42 + walk_bob
        left_leg_x  = head_x - 10
        right_leg_x = head_x + 10
        leg_offset  = -3
        if moving:
            leg_offset = math.sin(pygame.time.get_ticks() * 0.02) * 4
        pygame.draw.ellipse(screen, (0,0,0), pygame.Rect(head_x-20, body_y-10, 40, 48))
        pygame.draw.circle(screen, BLACK, (left_leg_x-5,           body_y+25), 11)
        pygame.draw.circle(screen, BLACK, (left_leg_x+25,          body_y+25), 11)
        pygame.draw.circle(screen, BLACK, (left_leg_x-leg_offset,  body_y+35), 11)
        pygame.draw.circle(screen, BLACK, (right_leg_x+leg_offset, body_y+35), 11)
        pygame.draw.ellipse(screen, (199,207,221), pygame.Rect(head_x-15, body_y-5, 30, 38))
        pygame.draw.circle(screen, (199,207,221), (left_leg_x-leg_offset,  body_y+35), 6)
        pygame.draw.circle(screen, (199,207,221), (left_leg_x-5,           body_y+25), 6)
        pygame.draw.circle(screen, (199,207,221), (left_leg_x+25,          body_y+25), 6)
        pygame.draw.circle(screen, (199,207,221), (right_leg_x+leg_offset, body_y+35), 6)
        pygame.draw.circle(screen, (199,207,221), (head_x, head_y), 35)
        if keys[pygame.K_DOWN] or not attak:
            pygame.draw.circle(screen, BLACK, ((self.rect.x+self.rect.w/2)-4, self.rect.y), 20)
            pygame.draw.circle(screen, BLACK, ((self.rect.x+self.rect.w/2)+4, self.rect.y), 20)
        elif keys[pygame.K_RIGHT] and not keys[pygame.K_LEFT]:
            pygame.draw.circle(screen, BLACK, (self.rect.x+self.rect.w-5, self.rect.y), 20)
        elif not keys[pygame.K_RIGHT] and keys[pygame.K_LEFT]:
            pygame.draw.circle(screen, BLACK, (self.rect.x+5, self.rect.y), 20)
        pygame.draw.circle(screen, (0,0,0), (head_x, head_y), 35, 5)
        if self.attack_rect:
            outline(self.attack_rect, "O")
            pygame.draw.ellipse(screen, (255,255,255), self.attack_rect)


def player_collision():
    dx = spirit.rect.centerx - skeleton.rect.centerx
    dy = spirit.rect.centery  - skeleton.rect.centery
    distance = math.hypot(dx, dy)
    min_distance = 70
    if distance < min_distance and distance != 0:
        overlap = min_distance - distance
        dx /= distance; dy /= distance
        spirit.rect.x += dx * overlap
        spirit.rect.y += dy * overlap


skeleton = Skeleton()
spirit   = Spirit()

LINK_RADIUS = 150


def draw_link():
    start_x, start_y = skeleton.rect.center
    end_x,   end_y   = spirit.rect.center
    dx = end_x - start_x; dy = end_y - start_y
    skeleton_color = BLACK; spirit_color = (234, 50, 60)
    chain_count = 6
    for i in range(chain_count + 1):
        t = i / chain_count
        x = start_x + dx * t; y = start_y + dy * t
        r = skeleton_color[0] + (spirit_color[0]-skeleton_color[0]) * t
        g = skeleton_color[1] + (spirit_color[1]-skeleton_color[1]) * t
        b = skeleton_color[2] + (spirit_color[2]-skeleton_color[2]) * t
        chain_color = (int(r), int(g), int(b))
        size = 10
        pygame.draw.circle(screen, BLACK,       (int(x), int(y)), int(size+5))
        pygame.draw.circle(screen, chain_color, (int(x), int(y)), int(size))


def link_update():
    dx = spirit.rect.centerx - skeleton.rect.centerx
    dy = spirit.rect.centery  - skeleton.rect.centery
    distance = math.hypot(dx, dy)
    if distance <= LINK_RADIUS:
        return
    dx /= distance; dy /= distance
    excess = distance - LINK_RADIUS
    for _ in range(int(excess)):
        old_x = spirit.rect.x
        spirit.rect.x -= dx
        for wall in room.walls:
            if spirit.rect.colliderect(wall):
                spirit.rect.x = old_x; return
        old_y = spirit.rect.y
        spirit.rect.y -= dy
        for wall in room.walls:
            if spirit.rect.colliderect(wall):
                spirit.rect.y = old_y; return


# ── Dialogue ──
dialogue_lines = []
dialogue_index = 0
dialogue_press = True
cur_color = (255, 255, 255)

def call_rpg_text(text, col):
    global dialogue_lines, dialogue_index, game_state, cur_color
    cur_color = col; dialogue_lines = text[:]
    dialogue_index = 0; game_state = "text"

def update_dialogue():
    global dialogue_index, dialogue_press, game_state
    keys = pygame.key.get_pressed()
    if keys[pygame.K_SPACE]:
        if not dialogue_press:
            dialogue_press = True; dialogue_index += 1
            if dialogue_index >= len(dialogue_lines):
                game_state = "play"
    else:
        dialogue_press = False

font = pygame.font.SysFont(None, 40)

def draw_dialogue():
    box = pygame.Rect(40, HEIGHT-180, WIDTH-80, 140)
    pygame.draw.rect(screen, cur_color, box)
    pygame.draw.rect(screen, BLACK, box, 5)
    if dialogue_index < len(dialogue_lines):
        txt = font.render(dialogue_lines[dialogue_index], True, BLACK)
        screen.blit(txt, (box.x+20, box.y+20))


# ── NPC ──
class NPC:
    def __init__(self, x, y, room_x, room_y, color=WHITE, text=None):
        self.color    = color
        self.rect     = pygame.Rect(x, y, 40, 60)
        self.text     = text or []
        self.room_x   = room_x
        self.room_y   = room_y
        self.interact = pygame.Rect(x-50, y-50, 140, 160)
        self.press    = False

    def is_in_current_room(self):
        return self.room_x == room_x and self.room_y == room_y

    def update(self):
        if not self.is_in_current_room(): return
        keys = pygame.key.get_pressed()
        if self.interact.colliderect(skeleton.rect) and keys[pygame.K_SPACE] and not self.press:
            call_rpg_text(self.text, self.color)
        self.press = keys[pygame.K_SPACE]

    def draw(self):
        if not self.is_in_current_room(): return
        walk_bob    = -30
        head_x      = self.rect.x + self.rect.w // 2
        head_y      = self.rect.y + self.rect.h // 2 - 30
        body_y      = head_y + 42 + walk_bob
        left_leg_x  = head_x - 10
        right_leg_x = head_x + 10
        leg_offset  = -3
        pygame.draw.ellipse(screen, (0,0,0), pygame.Rect(head_x-20, body_y-10, 40, 48))
        pygame.draw.circle(screen, BLACK, (left_leg_x-5,           body_y+25), 11)
        pygame.draw.circle(screen, BLACK, (left_leg_x+25,          body_y+25), 11)
        pygame.draw.circle(screen, BLACK, (left_leg_x-leg_offset,  body_y+35), 11)
        pygame.draw.circle(screen, BLACK, (right_leg_x+leg_offset, body_y+35), 11)
        pygame.draw.ellipse(screen, self.color, pygame.Rect(head_x-15, body_y-5, 30, 38))
        pygame.draw.circle(screen, self.color, (left_leg_x-leg_offset,  body_y+35), 6)
        pygame.draw.circle(screen, self.color, (left_leg_x-5,           body_y+25), 6)
        pygame.draw.circle(screen, self.color, (left_leg_x+25,          body_y+25), 6)
        pygame.draw.circle(screen, self.color, (right_leg_x+leg_offset, body_y+35), 6)
        pygame.draw.circle(screen, self.color, (head_x, head_y), 35)
        pygame.draw.circle(screen, BLACK, ((self.rect.x+self.rect.w/2)-4, self.rect.y), 20)
        pygame.draw.circle(screen, BLACK, ((self.rect.x+self.rect.w/2)+4, self.rect.y), 20)
        pygame.draw.circle(screen, (0,0,0), (head_x, head_y), 35, 5)


# ── Button / Door ──
class Button:
    def __init__(self, x, y, w, h, link="void"):
        self.rect          = pygame.Rect(x, y, w, h)
        self.pressed       = False
        self.link_tag      = link
        self.sound_played  = False

    def update(self):
        was_pressed   = self.pressed
        self.pressed  = (self.rect.colliderect(spirit.rect) or
                         self.rect.colliderect(skeleton.rect))
        
        if self.pressed and not self.sound_played:
            Button_press.play()
            self.sound_played = True
        elif not self.pressed:
            self.sound_played = False

    def draw(self):
        colr  = (153, 230, 95) if self.pressed else (234, 50, 60)
        colr2 = (90, 197, 79)  if self.pressed else (196, 36, 48)
        pygame.draw.rect(screen, colr,  self.rect)
        pygame.draw.rect(screen, colr2, self.rect, 20)
        pygame.draw.rect(screen, BLACK, self.rect, 5)


class Door:
    def __init__(self, x, y, w, h, link="void"):
        self.rect     = pygame.Rect(x, y, w, h)
        self.open     = False
        self.link_tag = link

    def draw(self):
        r = pygame.Rect(self.rect.x, self.rect.y,
                        self.rect.w//16, self.rect.h) if self.open else self.rect
        pygame.draw.rect(screen, (255, 200, 37), r)
        pygame.draw.rect(screen, (255, 162, 20), r, 10)
        pygame.draw.rect(screen, BLACK,          r, 5)


# ── Room ──
room_x = 0
room_y = 0


def _find_open_position(walls, margin=60, attempts=200):
    for _ in range(attempts):
        nx = random.randint(margin, WIDTH  - margin)
        ny = random.randint(margin, HEIGHT - margin)
        test = pygame.Rect(nx - 25, ny - 25, 50, 50)
        if not any(w.colliderect(test) for w in walls):
            return nx, ny
    return WIDTH // 2, HEIGHT // 2


class Room:
    def __init__(self, roomer=[], enemy_spawns=None, leech_spawns=None, hugger_spawns=None):
        global room_x, room_y
        self.walls = [
            pygame.Rect(0,      -400, WIDTH,  400),
            pygame.Rect(0,    HEIGHT, WIDTH,  400),
            pygame.Rect(-400,      0,  400, HEIGHT),
            pygame.Rect(WIDTH,     0,  400, HEIGHT),
        ]
        for w in roomer:
            self.walls.append(w)
        self.spirit_blocks  = []
        self.buttons        = []
        self.doors          = []
        self._enemy_spawns  = enemy_spawns  or []
        self._leech_spawns  = leech_spawns  or []
        self._hugger_spawns = hugger_spawns or []
        self._enemies_alive = None
        self._leeches_alive = None
        self._huggers_alive = None
        self.up    = pygame.Rect(0,         0,     WIDTH,  20)
        self.down  = pygame.Rect(0,     HEIGHT-20, WIDTH,  20)
        self.left  = pygame.Rect(0,         0,      20,  HEIGHT)
        self.right = pygame.Rect(WIDTH-20,  0,      20,  HEIGHT)

    def _spawn_enemies(self):
        self._enemies_alive = [Enemy(ex, ey, model) for (ex,ey,model) in self._enemy_spawns]
        leeches = []
        for (lx, ly) in self._leech_spawns:
            test = pygame.Rect(lx-25, ly-25, 50, 50)
            if any(w.colliderect(test) for w in self.walls):
                lx, ly = _find_open_position(self.walls)
            leeches.append(Leech(lx, ly))
        self._leeches_alive = leeches
        self._huggers_alive = [FaceHugger(hx, hy) for (hx,hy) in self._hugger_spawns]

    @property
    def enemies(self):
        if self._enemies_alive is None: self._spawn_enemies()
        return self._enemies_alive

    @property
    def leeches(self):
        if self._leeches_alive is None: self._spawn_enemies()
        return self._leeches_alive

    @property
    def huggers(self):
        if self._huggers_alive is None: self._spawn_enemies()
        return self._huggers_alive

    def update(self):
        global room_x, room_y, room, global_enemies

        if room_x == 1 and room_y == 0 and not self.buttons:
            self.spirit_blocks = [pygame.Rect(920,120,80,160), pygame.Rect(520,360,400,80)]
            self.buttons = [Button(1040,560,120,80,"door1")]
            self.doors   = [Door(520,640,320,80,"door1")]
        if room_x == 1 and room_y == 5 and not self.buttons:
            self.spirit_blocks = [pygame.Rect(760,200,80,80), pygame.Rect(120,560,80,80)]
            self.buttons = [Button(840,80,80,80,"door2"), Button(260,560,240,80,"door2")]
            self.doors   = [Door(520,360,80,120,"door2"), Door(480,80,80,80,"door2"), Door(0,280,120,160,"door2")]
        if room_x == 4 and room_y == 3 and not self.buttons:
            self.spirit_blocks = [pygame.Rect(920,560,80,80), pygame.Rect(120,560,80,80)]
            self.buttons = [Button(440,240,80,80,"door3"), Button(280,240,80,80,"door3"),
                            Button(280,400,80,80,"door3"), Button(920,240,80,80,"door3")]
            self.doors   = [Door(480,80,80,80,"door3"), Door(200,80,80,80,"door3"),
                            Door(120,480,80,80,"door3"), Door(920,80,80,80,"door3")]
        # puzzle4 (0,5) no longer has button/door puzzle — replaced by keycard door

        if room_x == 4 and room_y == 1:   Music(Mushroom_boss)
        elif room_x == 4 and room_y == 4: Music(Leech_boss)
        elif room_x == 5 and room_y == 3: Music(Mind_controller)
        elif Current_Music != Slow_theme: Music(Slow_theme)

        self.collide(skeleton.rect)
        self.parasite_collide(skeleton.rect)
        self.collide(spirit.rect)

        for butt in self.buttons:
            butt.update()

        for door in self.doors:
            was_open = door.open
            door.open = any(b.pressed for b in self.buttons if b.link_tag == door.link_tag)
            if door.open and not was_open:
                Door_open.play()

        self.door_collide(skeleton.rect)
        self.door_collide(spirit.rect)

        for kd in all_keycard_doors:
            kd.collide(skeleton.rect)
            kd.collide(spirit.rect)

        for kc in all_keycards:
            kc.update()

        for plasm in global_plasm:
            for wall in self.walls:
                if wall.colliderect(plasm): plasm.dead = True

        for enemy in self.enemies:   enemy.update(self.walls)
        self._enemies_alive = [e for e in self.enemies if not e.dead]

        for leech in self.leeches:   leech.update(self.walls)
        self._leeches_alive = [l for l in self.leeches if not l.dead]

        for shot in leech_shots:     shot.update(self.walls)
        leech_shots[:] = [s for s in leech_shots if not s.dead]

        for hugger in self.huggers:  hugger.update(self.walls)
        self._huggers_alive = [h for h in self.huggers if not h.dead]

        if room_x == 4 and room_y == 1: star_boss_entity.update(self.walls)
        if room_x == 5 and room_y == 3: sun_boss_entity.update(self.walls)
        if room_x == 4 and room_y == 4: moon_boss_entity.update(self.walls)

        for bp in boss_projectiles:  bp.update(self.walls)
        boss_projectiles[:] = [bp for bp in boss_projectiles if not bp.dead]

        global_enemies = self.enemies

        def _transition():
            leech_shots.clear(); boss_projectiles.clear()

        if self.up.colliderect(skeleton.rect)    and room_cleared(room): _transition(); room_y -= 1; skeleton.rect.centery = HEIGHT-80; spirit.rect.x,spirit.rect.y = skeleton.rect.x+10,skeleton.rect.y
        if self.down.colliderect(skeleton.rect)  and room_cleared(room): _transition(); room_y += 1; skeleton.rect.centery = 80;       spirit.rect.x,spirit.rect.y = skeleton.rect.x+10,skeleton.rect.y
        if self.left.colliderect(skeleton.rect)  and room_cleared(room): _transition(); room_x -= 1; skeleton.rect.centerx = WIDTH-60;  spirit.rect.x,spirit.rect.y = skeleton.rect.x+10,skeleton.rect.y
        if self.right.colliderect(skeleton.rect) and room_cleared(room): _transition(); room_x += 1; skeleton.rect.centerx = 60;       spirit.rect.x,spirit.rect.y = skeleton.rect.x+10,skeleton.rect.y

        room = rooms[room_y][room_x]

    def collide(self, rect):
        for wall in self.walls:
            if rect.colliderect(wall):
                ol=rect.right-wall.left; or_=wall.right-rect.left
                ot=rect.bottom-wall.top; ob=wall.bottom-rect.top
                mn=min(ol,or_,ot,ob)
                if mn==ol:   rect.right =wall.left
                elif mn==or_:rect.left  =wall.right
                elif mn==ot: rect.bottom=wall.top
                else:        rect.top   =wall.bottom

    def door_collide(self, rect):
        for door in self.doors:
            wall = None if door.open else door.rect
            if wall and rect.colliderect(wall):
                ol=rect.right-wall.left; or_=wall.right-rect.left
                ot=rect.bottom-wall.top; ob=wall.bottom-rect.top
                mn=min(ol,or_,ot,ob)
                if mn==ol:   rect.right =wall.left
                elif mn==or_:rect.left  =wall.right
                elif mn==ot: rect.bottom=wall.top
                else:        rect.top   =wall.bottom

    def parasite_collide(self, rect):
        for wall in self.spirit_blocks:
            if rect.colliderect(wall):
                ol=rect.right-wall.left; or_=wall.right-rect.left
                ot=rect.bottom-wall.top; ob=wall.bottom-rect.top
                mn=min(ol,or_,ot,ob)
                if mn==ol:   rect.right =wall.left
                elif mn==or_:rect.left  =wall.right
                elif mn==ot: rect.bottom=wall.top
                else:        rect.top   =wall.bottom

    def draw(self):
        screen.fill(BLACK)
        for j in range(9):
            for i in range(13):
                rectum = pygame.Rect(i*100, j*80, 100, 80)
                pygame.draw.rect(screen, (66,76,110),   rectum)
                pygame.draw.rect(screen, (101,115,146), rectum, 3)
        for wall in self.walls:
            outline(wall, "R")
        for wall in self.walls:
            pygame.draw.rect(screen, (199, 207, 221), wall)
        for wall in self.walls:
            deg = 10
            pygame.draw.rect(screen, (146, 161, 185),
                pygame.Rect(wall.x+deg, wall.y+deg, wall.w-deg*2, wall.h-deg*2))
        for wall in self.spirit_blocks:
            pygame.draw.rect(screen, (234,50,60), wall)
            pygame.draw.rect(screen, BLACK, wall, 5)
        for butt in self.buttons: butt.draw()
        for door in self.doors:   door.draw()
        for kd in all_keycard_doors: kd.draw()
        for kc in all_keycards:      kc.draw()
        for enemy  in self.enemies: enemy.draw()
        for leech  in self.leeches: leech.draw()
        for shot   in leech_shots:  shot.draw()
        for hugger in self.huggers: hugger.draw()
        if room_x==4 and room_y==1: star_boss_entity.draw()
        if room_x==5 and room_y==3: sun_boss_entity.draw()
        if room_x==4 and room_y==4: moon_boss_entity.draw()
        for bp in boss_projectiles: bp.draw()


# ── Wall layouts ──
med_bay = [
    pygame.Rect(0, 0, 1280, 160),
    pygame.Rect(960, 0, 320, 320),
    pygame.Rect(960, 440, 320, 280),
    pygame.Rect(0, 600, 1280, 120),
    pygame.Rect(0, 0, 200, 720),
    pygame.Rect(80, 440, 480, 40),
    pygame.Rect(80, 280, 480, 40),
]
puzzle1 = [
    pygame.Rect(0, 440, 120, 280),
    pygame.Rect(0, 40, 120, 280),
    pygame.Rect(0, 0, 1280, 120),
    pygame.Rect(1160, 40, 120, 680),
    pygame.Rect(0, 640, 520, 80),
    pygame.Rect(840, 640, 360, 80),
    pygame.Rect(920, 280, 120, 400),
]
star1 = [
    pygame.Rect(1160, 40, 120, 240),
    pygame.Rect(1160, 440, 160, 240),
    pygame.Rect(0, 40, 120, 640),
    pygame.Rect(0, 640, 560, 80),
    pygame.Rect(720, 640, 560, 80),
    pygame.Rect(840, 0, 440, 80),
    pygame.Rect(0, 0, 520, 80),
]
star2 = [
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(1160, 40, 120, 240),
    pygame.Rect(1160, 440, 120, 240),
    pygame.Rect(0, 440, 120, 240),
    pygame.Rect(0, 0, 120, 280),
    pygame.Rect(400, 160, 80, 120),
    pygame.Rect(520, 440, 80, 120),
    pygame.Rect(640, 160, 80, 120),
    pygame.Rect(760, 440, 80, 120),
    pygame.Rect(280, 240, 720, 240),
    pygame.Rect(280, 440, 80, 120),
    pygame.Rect(880, 160, 80, 120),
    pygame.Rect(0, 640, 1280, 80),
]
star3 = [
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(1280, 280, 40, 120),
    pygame.Rect(1160, 40, 120, 240),
    pygame.Rect(0, 40, 120, 240),
    pygame.Rect(240, 40, 80, 240),
    pygame.Rect(0, 640, 1280, 80),
    pygame.Rect(240, 440, 80, 240),
    pygame.Rect(960, 40, 80, 240),
    pygame.Rect(960, 440, 80, 240),
    pygame.Rect(1160, 440, 120, 240),
    pygame.Rect(0, 440, 120, 240),
    pygame.Rect(240, 400, 280, 80),
    pygame.Rect(240, 200, 280, 80),
    pygame.Rect(760, 200, 280, 80),
    pygame.Rect(760, 400, 280, 80),
    pygame.Rect(600, 280, 80, 120),
]
star_boss = [
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(0, 40, 120, 240),
    pygame.Rect(0, 640, 1280, 80),
    pygame.Rect(0, 440, 120, 280),
    pygame.Rect(200, 160, 80, 80),
    pygame.Rect(200, 480, 80, 80),
    pygame.Rect(200, 320, 80, 80),
    pygame.Rect(360, 320, 80, 80),
    pygame.Rect(360, 480, 80, 80),
    pygame.Rect(360, 160, 80, 80),
    pygame.Rect(520, 480, 80, 80),
    pygame.Rect(520, 160, 80, 80),
    pygame.Rect(680, 160, 80, 80),
    pygame.Rect(680, 480, 80, 80),
    pygame.Rect(840, 480, 80, 80),
    pygame.Rect(840, 320, 80, 80),
    pygame.Rect(840, 160, 80, 80),
    pygame.Rect(1000, 160, 80, 80),
    pygame.Rect(1000, 320, 80, 80),
    pygame.Rect(1000, 480, 80, 80),
    pygame.Rect(1160, 40, 120, 640),
]
human1 = [
    pygame.Rect(0, 0, 1280, 120),
    pygame.Rect(0, 80, 120, 640),
]
human2 = [
    pygame.Rect(0, 0, 560, 120),
    pygame.Rect(720, 0, 480, 120),
    pygame.Rect(1160, 0, 120, 720),
]
sun1 = [
    pygame.Rect(1280, 280, 40, 120),
    pygame.Rect(0, 640, 560, 80),
    pygame.Rect(720, 640, 560, 80),
    pygame.Rect(1160, 40, 120, 240),
    pygame.Rect(1160, 440, 120, 240),
    pygame.Rect(0, 40, 120, 640),
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(480, 400, 80, 280),
    pygame.Rect(240, 280, 120, 280),
    pygame.Rect(440, 160, 400, 80),
    pygame.Rect(720, 400, 80, 280),
    pygame.Rect(920, 280, 120, 280),
]
sun2 = [
    pygame.Rect(1280, 280, 40, 120),
    pygame.Rect(0, 640, 560, 80),
    pygame.Rect(720, 640, 560, 80),
    pygame.Rect(1160, 40, 120, 240),
    pygame.Rect(1160, 440, 120, 240),
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(0, 40, 120, 240),
    pygame.Rect(0, 440, 120, 240),
    pygame.Rect(720, 320, 160, 160),
    pygame.Rect(280, 400, 120, 160),
    pygame.Rect(280, 160, 120, 160),
    pygame.Rect(480, 240, 120, 240),
    pygame.Rect(960, 200, 120, 360),
    pygame.Rect(680, 160, 400, 80),
]
sun3 = [
    pygame.Rect(1280, 280, 40, 120),
    pygame.Rect(1160, 440, 120, 240),
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(0, 40, 120, 240),
    pygame.Rect(0, 440, 120, 240),
    pygame.Rect(0, 640, 1280, 80),
    pygame.Rect(200, 160, 880, 80),
    pygame.Rect(200, 480, 880, 80),
    pygame.Rect(520, 320, 240, 80),
    pygame.Rect(1160, 40, 120, 240),
]
sun4 = [
    pygame.Rect(1280, 280, 40, 120),
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(0, 40, 120, 240),
    pygame.Rect(0, 440, 120, 240),
    pygame.Rect(1160, 40, 120, 640),
    pygame.Rect(0, 640, 560, 80),
    pygame.Rect(720, 640, 560, 80),
    pygame.Rect(200, 160, 40, 120),
    pygame.Rect(200, 440, 40, 120),
    pygame.Rect(560, 160, 480, 80),
    pygame.Rect(560, 480, 480, 80),
    pygame.Rect(680, 320, 240, 80),
    pygame.Rect(320, 440, 120, 240),
    pygame.Rect(320, 40, 120, 240),
]
human3 = [
    pygame.Rect(0, 0, 120, 680),
    pygame.Rect(0, 600, 1280, 120),
]
human4 = [
    pygame.Rect(0, 600, 560, 120),
    pygame.Rect(720, 600, 560, 120),
    pygame.Rect(1160, 0, 120, 280),
    pygame.Rect(1160, 440, 120, 240),
]
sun5 = [
    pygame.Rect(1280, 280, 40, 120),
    pygame.Rect(0, 640, 1280, 80),
    pygame.Rect(1280, 640, 40, 40),
    pygame.Rect(0, 440, 120, 240),
    pygame.Rect(0, 40, 120, 240),
    pygame.Rect(720, 0, 560, 80),
    pygame.Rect(0, 0, 560, 80),
    pygame.Rect(1160, 40, 120, 640),
    pygame.Rect(280, 320, 720, 80),
    pygame.Rect(280, 160, 160, 80),
    pygame.Rect(840, 160, 160, 80),
    pygame.Rect(520, 160, 240, 80),
    pygame.Rect(840, 480, 160, 80),
    pygame.Rect(280, 480, 160, 80),
    pygame.Rect(520, 480, 240, 80),
]
sun6 = [
    pygame.Rect(0, 0, 560, 80),
    pygame.Rect(0, 0, 120, 720),
    pygame.Rect(1280, 80, 40, 40),
    pygame.Rect(1160, 40, 120, 680),
    pygame.Rect(40, 640, 1200, 80),
    pygame.Rect(720, 0, 560, 80),
]
puzzle2 = [
    pygame.Rect(1280, 280, 40, 120),
    pygame.Rect(1280, 640, 40, 40),
    pygame.Rect(1160, 40, 120, 640),
    pygame.Rect(0, 40, 120, 640),
    pygame.Rect(0, 640, 560, 80),
    pygame.Rect(720, 640, 560, 80),
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(200, 160, 80, 360),
    pygame.Rect(1000, 200, 80, 360),
    pygame.Rect(200, 480, 240, 80),
    pygame.Rect(200, 160, 880, 80),
    pygame.Rect(840, 320, 80, 360),
]
sun_boss = [
    pygame.Rect(1280, 280, 40, 120),
    pygame.Rect(1280, 640, 40, 40),
    pygame.Rect(1160, 40, 120, 640),
    pygame.Rect(0, 40, 120, 640),
    pygame.Rect(0, 640, 1280, 80),
    pygame.Rect(0, 0, 560, 80),
    pygame.Rect(720, 0, 560, 80),
    pygame.Rect(40, 160, 360, 80),
    pygame.Rect(40, 320, 360, 80),
    pygame.Rect(40, 480, 360, 80),
    pygame.Rect(880, 160, 320, 80),
    pygame.Rect(880, 320, 320, 80),
    pygame.Rect(880, 480, 320, 80),
]
moon1 = [
    pygame.Rect(1160, 40, 120, 240),
    pygame.Rect(1160, 440, 120, 240),
    pygame.Rect(0, 0, 560, 80),
    pygame.Rect(0, 640, 560, 80),
    pygame.Rect(720, 640, 560, 80),
    pygame.Rect(0, 40, 120, 640),
    pygame.Rect(720, 0, 560, 80),
]
moon2 = [
    pygame.Rect(0, 640, 1280, 80),
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(0, 40, 120, 240),
    pygame.Rect(0, 440, 120, 240),
    pygame.Rect(1160, 40, 120, 240),
    pygame.Rect(1160, 440, 120, 240),
    pygame.Rect(280, 40, 120, 80),
    pygame.Rect(280, 200, 120, 120),
    pygame.Rect(280, 400, 120, 120),
    pygame.Rect(280, 600, 120, 80),
    pygame.Rect(560, 40, 120, 80),
    pygame.Rect(840, 40, 120, 80),
    pygame.Rect(560, 200, 120, 120),
    pygame.Rect(560, 400, 120, 120),
    pygame.Rect(560, 600, 120, 80),
    pygame.Rect(840, 200, 120, 120),
    pygame.Rect(840, 400, 120, 120),
    pygame.Rect(840, 600, 120, 80),
]
moon3 = [
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(0, 40, 120, 240),
    pygame.Rect(0, 440, 120, 240),
    pygame.Rect(1160, 40, 120, 240),
    pygame.Rect(1160, 440, 120, 240),
    pygame.Rect(320, 40, 80, 240),
    pygame.Rect(200, 200, 200, 80),
    pygame.Rect(200, 440, 200, 80),
    pygame.Rect(0, 640, 1280, 80),
    pygame.Rect(880, 440, 200, 80),
    pygame.Rect(880, 480, 80, 200),
    pygame.Rect(320, 480, 80, 200),
    pygame.Rect(880, 200, 200, 80),
    pygame.Rect(880, 40, 80, 200),
    pygame.Rect(600, 160, 80, 400),
]
moon_boss = [
    pygame.Rect(0, 0, 560, 80),
    pygame.Rect(720, 0, 560, 80),
    pygame.Rect(0, 40, 120, 240),
    pygame.Rect(0, 440, 120, 240),
    pygame.Rect(1160, 40, 120, 640),
    pygame.Rect(0, 640, 1280, 80),
    pygame.Rect(80, 40, 120, 120),
    pygame.Rect(80, 560, 120, 120),
    pygame.Rect(1080, 40, 120, 240),
    pygame.Rect(1080, 440, 120, 240),
    pygame.Rect(1000, 560, 120, 120),
    pygame.Rect(1000, 40, 120, 120),
    pygame.Rect(920, 40, 120, 80),
    pygame.Rect(920, 600, 120, 80),
    pygame.Rect(1120, 240, 80, 240),
]
puzzle3 = [
    pygame.Rect(0, 640, 1280, 80),
    pygame.Rect(1160, 40, 120, 640),
    pygame.Rect(0, 0, 560, 80),
    pygame.Rect(720, 0, 560, 80),
    pygame.Rect(0, 40, 120, 240),
    pygame.Rect(0, 440, 120, 240),
    pygame.Rect(760, 40, 80, 160),
    pygame.Rect(200, 160, 400, 80),
    pygame.Rect(520, 200, 80, 120),
    pygame.Rect(520, 280, 440, 80),
    pygame.Rect(920, 160, 40, 160),
    pygame.Rect(920, 160, 160, 40),
    pygame.Rect(1040, 160, 40, 400),
    pygame.Rect(200, 480, 880, 80),
    pygame.Rect(1000, 720, 40, 40),
]
puzzle4 = [
    pygame.Rect(0, 640, 1280, 80),
    pygame.Rect(1160, 40, 120, 240),
    pygame.Rect(1160, 440, 120, 240),
    pygame.Rect(0, 0, 1280, 80),
    pygame.Rect(0, 40, 120, 640),
    pygame.Rect(760, 320, 320, 80),
    pygame.Rect(400, 320, 280, 80),
    pygame.Rect(280, 480, 200, 80),
    pygame.Rect(200, 320, 120, 80),
    pygame.Rect(640, 160, 160, 80),
    pygame.Rect(880, 40, 320, 200),
    pygame.Rect(560, 480, 640, 200),
    pygame.Rect(760, 200, 40, 160),
    pygame.Rect(640, 200, 40, 160),
    pygame.Rect(400, 360, 80, 160),
    pygame.Rect(80, 480, 120, 200),
    pygame.Rect(280, 360, 40, 160),
    pygame.Rect(80, 40, 480, 200),
]


# ── BOSS ──────────────────────────────────────────────────────────────────────
boss_projectiles = []


class BossProjectile:
    def __init__(self, x, y, dx, dy, speed=5, radius=14, color=(255,200,0)):
        self.x=float(x); self.y=float(y)
        self.dx=dx; self.dy=dy
        self.speed=speed; self.radius=radius; self.color=color
        self.dead=False
        self.rect=pygame.Rect(0,0,radius*2,radius*2); self._sync()

    def _sync(self): self.rect.center=(int(self.x),int(self.y))

    def update(self, walls):
        self.x+=self.dx*self.speed; self.y+=self.dy*self.speed; self._sync()
        if self.rect.right<-100 or self.rect.left>WIDTH+100 or self.rect.bottom<-100 or self.rect.top>HEIGHT+100: self.dead=True
        for wall in walls:
            if self.rect.colliderect(wall): self.dead=True
        if self.rect.colliderect(skeleton.rect): self.dead=True
        if self.rect.colliderect(spirit.rect): spirit.take_damage(1); self.dead=True
        if skeleton.attack_rect and skeleton.attack_rect.colliderect(self.rect): self.dead=True
        for plasm in global_plasm:
            if plasm.rect.colliderect(self.rect): plasm.dead=True; self.dead=True

    def draw(self):
        cx,cy=int(self.x),int(self.y)
        pygame.draw.circle(screen,BLACK,(cx,cy),self.radius+3)
        pygame.draw.circle(screen,self.color,(cx,cy),self.radius)
        r,g,b=self.color
        core=(min(255,r+80),min(255,g+80),min(255,b+80))
        pygame.draw.circle(screen,core,(cx,cy),max(2,self.radius//2))


class Boss:
    def __init__(self, x, y, max_health=30, speed=1.5, size=55):
        self.x=float(x); self.y=float(y)
        self.max_health=max_health; self.health=max_health
        self.speed=speed; self.size=size
        self.dead=False; self.hit_flash=0; self.hit_cooldown=0
        self.phase=0; self.phase_timer=0; self.t=0
        self.rect=pygame.Rect(0,0,size*2,size*2); self._sync()

    def _sync(self): self.rect.center=(int(self.x),int(self.y))

    def take_damage(self, amount=1):
        if self.hit_cooldown>0: return
        self.health-=amount; self.hit_flash=12; self.hit_cooldown=25
        if self.health<=0:
            self.dead=True
            Enemy_die.play()
        else:
            Enemy_hit.play()

    def _fire(self,dx,dy,speed=5,radius=14,color=(255,200,0)):
        dist=math.hypot(dx,dy)
        if dist==0: return
        boss_projectiles.append(BossProjectile(self.x,self.y,dx/dist,dy/dist,speed,radius,color))

    def _fire_ring(self,count,speed=4,radius=12,color=(255,180,0),offset_angle=0):
        for i in range(count):
            angle=math.radians(360/count*i+offset_angle)
            self._fire(math.cos(angle),math.sin(angle),speed,radius,color)

    def _move_toward(self,tx,ty):
        dx=tx-self.x; dy=ty-self.y; dist=math.hypot(dx,dy)
        if dist>0: self.x+=(dx/dist)*self.speed; self.y+=(dy/dist)*self.speed

    def _collide_walls(self,walls):
        self._sync()
        for wall in walls:
            if self.rect.colliderect(wall):
                ol=self.rect.right-wall.left; or_=wall.right-self.rect.left
                ot=self.rect.bottom-wall.top; ob=wall.bottom-self.rect.top
                mn=min(ol,or_,ot,ob)
                if mn==ol:   self.x-=ol
                elif mn==or_:self.x+=or_
                elif mn==ot: self.y-=ot
                else:        self.y+=ob
                self._sync()

    def _check_hits(self):
        if skeleton.attack_rect and skeleton.attack_rect.colliderect(self.rect): self.take_damage(1)
        for plasm in global_plasm:
            if plasm.rect.colliderect(self.rect): plasm.dead=True; self.take_damage(1)
        if self.rect.colliderect(spirit.rect): spirit.take_damage(1)

    def update(self,walls):
        if self.dead: return
        self.t+=1
        if self.hit_cooldown>0: self.hit_cooldown-=1
        if self.hit_flash>0:    self.hit_flash-=1
        if self.phase_timer>0:  self.phase_timer-=1
        self._run_phase(walls)
        self._collide_walls(walls)
        self._check_hits()
        self._sync()

    def _run_phase(self,walls): pass

    def draw(self):
        if self.dead: return


class StarBoss(Boss):
    def __init__(self):
        super().__init__(x=640,y=360,max_health=25,speed=1.8,size=52)
        self.orbit_angle=0.0; self.orbit_r=180; self.shoot_cd=0

    def _run_phase(self,walls):
        hp_pct=self.health/self.max_health
        self.phase=0 if hp_pct>0.6 else (1 if hp_pct>0.3 else 2)
        cx,cy=WIDTH//2,HEIGHT//2
        if self.phase in (0,1):
            spd=0.018 if self.phase==0 else 0.032
            self.orbit_angle+=spd
            self.x=cx+math.cos(self.orbit_angle)*self.orbit_r
            self.y=cy+math.sin(self.orbit_angle)*self.orbit_r
            self.shoot_cd-=1; interval=90 if self.phase==0 else 55
            if self.shoot_cd<=0:
                self.shoot_cd=interval
                if self.phase==0: self._fire_ring(8,speed=4,color=(255,220,50))
                else:
                    dx=spirit.rect.centerx-self.x; dy=spirit.rect.centery-self.y
                    d=math.hypot(dx,dy)
                    if d>0:
                        for spread in (-0.25,0,0.25):
                            angle=math.atan2(dy,dx)+spread
                            self._fire(math.cos(angle),math.sin(angle),speed=6,color=(255,120,20))
        else:
            self.x=cx; self.y=cy; self.shoot_cd-=1
            if self.shoot_cd<=0:
                self.shoot_cd=20
                self._fire_ring(12,speed=3.5,color=(255,60,0),offset_angle=self.t*3)

    def draw(self):
        if self.dead: return
        flash=self.hit_flash>0; cx,cy=int(self.x),int(self.y)
        x=cx; y=cy-150
        def fc(col): return (255,255,255) if flash else col
        pygame.draw.ellipse(screen,fc((110,30,30)),pygame.Rect(x-150,y-120,300,150))
        pygame.draw.ellipse(screen,fc((160,50,50)),pygame.Rect(x-125,y-100,250,100))
        pygame.draw.ellipse(screen,fc((200,80,80)),pygame.Rect(x-70,y-95,140,40))
        for (sx,sy,sr) in [(-80,-60,18),(-20,-85,22),(60,-70,20),(100,-30,16),(-100,-20,14),(10,-40,12)]:
            pygame.draw.circle(screen,fc((230,220,200)),(x+sx,y+sy),sr)
        gills=[(-110,-80,-5),(-80,-55,-75),(-50,-35,-80),(-20,-15,-78),(20,-15,-78),(50,-35,-80),(80,-55,-70),(110,-80,-65)]
        for (gx1,gy1,gy2) in gills:
            pygame.draw.line(screen,fc((180,160,130)),(x+gx1,y+gy1),(x+int(gx1*0.68),y+gy2),4)
        pygame.draw.ellipse(screen,fc((170,150,110)),pygame.Rect(x-90,y+10,180,180))
        pygame.draw.ellipse(screen,fc((200,180,140)),pygame.Rect(x-65,y+30,130,130))
        for (ex,ey) in [(-40,70),(40,70),(0,105)]:
            pygame.draw.circle(screen,fc((0,0,0)),(x+ex,y+ey),15)
            pygame.draw.circle(screen,fc((120,255,120)),(x+ex,y+ey),10)
            pygame.draw.circle(screen,fc((255,255,255)),(x+ex-3,y+ey-3),3)
        pygame.draw.ellipse(screen,fc((80,60,40)),pygame.Rect(x-30,y+135,60,25))
        pygame.draw.ellipse(screen,fc((120,255,120)),pygame.Rect(x-18,y+140,36,10))
        for sx in (-130,130):
            pygame.draw.circle(screen,fc((70,110,60)),(x+sx,y+50),30)
            pygame.draw.circle(screen,fc((150,255,120)),(x+sx,y+50),20)
        pygame.draw.line(screen,fc((150,150,110)),(x-80,y+130),(x-170,y+180),8)
        pygame.draw.line(screen,fc((150,150,110)),(x-170,y+180),(x-220,y+240),6)
        pygame.draw.line(screen,fc((150,150,110)),(x+80,y+130),(x+170,y+180),8)
        pygame.draw.line(screen,fc((150,150,110)),(x+170,y+180),(x+220,y+240),6)
        for px in (-120,0,120):
            py_top=y+80 if px!=0 else y+170; py_bot=y+180 if px!=0 else y+250; pod_y=y+210 if px!=0 else y+280
            pygame.draw.line(screen,fc((180,180,130)),(x+px,py_top),(x+px,py_bot),4)
            pygame.draw.circle(screen,fc((80,130,70)),(x+px,pod_y),18 if px!=0 else 20)
            pygame.draw.circle(screen,fc((180,255,140)),(x+px,pod_y),10 if px!=0 else 12)
        for (lx1,lx2,ly2) in [(-40,-70,260),(40,70,260),(-10,-20,280),(10,20,280)]:
            pygame.draw.line(screen,fc((120,110,80)),(x+lx1,y+185),(x+lx2,y+ly2),8 if abs(lx1)>15 else 6)
        for (gx,gy) in [(-70,20),(80,110),(-40,150),(30,170)]:
            pygame.draw.circle(screen,fc((90,140,70)),(x+gx,y+gy),10)
        if self.phase>=2:
            glow=pygame.Surface((60,60),pygame.SRCALPHA); alpha=int(128+math.sin(self.t*0.2)*80)
            pygame.draw.circle(glow,(120,255,120,alpha),(30,30),28); screen.blit(glow,(cx-30,cy-30))
        bar_w=160; bar_h=8; bar_x=cx-bar_w//2; bar_y=cy-175
        pygame.draw.rect(screen,(60,0,0),(bar_x,bar_y,bar_w,bar_h))
        fill_w=int(bar_w*max(0,self.health/self.max_health))
        pygame.draw.rect(screen,(80,200,80),(bar_x,bar_y,fill_w,bar_h))
        pygame.draw.rect(screen,BLACK,(bar_x-1,bar_y-1,bar_w+2,bar_h+2),2)


class SunBoss(Boss):
    def __init__(self):
        super().__init__(x=640,y=360,max_health=30,speed=1.4,size=58)
        self.shoot_cd=0; self.charge_cd=0; self.charge_dx=0.0; self.charge_dy=0.0
        self.charging=False; self.charge_time=0

    def _run_phase(self,walls):
        hp_pct=self.health/self.max_health
        self.phase=0 if hp_pct>0.6 else (1 if hp_pct>0.3 else 2)
        if self.charging:
            self.x+=self.charge_dx*14; self.y+=self.charge_dy*14
            self.charge_time-=1; self._collide_walls(walls)
            if self.charge_time<=0: self.charging=False; self._fire_ring(16,speed=3,color=(255,120,0))
            return
        if self.phase!=1: self._move_toward(spirit.rect.centerx,spirit.rect.centery)
        else: self.x=640; self.y=360
        self.shoot_cd-=1; interval=70 if self.phase==0 else 45
        if self.shoot_cd<=0:
            self.shoot_cd=interval
            if self.phase==0:
                dx=spirit.rect.centerx-self.x; dy=spirit.rect.centery-self.y; d=math.hypot(dx,dy)
                if d>0:
                    for spread in (-0.4,-0.2,0,0.2,0.4):
                        angle=math.atan2(dy,dx)+spread
                        self._fire(math.cos(angle),math.sin(angle),speed=4,radius=12,color=(255,160,0))
            elif self.phase==1:
                for _ in range(8):
                    dx=spirit.rect.centerx-self.x+random.randint(-60,60)
                    dy=spirit.rect.centery-self.y+random.randint(-60,60)
                    self._fire(dx,dy,speed=2.5,radius=16,color=(255,80,0))
                    self._fire_ring(16,speed=4,color=(255,120,0))
        self.charge_cd-=1
        if self.phase==2 and self.charge_cd<=0 and not self.charging:
            self.charge_cd=150
            dx=spirit.rect.centerx-self.x; dy=spirit.rect.centery-self.y; d=math.hypot(dx,dy)
            if d>0: self.charge_dx=dx/d; self.charge_dy=dy/d
            self.charging=True; self.charge_time=10

    def draw(self):
        if self.dead: return
        flash=self.hit_flash>0; cx,cy=int(self.x),int(self.y)
        def c(col): return (255,255,255) if flash else col
        def sc(ox,oy): return (int(cx+ox),int(cy+oy))
        def si(v): return max(1,int(v))
        AX=-38; AY=-70; lw=si(28)
        pygame.draw.line(screen,c((0,0,0)),sc(AX+130,AY+10),sc(AX+85,AY+35),lw)
        pygame.draw.line(screen,c((0,0,0)),sc(AX+115,AY+145),sc(AX+75,AY+112),lw)
        pygame.draw.line(screen,c((0,0,0)),sc(AX-25,AY+145),sc(AX+10,AY+112),lw)
        pygame.draw.line(screen,c((0,0,0)),sc(AX-50,AY+15),sc(AX+5,AY+40),lw)
        lw2=si(16)
        pygame.draw.line(screen,c((70,0,0)),sc(AX+75,AY-30),sc(AX+105,AY-60),lw2)
        pygame.draw.line(screen,c((70,0,0)),sc(AX+20,AY-30),sc(AX-20,AY-65),lw2)
        pygame.draw.line(screen,c((70,0,0)),sc(AX+85,AY+165),sc(AX+120,AY+200),lw2)
        pygame.draw.line(screen,c((70,0,0)),sc(AX+25,AY+165),sc(AX-20,AY+200),lw2)
        lw3=si(10)
        pygame.draw.line(screen,c((40,0,0)),sc(AX+60,AY+20),sc(AX+90,AY+5),lw3)
        pygame.draw.line(screen,c((40,0,0)),sc(AX+15,AY+20),sc(AX-10,AY+5),lw3)
        pygame.draw.line(screen,c((40,0,0)),sc(AX+70,AY+120),sc(AX+100,AY+140),lw3)
        pygame.draw.line(screen,c((40,0,0)),sc(AX+20,AY+120),sc(AX-10,AY+140),lw3)
        pygame.draw.ellipse(screen,c((0,0,0)),pygame.Rect(sc(AX-24,AY-30)[0],sc(AX-24,AY-30)[1],si(130),si(180)))
        pygame.draw.ellipse(screen,c((170,35,45)),pygame.Rect(sc(AX-12,AY-18)[0],sc(AX-12,AY-18)[1],si(105),si(150)))
        pygame.draw.ellipse(screen,c((120,15,25)),pygame.Rect(sc(AX+2,AY+8)[0],sc(AX+2,AY+8)[1],si(85),si(125)))
        pygame.draw.line(screen,c((100,0,0)),sc(AX+20,AY+25),sc(AX+55,AY+45),si(3))
        pygame.draw.line(screen,c((100,0,0)),sc(AX+55,AY+70),sc(AX+25,AY+95),si(3))
        pygame.draw.line(screen,c((100,0,0)),sc(AX+40,AY+110),sc(AX+70,AY+130),si(3))
        pygame.draw.line(screen,c((100,0,0)),sc(AX+30,AY+40),sc(AX+45,AY+80),si(2))
        pygame.draw.circle(screen,c((0,0,0)),sc(AX+38,AY+62),si(15))
        pygame.draw.circle(screen,c((40,255,200)),sc(AX+38,AY+62),si(10))
        pygame.draw.circle(screen,c((0,0,0)),sc(AX+38,AY+62),si(4))
        pygame.draw.circle(screen,c((210,60,80)),sc(AX+22,AY+48),si(14))
        pygame.draw.circle(screen,c((210,60,80)),sc(AX+60,AY+52),si(14))
        pygame.draw.circle(screen,c((0,0,0)),sc(AX+22,AY+48),si(5))
        pygame.draw.circle(screen,c((0,0,0)),sc(AX+60,AY+52),si(5))
        pygame.draw.circle(screen,c((0,0,0)),sc(AX+35,AY+135),si(20))
        pygame.draw.circle(screen,c((90,0,0)),sc(AX+35,AY+135),si(14))
        pygame.draw.circle(screen,c((0,0,0)),sc(AX+35,AY+135),si(7))
        if self.charging: pygame.draw.circle(screen,(255,255,0),(cx,cy),80,4)
        if self.phase>=1:
            glow=pygame.Surface((80,80),pygame.SRCALPHA); alpha=int(100+math.sin(self.t*0.2)*80)
            pygame.draw.circle(glow,(40,255,200,alpha),(40,40),36); screen.blit(glow,(cx-40,cy-40))
        bar_w=160; bar_h=8; bar_x=cx-bar_w//2; bar_y=cy-100
        pygame.draw.rect(screen,(60,0,0),(bar_x,bar_y,bar_w,bar_h))
        fill_w=int(bar_w*max(0,self.health/self.max_health))
        pygame.draw.rect(screen,(40,220,180),(bar_x,bar_y,fill_w,bar_h))
        pygame.draw.rect(screen,BLACK,(bar_x-1,bar_y-1,bar_w+2,bar_h+2),2)


class MoonBoss(Boss):
    def __init__(self):
        super().__init__(x=640,y=360,max_health=28,speed=0,size=50)
        self.teleport_cd=60; self.spin_angle=0.0; self.spin_cd=0

    def _teleport(self):
        margin=150
        for _ in range(20):
            nx=random.randint(margin,WIDTH-margin); ny=random.randint(margin,HEIGHT-margin)
            if math.hypot(nx-skeleton.rect.centerx,ny-skeleton.rect.centery)>200:
                self.x,self.y=float(nx),float(ny); self._sync(); return

    def _run_phase(self,walls):
        hp_pct=self.health/self.max_health
        self.phase=0 if hp_pct>0.6 else (1 if hp_pct>0.3 else 2)
        self.teleport_cd-=1
        tp_interval=120 if self.phase==0 else (80 if self.phase==1 else 45)
        if self.teleport_cd<=0:
            self.teleport_cd=tp_interval; self._teleport()
            count=6 if self.phase==0 else (8 if self.phase==1 else 12)
            self._fire_ring(count,speed=3.5,color=(120,80,220),offset_angle=self.t*5)
            if self.phase==2:
                dx=spirit.rect.centerx-self.x; dy=spirit.rect.centery-self.y
                self._fire(dx,dy,speed=7,radius=10,color=(200,100,255))
        if self.phase>=1:
            self.spin_cd-=1
            if self.spin_cd<=0:
                self.spin_cd=18 if self.phase==1 else 10; self.spin_angle+=0.35
                self._fire(math.cos(self.spin_angle),math.sin(self.spin_angle),speed=4,radius=10,color=(80,200,255))
                self._fire(math.cos(self.spin_angle+math.pi),math.sin(self.spin_angle+math.pi),speed=4,radius=10,color=(80,200,255))

    def draw(self):
        if self.dead: return
        flash=self.hit_flash>0; cx,cy=int(self.x),int(self.y)
        x=cx-390; y=cy-250
        def fc(col): return (255,255,255) if flash else col
        pygame.draw.ellipse(screen,fc((70,0,0)),pygame.Rect(x+180,y+140,420,220))
        pygame.draw.ellipse(screen,fc((110,20,20)),pygame.Rect(x+195,y+155,390,190))
        pygame.draw.ellipse(screen,fc((140,40,40)),pygame.Rect(x+230,y+180,280,60))
        pygame.draw.ellipse(screen,fc((120,30,30)),pygame.Rect(x+270,y+250,200,40))
        pygame.draw.circle(screen,fc((80,0,0)),(x+150,y+250),120)
        pygame.draw.circle(screen,fc((120,20,20)),(x+150,y+250),95)
        pygame.draw.circle(screen,fc((0,0,0)),(x+150,y+250),75)
        pygame.draw.circle(screen,fc((170,40,40)),(x+150,y+250),65,8)
        for adeg in range(0,360,22):
            a=math.radians(adeg); pygame.draw.circle(screen,fc((240,240,220)),(x+150+int(math.cos(a)*70),y+250+int(math.sin(a)*70)),5)
        for adeg in range(0,360,45):
            a=math.radians(adeg); pygame.draw.circle(screen,fc((220,220,200)),(x+150+int(math.cos(a)*35),y+250+int(math.sin(a)*35)),3)
        pygame.draw.circle(screen,fc((15,15,15)),(x+150,y+250),25)
        for (ex,ey,er,ir) in [(95,170,18,13),(150,145,20,15),(205,170,18,13)]:
            pygame.draw.circle(screen,fc((0,0,0)),(x+ex,y+ey),er)
            pygame.draw.circle(screen,fc((255,70,60)),(x+ex,y+ey),ir)
        pygame.draw.circle(screen,fc((255,255,255)),(x+91,y+166),3)
        pygame.draw.circle(screen,fc((255,255,255)),(x+146,y+141),3)
        pygame.draw.circle(screen,fc((255,255,255)),(x+201,y+166),3)
        for (sx,sy,sr,ir) in [(320,120,35,28),(430,105,40,33),(530,130,35,28)]:
            pygame.draw.circle(screen,fc((0,0,0)),(x+sx,y+sy),sr)
            pygame.draw.circle(screen,fc((180,255,80)),(x+sx,y+sy),ir)
        for (tx1,ty1,tx2,ty2) in [(320,145,300,210),(430,140,410,210),(530,155,500,220)]:
            pygame.draw.line(screen,fc((90,0,0)),(x+tx1,y+ty1),(x+tx2,y+ty2),8)
        for (mx,my_top,my_bot,my_pod) in [(300,190,260,285),(420,185,250,275),(520,200,275,300)]:
            pygame.draw.line(screen,fc((70,0,0)),(x+mx,y+my_top),(x+mx,y+my_bot),5)
            pygame.draw.circle(screen,fc((80,0,0)),(x+mx,y+my_pod),25)
            pygame.draw.circle(screen,fc((130,20,20)),(x+mx,y+my_pod),20)
            pygame.draw.circle(screen,fc((255,70,60)),(x+mx,y+my_pod),6)
            pygame.draw.line(screen,fc((50,0,0)),(x+mx-12,y+my_pod+10),(x+mx-25,y+my_pod+30),2)
            pygame.draw.line(screen,fc((50,0,0)),(x+mx+12,y+my_pod+10),(x+mx+25,y+my_pod+30),2)
        pygame.draw.ellipse(screen,fc((70,0,0)),pygame.Rect(x+520,y+190,160,100))
        pygame.draw.ellipse(screen,fc((100,20,20)),pygame.Rect(x+535,y+205,125,70))
        for (px,pw) in [(650,10),(670,10),(690,10)]:
            pygame.draw.polygon(screen,fc((50,0,0)),[(x+px,y+220),(x+px+40,y+240),(x+px,y+260)])
        for (gx,gy,gr,ic) in [(250,180,12,6),(350,310,15,8),(470,280,10,5)]:
            pygame.draw.circle(screen,fc((100,20,20)),(x+gx,y+gy),gr)
            pygame.draw.circle(screen,fc((130,40,40)),(x+gx,y+gy),ic)
        if self.phase>=1:
            glow=pygame.Surface((80,80),pygame.SRCALPHA); alpha=int(100+math.sin(self.t*0.25)*80)
            pygame.draw.circle(glow,(255,70,60,alpha),(40,40),38); screen.blit(glow,(cx-40,cy-40))
        bar_w=180; bar_h=8; bar_x=cx-bar_w//2; bar_y=cy-140
        pygame.draw.rect(screen,(60,0,0),(bar_x,bar_y,bar_w,bar_h))
        fill_w=int(bar_w*max(0,self.health/self.max_health))
        pygame.draw.rect(screen,(220,50,50),(bar_x,bar_y,fill_w,bar_h))
        pygame.draw.rect(screen,BLACK,(bar_x-1,bar_y-1,bar_w+2,bar_h+2),2)


star_boss_entity = StarBoss()
sun_boss_entity  = SunBoss()
moon_boss_entity = MoonBoss()


rooms = [
    [Room(med_bay), Room(puzzle1), "", "", "", ""],
    ["",
     Room(star1, enemy_spawns=[(640,360,"Mushroom_base"),(400,500,"Mushroom_base")]),
     Room(star2, enemy_spawns=[(300,300,"Mushroom_base"),(900,400,"Mushroom_base")]),
     Room(star3, enemy_spawns=[(640,360,"Mushroom_base"),(350,450,"Mushroom_base")]),
     Room(star_boss), ""],
    [Room(human1), Room(human2),
     Room(sun1,  enemy_spawns=[(640,360,"Mushroom_base")],  leech_spawns=[(300,500)],         hugger_spawns=[(900,300)]),
     Room(sun2,  enemy_spawns=[(300,300,"Mushroom_base"),(900,400,"Mushroom_base")], leech_spawns=[(640,500)], hugger_spawns=[(500,350)]),
     Room(sun3,  enemy_spawns=[(640,300,"Mushroom_base")],  leech_spawns=[(300,400),(900,400)],hugger_spawns=[(640,500)]),
     Room(sun4,  enemy_spawns=[(400,300,"Mushroom_base"),(800,400,"Mushroom_base")], leech_spawns=[(640,550)], hugger_spawns=[(500,400)])],
    [Room(human3), Room(human4),
     Room(sun5,  enemy_spawns=[(300,300,"Mushroom_base"),(900,300,"Mushroom_base")], leech_spawns=[(640,450)], hugger_spawns=[(500,500)]),
     Room(sun6,  enemy_spawns=[(640,360,"Mushroom_base")],  leech_spawns=[(300,300),(900,450)],hugger_spawns=[(640,500)]),
     Room(puzzle2), Room(sun_boss)],
    ["",
     Room(moon1, enemy_spawns=[(640,360,"Mushroom_base"),(400,500,"Mushroom_base")], leech_spawns=[(300,450),(900,450)]),
     Room(moon2, enemy_spawns=[(300,300,"Mushroom_base"),(900,400,"Mushroom_base")], leech_spawns=[(640,550)]),
     Room(moon3, enemy_spawns=[(640,360,"Mushroom_base")],                           leech_spawns=[(300,500),(900,300)]),
     Room(moon_boss), ""],
    [Room(puzzle4), Room(puzzle3), "", "", "", ""],
]


# ── Fonts ─────────────────────────────────────────────────────────────────────
menu_font       = pygame.font.SysFont(None, 64)
title_font      = pygame.font.SysFont(None, 100)
label_font      = pygame.font.SysFont(None, 40)
key_font        = pygame.font.SysFont(None, 36)
small_font      = pygame.font.SysFont(None, 32)
ctrl_title_font = pygame.font.SysFont(None, 60)


def draw_key(x, y, text, w=60, h=60):
    pygame.draw.rect(screen, GRAY, (x, y, w, h))
    pygame.draw.rect(screen, WHITE, (x, y, w, h), 2)
    txt = key_font.render(text, True, WHITE)
    screen.blit(txt, (x + w//2 - txt.get_width()//2, y + h//2 - txt.get_height()//2))


def draw_controls_screen():
    screen.fill(BLACK)
    parasite_title = ctrl_title_font.render("PARASITE", True, WHITE)
    screen.blit(parasite_title, (180, 60))
    screen.blit(label_font.render("MOVE",   True, WHITE), (160, 140))
    screen.blit(label_font.render("ATTACK", True, WHITE), (420, 140))
    draw_key(190, 190, "W"); draw_key(125, 255, "A")
    draw_key(190, 255, "S"); draw_key(255, 255, "D")
    draw_key(450, 190, "T"); draw_key(385, 255, "F")
    draw_key(450, 255, "G"); draw_key(515, 255, "H")
    astronaut_title = ctrl_title_font.render("ASTRONAUT", True, WHITE)
    screen.blit(astronaut_title, (730, 60))
    screen.blit(label_font.render("MOVE",   True, WHITE), (740, 140))
    screen.blit(label_font.render("ATTACK", True, WHITE), (980, 140))
    draw_key(770, 190, "I"); draw_key(705, 255, "J")
    draw_key(770, 255, "K"); draw_key(835, 255, "L")
    draw_key(1040,190, "^"); draw_key(975, 255, "<")
    draw_key(1040,255, str("\/")); draw_key(1105,255, ">")
    
    y = 380
    for line in LORED_LINES:
        if line:
            surf = label_font.render(line, True, WHITE)
            screen.blit(surf, (WIDTH//2 - surf.get_width()//2, y))
        y += 26

    
    back_rect = pygame.Rect(50, HEIGHT - 100, 200, 55)
    pygame.draw.rect(screen, GRAY,  back_rect)
    pygame.draw.rect(screen, WHITE, back_rect, 2)
    back_txt = label_font.render("BACK", True, WHITE)
    screen.blit(back_txt, (back_rect.centerx - back_txt.get_width()//2,
                            back_rect.centery - back_txt.get_height()//2))
    return back_rect

LORED_LINES = [
    "Use SPACE to talk.",
    "",
    "",
    "Your Ship has been overcome with Space Parasites and you have been infected yourself.",
    "Your Parasite has stole all your organs, making you virtually invincible as you have no vitals.",
    "Your Parasite needs to be protected, as it contains your vitals. Protect it at all costs",
    "Your parasite has a ranged shot, whereas you can punch things, faithful astronaut.",
    "",
    "Pls help te ship",
    " - DANT",
]
    

LORE_LINES = [
    "all of it is from https://opengameart.org/",
    "MUSIC and SOUNDS",
    "Space station by AVGVSTA",
    "Space bass by Fupi",
    "Rager - Dead Space (Dubstep) by TheMightyRager",
    "Space Boss Battle Theme by Matthew Pablo",
    "UI Sound Effects Library by Little Robot Sound Factory",
    "Pain sounds by EmoPreben",
    "Hurt / Death sound effect for character by Badre-Eddine",
    "AMAGE SOUNDS (Male) - Audio Pack by VoiceBosch",
    "CODING HELP PROVIDED BY",
    "Chatgpt",
    "Claude",
    "Chatgpt also made the boss sprites.",
]



def draw_lore_screen():
    screen.fill(BLACK)
    y = 80
    for line in LORE_LINES:
        if line:
            surf = label_font.render(line, True, WHITE)
            screen.blit(surf, (WIDTH//2 - surf.get_width()//2, y))
        y += 44
    back_rect = pygame.Rect(50, HEIGHT - 100, 200, 55)
    pygame.draw.rect(screen, GRAY,  back_rect)
    pygame.draw.rect(screen, WHITE, back_rect, 2)
    back_txt = label_font.render("BACK", True, WHITE)
    screen.blit(back_txt, (back_rect.centerx - back_txt.get_width()//2,
                            back_rect.centery - back_txt.get_height()//2))
    return back_rect


def draw_menu(paused=False):
    screen.fill((20,20,30))
    header = "PAUSED" if paused else "PARASITE 0"
    title  = title_font.render(header, True, WHITE)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 120))
    start_y = 300
    options = menu_options_paused if paused else menu_options_main
    for i, option in enumerate(options):
        text = ("> " + option) if i == menu_selection else option
        txt  = menu_font.render(text, True, WHITE)
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, start_y + i * 70))


def room_cleared(room):
    
    return len(room.enemies)==0 and len(room.huggers)==0 and len(room.leeches)==0


def reset_game():
    global room, room_x, room_y, skeleton, spirit, Current_Music
    room_x = 0; room_y = 0 #######################################################
    skeleton = Skeleton(); spirit = Spirit()
    global_plasm.clear(); leech_shots.clear(); boss_projectiles.clear()
    spirit.health = spirit.max_health
    collected_keycards.clear()
    for kc in all_keycards: kc.picked = False
    for row in rooms:
        for r in row:
            if isinstance(r, Room):
                r._enemies_alive=None; r._leeches_alive=None; r._huggers_alive=None
    star_boss_entity.__init__(); sun_boss_entity.__init__(); moon_boss_entity.__init__()
    room = rooms[room_y][room_x]
    Current_Music = "none"
    Music(Slow_theme)


def update_menu(paused=False):
    global menu_selection, menu_input_lock, game_state, running
    keys = pygame.key.get_pressed()
    options = menu_options_paused if paused else menu_options_main
    if keys[pygame.K_UP] and not menu_input_lock:
        menu_selection = (menu_selection - 1) % len(options); menu_input_lock = True
    elif keys[pygame.K_DOWN] and not menu_input_lock:
        menu_selection = (menu_selection + 1) % len(options); menu_input_lock = True
    elif keys[pygame.K_RETURN] and not menu_input_lock:
        choice = options[menu_selection]
        if choice == "START GAME":
            reset_game(); game_state = "play"
        elif choice == "RESUME":
            game_state = "play"
        elif choice == "RESET":
            reset_game(); game_state = "play"
        elif choice == "CONTROLS":
            game_state = "controls"
        elif choice == "Credits":
            game_state = "lore"
        elif choice == "QUIT":
            running = False
        menu_input_lock = True
    elif not keys[pygame.K_UP] and not keys[pygame.K_DOWN] and not keys[pygame.K_RETURN]:
        menu_input_lock = False


# ── NPCs ──────────────────────────────────────────────────────────────────────
npcs = [
    NPC(640,400,room_x=0,room_y=0,color=(12,241,255),
        text=["I'm Glad you finally woke up!","You are in med bay right now, and the ship is overrun with Parasites!","can you save us?","Also . . .","Ummmm . . .","you got a little something on your chest . . .","anyway,","Please help the ship."]),
    NPC(300,350,room_x=0,room_y=2,color=(255,200,50),  text=["This corridor leads to the sun rooms.","Be careful out there."]),
    NPC(700,400,room_x=0,room_y=2,color=(100,220,180), text=["I heard the brutes hit hard.","Try using your Parasite's shots."]),
    NPC(400,300,room_x=1,room_y=2,color=(255,120,80),  text=["The Mushrooms come from the tunnels.","Watch your step."]),
    NPC(800,450,room_x=1,room_y=2,color=(180,100,255), text=["Stay linked. The chain is your lifeline."]),
    NPC(300,450,room_x=0,room_y=3,color=(80,200,255),  text=["The moon zone is below us.","The leeches patrol down there."]),
    NPC(750,350,room_x=0,room_y=3,color=(255,255,100), text=["I used to explore the sun rooms.","Not anymore."]),
    NPC(400,400,room_x=1,room_y=3,color=(200,80,80),   text=["Puzzle rooms are safe zones.","No enemies spawn in them."]),
    NPC(850,300,room_x=1,room_y=3,color=(80,255,160),  text=["The Parasite's ranged attacks have good range.","Use them wisely.","say. . .","What exactly does your Parasite shoot?"]),
]

room = rooms[room_y][room_x]
running    = True
game_state = "menu"

menu_options_main   = ["START GAME", "CONTROLS", "Credits", "QUIT"]
menu_options_paused = ["RESUME", "RESET", "CONTROLS", "QUIT"]
menu_selection      = 0
menu_input_lock     = False
esc_lock            = False
controls_back_rect  = None
lore_back_rect      = None

# ── Main loop ─────────────────────────────────────────────────────────────────
while running:
    dt = clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if game_state == "controls" and controls_back_rect and controls_back_rect.collidepoint(event.pos):
                game_state = "menu"; menu_selection = 0
            if game_state == "lore" and lore_back_rect and lore_back_rect.collidepoint(event.pos):
                game_state = "menu"; menu_selection = 0

    keys = pygame.key.get_pressed()

    if keys[pygame.K_ESCAPE]:
        if not esc_lock:
            esc_lock = True
            if game_state in ("play", "text"):
                game_state = "pause"; menu_selection = 0
            elif game_state == "pause":
                game_state = "play"
    else:
        esc_lock = False

    if game_state == "play":
        spirit.update()
        room.update()
        skeleton.update()
        for plasm in global_plasm: plasm.update()
        global_plasm[:] = [p for p in global_plasm if not p.dead]
        player_collision()
        link_update()
        if spirit.dead:
            game_state = "menu"; menu_selection = 0; reset_game()

    for npc in npcs:
        if game_state == "play": npc.update()

    if game_state == "text":
        update_dialogue()

    if game_state == "menu":
        update_menu(paused=False)

    if game_state == "pause":
        update_menu(paused=True)

    # ── Drawing ──
    room.draw()
    draw_link()
    skeleton.draw()
    for plasm in global_plasm: plasm.draw()
    spirit.draw()

    if game_state in ("play", "text"):
        draw_spirit_hearts(spirit.health, spirit.max_health)

    for npc in npcs: npc.draw()

    if game_state == "text":
        draw_dialogue()

    if game_state == "menu":
        draw_menu(paused=False)

    if game_state == "pause":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        screen.blit(overlay, (0, 0))
        draw_menu(paused=True)

    if game_state == "controls":
        controls_back_rect = draw_controls_screen()

    if game_state == "lore":
        lore_back_rect = draw_lore_screen()

    pygame.display.flip()

pygame.quit()
