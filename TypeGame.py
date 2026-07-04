# -*- coding: utf-8 -*-
import pygame
import random
import sys
import asyncio
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Word:
    word: str
    romaji: str
    meaning: str


EASY = [
    Word("\u6c34", "mizu", "water"),
    Word("\u706b", "hi", "fire"),
    Word("\u72ac", "inu", "dog"),
    Word("\u732b", "neko", "cat"),
    Word("\u672c", "hon", "book"),
    Word("\u5c71", "yama", "mountain"),
    Word("\u7a7a", "sora", "sky"),
    Word("\u6708", "tsuki", "moon"),
    Word("\u82b1", "hana", "flower"),
    Word("\u624b", "te", "hand"),
]

MEDIUM = [
    Word("\u5b66\u6821", "gakkou", "school"),
    Word("\u5148\u751f", "sensei", "teacher"),
    Word("\u96fb\u8eca", "densha", "train"),
    Word("\u53cb\u9054", "tomodachi", "friend"),
    Word("\u6642\u9593", "jikan", "time"),
    Word("\u97f3\u697d", "ongaku", "music"),
    Word("\u5bb6\u65cf", "kazoku", "family"),
    Word("\u5929\u6c17", "tenki", "weather"),
    Word("\u6599\u7406", "ryouri", "cooking"),
    Word("\u65c5\u884c", "ryokou", "travel"),
]

HARD = [
    Word("\u81ea\u8ee2\u8eca", "jitensha", "bicycle"),
    Word("\u56f3\u66f8\u9928", "toshokan", "library"),
    Word("\u8a95\u751f\u65e5", "tanjoubi", "birthday"),
    Word("\u7d4c\u9a13", "keiken", "experience"),
    Word("\u6620\u753b\u9928", "eigakan", "cinema"),
    Word("\u65b0\u5e39\u7dda", "shinkansen", "bullet train"),
    Word("\u5192\u9669", "bouken", "adventure"),
    Word("\u6311\u6226", "chousen", "challenge"),
    Word("\u8a18\u5ff5\u65e5", "kinenbi", "anniversary"),
    Word("\u5c06\u6765", "shourai", "future"),
]

POOLS        = {"easy": EASY, "medium": MEDIUM, "hard": HARD}
DIFFICULTIES = ["easy", "medium", "hard"]
MODES        = ["meaning", "romaji"]
DURATIONS    = [30, 60, 90]

MAX_PTS  = 10
MISS_PEN = 2

WHITE = (255, 255, 255)
BLACK = (  0,   0,   0)
GRAY  = (150, 150, 150)
LGRAY = (220, 220, 220)
RED   = (200,  50,  50)
GREEN = ( 50, 180,  50)


@dataclass
class Game:
    difficulty: str        = "easy"
    mode: str              = "meaning"
    duration: int          = 60
    running: bool          = False
    ended: bool            = False
    time_left: float       = 60.0
    word_time: int         = MAX_PTS
    score: int             = 0
    solved: int            = 0
    misses: int            = 0
    current: Optional[Word] = None
    text_input: str        = ""
    feedback: str          = ""
    feedback_color: tuple  = (0, 0, 0)

    def pool(self):
        return POOLS[self.difficulty]

    def target(self):
        if not self.current:
            return ""
        if self.mode == "meaning":
            return self.current.meaning
        return self.current.romaji

    def next_word(self):
        pool            = [w for w in self.pool() if w is not self.current] or self.pool()
        self.current    = random.choice(pool)
        self.word_time  = MAX_PTS
        self.text_input = ""

    def start(self):
        self.running   = True
        self.ended     = False
        self.time_left = float(self.duration)
        self.score     = 0
        self.solved    = 0
        self.misses    = 0
        self.feedback  = ""
        self.next_word()

    def stop(self):
        self.running = False
        self.ended   = True

    def submit(self):
        if not self.running or not self.current:
            return
        if not self.text_input.strip():
            return

        if self.text_input.strip().lower() == self.target().lower():
            points              = max(1, self.word_time)
            self.score         += points
            self.solved        += 1
            self.feedback       = f"+{points} points!"
            self.feedback_color = GREEN
            self.next_word()
        else:
            self.misses        += 1
            self.time_left      = max(0.0, self.time_left - MISS_PEN)
            self.feedback       = f"wrong! -{MISS_PEN}s"
            self.feedback_color = RED
            self.text_input     = ""


W, H = 800, 600


def cycle(lst, current):
    index = lst.index(current)
    return lst[(index + 1) % len(lst)]


