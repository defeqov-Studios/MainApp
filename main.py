import math
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Rectangle
from kivy.uix.label import Label
from kivy.uix.widget import Widget


class Game(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.label = Label(font_size="22sp", size_hint=(None, None))
        self.add_widget(self.label)
        self.move_touch = None
        self.move_origin = (0, 0)
        self.move_vec = (0, 0)
        self.fire_touch = None
        self.reset()
        Clock.schedule_interval(self.update, 1 / 60)

    def reset(self):
        self.px = Window.width / 2
        self.py = Window.height / 2
        self.hp = 100.0
        self.score = 0
        self.bullets = []
        self.enemies = []
        self.cool = 0.0
        self.spawn = 0.0
        self.t = 0.0
        self.dead = False
        self.dirx, self.diry = 1.0, 0.0

    def on_touch_down(self, touch):
        if self.dead:
            self.reset()
            return True
        if touch.x < Window.width / 2:
            if self.move_touch is None:
                self.move_touch = touch
                self.move_origin = (touch.x, touch.y)
        else:
            self.fire_touch = touch
        return True

    def on_touch_move(self, touch):
        if touch is self.move_touch:
            dx = touch.x - self.move_origin[0]
            dy = touch.y - self.move_origin[1]
            d = math.hypot(dx, dy)
            if d > 0:
                k = min(d, 100) / 100
                self.move_vec = (dx / d * k, dy / d * k)
        return True

    def on_touch_up(self, touch):
        if touch is self.move_touch:
            self.move_touch = None
            self.move_vec = (0, 0)
        if touch is self.fire_touch:
            self.fire_touch = None
        return True

    def update(self, dt):
        W, H = Window.size
        if not self.dead:
            self.t += dt
            speed = 260
            self.px = min(max(self.px + self.move_vec[0] * speed * dt, 20), W - 20)
            self.py = min(max(self.py + self.move_vec[1] * speed * dt, 20), H - 20)

            # shooting: auto-aim at the nearest enemy
            self.cool -= dt
            if self.fire_touch is not None and self.cool <= 0:
                self.cool = 0.18
                if self.enemies:
                    e = min(self.enemies, key=lambda e: (e[0] - self.px) ** 2 + (e[1] - self.py) ** 2)
                    dx, dy = e[0] - self.px, e[1] - self.py
                    d = math.hypot(dx, dy) or 1
                    self.dirx, self.diry = dx / d, dy / d
                self.bullets.append([self.px, self.py, self.dirx * 700, self.diry * 700])

            for b in self.bullets:
                b[0] += b[2] * dt
                b[1] += b[3] * dt
            self.bullets = [b for b in self.bullets if 0 < b[0] < W and 0 < b[1] < H]

            # spawn enemies
            self.spawn -= dt
            if self.spawn <= 0:
                self.spawn = max(0.35, 1.2 - self.t / 60)
                side = random.choice("lrtb")
                if side == "l":
                    x, y = 0, random.uniform(0, H)
                elif side == "r":
                    x, y = W, random.uniform(0, H)
                elif side == "t":
                    x, y = random.uniform(0, W), H
                else:
                    x, y = random.uniform(0, W), 0
                self.enemies.append([x, y])

            # move enemies and check hits
            for e in self.enemies:
                dx, dy = self.px - e[0], self.py - e[1]
                d = math.hypot(dx, dy) or 1
                e[0] += dx / d * 90 * dt
                e[1] += dy / d * 90 * dt
                if d < 30:
                    self.hp -= 35 * dt
            alive = []
            for e in self.enemies:
                hit = False
                for b in self.bullets:
                    if math.hypot(b[0] - e[0], b[1] - e[1]) < 22:
                        b[0] = -999
                        hit = True
                        self.score += 10
                        break
                if not hit:
                    alive.append(e)
            self.enemies = alive
            self.bullets = [b for b in self.bullets if b[0] > -900]
            if self.hp <= 0:
                self.dead = True

        self.draw()

    def draw(self):
        W, H = Window.size
        self.canvas.before.clear()
        with self.canvas.before:
            Color(0.08, 0.09, 0.12)
            Rectangle(pos=(0, 0), size=(W, H))
            Color(0.2, 0.9, 0.3)
            Ellipse(pos=(self.px - 18, self.py - 18), size=(36, 36))
            Color(1, 0.9, 0.2)
            for b in self.bullets:
                Ellipse(pos=(b[0] - 4, b[1] - 4), size=(8, 8))
            Color(0.95, 0.2, 0.2)
            for e in self.enemies:
                Ellipse(pos=(e[0] - 15, e[1] - 15), size=(30, 30))
            if self.move_touch is not None:
                Color(1, 1, 1, 0.25)
                Ellipse(pos=(self.move_origin[0] - 50, self.move_origin[1] - 50), size=(100, 100))
            Color(1, 1, 1, 0.12)
            Ellipse(pos=(W - 170, 40), size=(130, 130))
        txt = "HP: %d   Score: %d" % (max(self.hp, 0), self.score)
        if self.dead:
            txt += "   GAME OVER - tap to restart"
        self.label.text = txt
        self.label.texture_update()
        self.label.size = self.label.texture_size
        self.label.pos = (10, H - self.label.height - 10)


class ShooterApp(App):
    def build(self):
        return Game()


if __name__ == "__main__":
    ShooterApp().run()
          