async def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("type.race")
    clock = pygame.time.Clock()

    font_small  = pygame.font.Font("NotoSansJP-Regular.ttf", 18)
    font_medium = pygame.font.Font("NotoSansJP-Regular.ttf", 28)
    font_large  = pygame.font.Font("NotoSansJP-Regular.ttf", 72)

    g     = Game()
    last  = pygame.time.get_ticks()
    accum = 0.0

    while True:
        now   = pygame.time.get_ticks()
        dt    = (now - last) / 1000.0
        last  = now

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if e.type == pygame.KEYDOWN:
                if g.running:
                    if e.key == pygame.K_RETURN:
                        g.submit()
                    elif e.key == pygame.K_BACKSPACE:
                        g.text_input = g.text_input[:-1]
                    elif e.key == pygame.K_ESCAPE:
                        g.stop()
                    else:
                        ch = e.unicode
                        if ch and ch.isprintable() and len(g.text_input) < 40:
                            g.text_input += ch

                elif g.ended:
                    if e.key == pygame.K_RETURN:
                        g.start()
                    elif e.key == pygame.K_ESCAPE:
                        g.ended = False

                else:
                    if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                        g.start()

            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                mx, my = e.pos

                if not g.running and not g.ended:
                    if 40 <= my <= 70:
                        if 40 <= mx <= 200:
                            g.difficulty = cycle(DIFFICULTIES, g.difficulty)
                        elif 220 <= mx <= 380:
                            g.mode = cycle(MODES, g.mode)
                        elif 400 <= mx <= 520:
                            g.duration  = cycle(DURATIONS, g.duration)
                            g.time_left = float(g.duration)

                    if 260 <= mx <= 540 and 300 <= my <= 350:
                        g.start()

                if g.ended:
                    if 200 <= mx <= 440 and 400 <= my <= 450:
                        g.start()
                    elif 460 <= mx <= 700 and 400 <= my <= 450:
                        g.ended = False

        if g.running:
            accum += dt
            while accum >= 1.0:
                accum       -= 1.0
                g.time_left -= 1
                g.word_time  = max(0, g.word_time - 1)

                if g.time_left <= 0:
                    g.time_left = 0
                    g.stop()
                    break

                if g.word_time <= 0:
                    g.misses        += 1
                    g.time_left      = max(0.0, g.time_left - MISS_PEN)
                    g.feedback       = "time's up on that word!"
                    g.feedback_color = RED
                    g.next_word()

        screen.fill(WHITE)

        if g.running and g.current:
            time_text  = font_medium.render(f"Time: {int(g.time_left)}s", True, BLACK)
            score_text = font_medium.render(f"Score: {g.score}", True, BLACK)
            pts_text   = font_small.render(f"Word worth: {g.word_time} pts", True, GRAY)
            word_text  = font_large.render(g.current.word, True, BLACK)
            mode_label = "meaning" if g.mode == "meaning" else "romaji"
            hint_text  = font_small.render(f"type the {mode_label}", True, GRAY)
            input_text = font_medium.render(g.text_input + "|", True, BLACK)
            fb_text    = font_small.render(g.feedback, True, g.feedback_color)

            screen.blit(time_text,  (40, 40))
            screen.blit(score_text, (W - 160, 40))
            screen.blit(word_text,  (W // 2 - word_text.get_width() // 2, 160))
            screen.blit(hint_text,  (W // 2 - hint_text.get_width() // 2, 280))
            screen.blit(pts_text,   (W // 2 - pts_text.get_width() // 2,  310))

            pygame.draw.rect(screen, LGRAY, (100, 370, W - 200, 50), border_radius=6)
            screen.blit(input_text, (120, 382))
            screen.blit(fb_text,    (W // 2 - fb_text.get_width() // 2, 440))

            esc_text = font_small.render("ESC to quit", True, LGRAY)
            screen.blit(esc_text, (W // 2 - esc_text.get_width() // 2, H - 30))

        elif g.ended:
            title      = font_large.render(str(g.score), True, BLACK)
            sub        = font_medium.render("final score", True, GRAY)
            solved     = font_small.render(f"solved: {g.solved}   missed: {g.misses}", True, GRAY)
            again_rect = pygame.Rect(200, 400, 240, 50)
            menu_rect  = pygame.Rect(460, 400, 240, 50)
            again_text = font_medium.render("play again", True, WHITE)
            menu_text  = font_medium.render("main menu", True, BLACK)

            screen.blit(title,  (W // 2 - title.get_width() // 2,  160))
            screen.blit(sub,    (W // 2 - sub.get_width() // 2,    250))
            screen.blit(solved, (W // 2 - solved.get_width() // 2, 300))

            pygame.draw.rect(screen, BLACK, again_rect, border_radius=6)
            pygame.draw.rect(screen, LGRAY, menu_rect,  border_radius=6)
            screen.blit(again_text, (again_rect.centerx - again_text.get_width() // 2, again_rect.centery - 14))
            screen.blit(menu_text,  (menu_rect.centerx  - menu_text.get_width() // 2,  menu_rect.centery  - 14))

        else:
            title      = font_large.render("type.race", True, BLACK)
            sub        = font_medium.render("japanese", True, GRAY)
            diff_text  = font_small.render(f"difficulty: {g.difficulty}", True, BLACK)
            mode_text  = font_small.render(f"mode: {g.mode}", True, BLACK)
            dur_text   = font_small.render(f"time: {g.duration}s", True, BLACK)
            hint       = font_small.render("click options to change  |  press enter to start", True, GRAY)
            start_rect = pygame.Rect(260, 300, 280, 50)
            start_text = font_medium.render("start", True, WHITE)

            screen.blit(title,     (W // 2 - title.get_width() // 2,     80))
            screen.blit(sub,       (W // 2 - sub.get_width() // 2,       170))
            screen.blit(diff_text, (40,  220))
            screen.blit(mode_text, (220, 220))
            screen.blit(dur_text,  (400, 220))
            screen.blit(hint,      (W // 2 - hint.get_width() // 2,      270))

            pygame.draw.rect(screen, BLACK, start_rect, border_radius=6)
            screen.blit(start_text, (start_rect.centerx - start_text.get_width() // 2, start_rect.centery - 14))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


asyncio.run(main())