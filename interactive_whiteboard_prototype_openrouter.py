# interactive_whiteboard_prototype.py
# -*- coding: utf-8 -*-
import pygame
import sys
import os
from pathlib import Path
import threading
import queue
from io import BytesIO
import base64
import time


pygame.init()


def surface_to_base64(surface):
    buffer = BytesIO()
    pygame.image.save(surface, buffer, "png")
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("utf-8")


def surface_to_png_bytes(surface):
    buffer = BytesIO()
    pygame.image.save(surface, buffer, "png")
    return buffer.getvalue()


class InteractiveWhiteboard:
    def __init__(self):
        self.virtual_w, self.virtual_h = 5760, 3840
        self.canvas = pygame.Surface((self.virtual_w, self.virtual_h), pygame.SRCALPHA)

        info = pygame.display.Info()
        screen_w = info.current_w
        screen_h = info.current_h - 120
        self.screen = pygame.display.set_mode((screen_w, screen_h), pygame.RESIZABLE)
        pygame.display.set_caption("Interactive Whiteboard Prototype")

        self.buttons = {
            'capture': {'x': 527,  'y': 2352, 'w_norm': 556, 'h_norm': 662,
                        'w_press': 476, 'h_press': 649},
            'math':    {'x': 1102, 'y': 2431, 'w_norm': 570, 'h_norm': 654,
                        'w_press': 556, 'h_press': 598},
            'english': {'x': 1655, 'y': 2358, 'w_norm': 550, 'h_norm': 658,
                        'w_press': 466, 'h_press': 637},
        }

        self.whiteboard_inner = {'x': 1781, 'y': 375, 'w': 3793, 'h': 2605}

        # State
        self.mode = "idle"
        self.subject = None
        self.led_state = "off"
        self.animation_frame = 0
        self.capture_press_time = None

        self.ai_responses = queue.Queue()
        self.current_ai_response = ""

        # Animations state
        self.anim_state = None
        self.anim_started = 0
        self.anim_frame_duration = 100
        self.animations = {}

        self.drawing_surface = pygame.Surface((800, 600))
        self.drawing_surface.fill((255, 255, 255))
        self.drawing = False
        self.last_pos = None
        self.pen_size = 3

        self.load_assets()
        self.clock = pygame.time.Clock()
        self.last_update = pygame.time.get_ticks()

        self.script = {
            "welcome":       {"ai_prompt": "Analyze the student's whiteboard work."},
            "math_intro":    {"ai_prompt": "The student wrote a math problem. Analyze it and provide helpful feedback."},
            "english_intro": {"ai_prompt": "The student wrote some English text. Analyze spelling, grammar, and provide constructive feedback."},
        }
        self.current_scene = "welcome"

    # ------------------------------------------------------------------
    def load_assets(self):
        self.assets = {}
        Path("assets").mkdir(exist_ok=True)

        def load(name):
            p = Path("assets") / name
            if p.exists():
                img = pygame.image.load(str(p)).convert_alpha()
                if img.get_size() != (self.virtual_w, self.virtual_h):
                    print(f"⚠ {name} is {img.get_size()}, expected 5760x3840")
                return img
            print(f"⚠ missing asset: {p}")
            return pygame.Surface((self.virtual_w, self.virtual_h), pygame.SRCALPHA)

        self.assets['background']       = load("the_background.png")
        self.assets['device']           = load("device_background.png")
        self.assets['whiteboard_frame'] = load("whiteboard_border.png")

        self.assets['led_red_glow']     = load("led_red_glow.png")
        self.assets['led_red_off']      = load("led_red_off.png")
        self.assets['led_green_glow']   = load("led_green_glow.png")
        self.assets['led_green_off']    = load("led_green_off.png")

        self.assets['capture_normal']   = load("capture_button_normal.png")
        self.assets['capture_pressed']  = load("capture_button_pressed.png")
        self.assets['math_normal']      = load("math_button_normal.png")
        self.assets['math_pressed']     = load("math_button_pressed.png")
        self.assets['english_normal']   = load("english_button_normal.png")
        self.assets['english_pressed']  = load("english_button_pressed.png")

        self.animations = {
            'math':            self.load_anim("anim_math"),
            'english':         self.load_anim("anim_english"),
            'capture':         self.load_anim("anim_capture"),
            'error_offline':   self.load_anim("anim_error_offline"),
            'error_mismatch':  self.load_anim("anim_error_mismatch"),
        }
        print("✓ assets loaded")

    def load_anim(self, prefix, count=10):
        frames = []
        for i in range(1, count + 1):
            p = Path("assets") / f"{prefix}_{i:03d}.png"
            if p.exists():
                frames.append(pygame.image.load(str(p)).convert_alpha())
            else:
                surf = pygame.Surface((300, 300), pygame.SRCALPHA)
                pygame.draw.circle(surf, (120, 120, 140, 180), (150, 150), 90, 6)
                frames.append(surf)
        return frames

    # ------------------------------------------------------------------
    def post_session(self, verdict, explanation, parent_note, escalated=False):
        """Send a session to the backend. Image is included ONLY when escalated."""
        try:
            import requests
            data = {
                "child_id": "amina",
                "subject": self.subject or "math",
                "verdict": verdict,
                "explanation": explanation or "",
                "parent_note": parent_note or "",
                "escalated": str(escalated).lower(),
            }
            files = None
            if escalated:
                image_bytes = surface_to_png_bytes(self.drawing_surface)
                files = {"image": ("capture.png", image_bytes, "image/png")}
            r = requests.post("http://127.0.0.1:8000/session",
                              data=data, files=files, timeout=10)
            if r.status_code != 200:
                print("Upload failed:", r.status_code, r.text)
        except Exception as e:
            print("Upload error:", e)

    # ------------------------------------------------------------------
    def simulate_ai_response(self, prompt):
        from openai import OpenAI
        image_b64 = surface_to_base64(self.drawing_surface)
        api_key = os.environ.get("OPENROUTER_API_KEY")
        if not api_key:
            return "[WARN] OPENROUTER_API_KEY missing."
        client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")
        instruction = (
            "Analyze this handwritten math problem. If correct, start with '[OK]'. "
            "If partially correct, start with '[WARN]'. If wrong, start with '[FAIL]'. "
            "Then explain briefly."
        ) if "math" in prompt.lower() else (
            "Analyze this handwritten English text. If good, start with '[OK]'. "
            "If minor issues, start with '[WARN]'. If significant errors, start with '[FAIL]'. "
            "Then give brief feedback."
        )
        try:
            for attempt in range(3):
                try:
                    r = client.chat.completions.create(
                        model="google/gemma-4-31b-it:free",
                        messages=[
                            {"role": "user", "content": [
                                {"type": "text", "text": instruction},
                                {"type": "image_url",
                                 "image_url": {"url": f"data:image/png;base64,{image_b64}"}}
                            ]}
                        ]
                    )
                    c = r.choices[0].message.content
                    if c:
                        return c
                except Exception as inner:
                    print(f"Attempt {attempt+1} failed: {inner}")
                    if attempt < 2:
                        time.sleep(3)
            return "[WARN] Empty response after retries."
        except Exception as e:
            print(f"API error: {e}")
            self.anim_state = 'error_offline'
            self.anim_started = pygame.time.get_ticks()
            return "[WARN] Analysis failed."

    def generate_parent_note(self):
        from openai import OpenAI
        image_b64 = surface_to_base64(self.drawing_surface)
        client = OpenAI(api_key=os.environ.get("OPENROUTER_API_KEY"),
                        base_url="https://openrouter.ai/api/v1")
        try:
            for attempt in range(3):
                try:
                    r = client.chat.completions.create(
                        model="google/gemma-4-31b-it:free",
                        messages=[{"role": "user", "content": [
                            {"type": "text", "text":
                             "Write a 2-sentence note to this child's parent about the "
                             "handwritten work in this image. Say what the child struggled with "
                             "and one concrete thing to practice together tonight."},
                            {"type": "image_url",
                             "image_url": {"url": f"data:image/png;base64,{image_b64}"}}
                        ]}]
                    )
                    c = r.choices[0].message.content
                    if c:
                        return c
                except Exception as inner:
                    print(f"Attempt {attempt+1} failed: {inner}")
                    if attempt < 2:
                        time.sleep(3)
            return "[WARN] Empty response after retries."
        except Exception as e:
            print(f"API error: {e}")
            self.anim_state = 'error_offline'
            self.anim_started = pygame.time.get_ticks()
            return "[WARN] Analysis failed."

    def get_ai_response_thread(self, prompt):
        self.ai_responses.put(self.simulate_ai_response(prompt))

    # ------------------------------------------------------------------
    def screen_to_virtual(self, pos):
        sw, sh = self.screen.get_size()
        return int(pos[0] * self.virtual_w / sw), int(pos[1] * self.virtual_h / sh)

    def in_button(self, name, x, y):
        b = self.buttons[name]
        w = b['w_press'] if self.mode == name or (name == 'capture' and self.mode == 'capturing') else b['w_norm']
        h = b['h_press'] if self.mode == name or (name == 'capture' and self.mode == 'capturing') else b['h_norm']
        return b['x'] <= x <= b['x'] + w and b['y'] <= y <= b['y'] + h

    def in_whiteboard(self, x, y):
        w = self.whiteboard_inner
        return w['x'] <= x <= w['x'] + w['w'] and w['y'] <= y <= w['y'] + w['h']

    def virtual_to_board(self, x, y):
        w = self.whiteboard_inner
        return (x - w['x']) * 800 / w['w'], (y - w['y']) * 600 / w['h']

    # ------------------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False

        if event.type == pygame.USEREVENT:
            if self.mode == "capturing":
                self.mode = "analyzing"
                self.led_state = "off"
                self.anim_state = None
                prompt = self.script.get(self.current_scene, {}).get(
                    "ai_prompt", "Analyze the student's whiteboard work.")
                threading.Thread(target=self.get_ai_response_thread,
                                 args=(prompt,), daemon=True).start()
            return True

        if event.type == pygame.MOUSEBUTTONDOWN:
            x, y = self.screen_to_virtual(event.pos)
            if self.in_button('capture', x, y):
                if self.mode not in ("capturing", "analyzing"):
                    self.capture_press_time = pygame.time.get_ticks()
            elif self.in_button('math', x, y):
                self.math_button_pressed()
            elif self.in_button('english', x, y):
                self.english_button_pressed()

            if self.in_whiteboard(x, y):
                self.drawing = True
                self.last_pos = self.virtual_to_board(x, y)

        elif event.type == pygame.MOUSEBUTTONUP:
            self.drawing = False
            self.last_pos = None
            if self.capture_press_time is not None:
                held = pygame.time.get_ticks() - self.capture_press_time
                if held > 1500:
                    self.cry_for_help()
                else:
                    self.capture_button_pressed()
                self.capture_press_time = None

        elif event.type == pygame.MOUSEMOTION and self.drawing and self.last_pos:
            x, y = self.screen_to_virtual(event.pos)
            if self.in_whiteboard(x, y):
                cur = self.virtual_to_board(x, y)
                pygame.draw.line(self.drawing_surface, (0, 0, 0),
                                 self.last_pos, cur, self.pen_size)
                self.last_pos = cur
        return True

    # ------------------------------------------------------------------
    def math_button_pressed(self):
        self.mode = "math"
        self.subject = "math"
        self.led_state = "off"
        self.anim_state = 'math'
        self.anim_started = pygame.time.get_ticks()
        self.current_scene = "math_intro"
        print("Math")

    def english_button_pressed(self):
        self.mode = "english"
        self.subject = "english"
        self.led_state = "off"
        self.anim_state = 'english'
        self.anim_started = pygame.time.get_ticks()
        self.current_scene = "english_intro"
        print("English")

    def capture_button_pressed(self):
        if self.mode in ("capturing", "analyzing"):
            return
        self.mode = "capturing"
        self.led_state = "off"
        self.anim_state = 'capture'
        self.anim_started = pygame.time.get_ticks()
        pygame.time.set_timer(pygame.USEREVENT, 2000)
        print("Capture")

    def cry_for_help(self):
        """Long-press CAPTURE — sends escalated session WITH image attached."""
        self.post_session(
            "[HELP]",
            "Child requested help.",
            "Your child is stuck and asked for help.",
            escalated=True,
        )
        print("Help requested")

    # ------------------------------------------------------------------
    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > 100:
            self.animation_frame = (self.animation_frame + 1) % 10
            self.last_update = now

        try:
            self.current_ai_response = self.ai_responses.get_nowait()
            print("AI says:", self.current_ai_response)

            if self.current_ai_response:
                parts = self.current_ai_response.split()
                verdict = parts[0] if parts else "[WARN]"
                note = self.generate_parent_note() or ""
                # Strategy 1: normal session → text only, no image
                self.post_session(verdict, self.current_ai_response, note, escalated=False)

            if self.current_ai_response and "[OK]" in self.current_ai_response:
                self.led_state = "green"
            elif self.current_ai_response:
                self.led_state = "red"

            self.anim_state = None
            pygame.time.set_timer(pygame.USEREVENT, 0)
        except queue.Empty:
            pass

    # ------------------------------------------------------------------
    def draw(self):
        self.canvas.fill((0, 0, 0))

        self.canvas.blit(self.assets['background'], (0, 0))
        self.draw_drawing_surface()
        self.canvas.blit(self.assets['whiteboard_frame'], (0, 0))
        self.canvas.blit(self.assets['device'], (0, 0))

        self.draw_buttons()
        self.draw_leds()
        self.draw_animation()

        scaled = pygame.transform.smoothscale(self.canvas, self.screen.get_size())
        self.screen.blit(scaled, (0, 0))
        pygame.display.flip()

    def draw_drawing_surface(self):
        w = self.whiteboard_inner
        scaled = pygame.transform.smoothscale(self.drawing_surface, (w['w'], w['h']))
        mask = pygame.Surface((w['w'], w['h']), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, w['w'], w['h']),
                         border_radius=200)
        clipped = scaled.copy()
        clipped.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        self.canvas.blit(clipped, (w['x'], w['y']))

    def draw_leds(self):
        if self.led_state == 'red':
            self.canvas.blit(self.assets['led_red_glow'], (0, 0))
        else:
            self.canvas.blit(self.assets['led_red_off'], (0, 0))
        if self.led_state == 'green':
            self.canvas.blit(self.assets['led_green_glow'], (0, 0))
        else:
            self.canvas.blit(self.assets['led_green_off'], (0, 0))

    def draw_buttons(self):
        pressed = {
            'capture': self.mode == "capturing",
            'math':    self.mode == "math",
            'english': self.mode == "english",
        }
        for name in ('capture', 'math', 'english'):
            suffix = 'pressed' if pressed[name] else 'normal'
            self.canvas.blit(self.assets[f"{name}_{suffix}"], (0, 0))

    def draw_animation(self):
        if not self.anim_state:
            return
        frames = self.animations.get(self.anim_state)
        if not frames:
            return
        elapsed = pygame.time.get_ticks() - self.anim_started
        idx = (elapsed // self.anim_frame_duration) % len(frames)
        frame = frames[idx]

        FACE_CX, FACE_CY = 1000, 2000
        size = 300
        scaled = pygame.transform.smoothscale(frame, (size, size))
        self.canvas.blit(scaled, (FACE_CX - size // 2, FACE_CY - size // 2))

    # ------------------------------------------------------------------
    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                running = self.handle_event(event)
            self.update()
            self.draw()
            self.clock.tick(60)
        pygame.time.set_timer(pygame.USEREVENT, 0)
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Path("assets").mkdir(exist_ok=True)
    InteractiveWhiteboard().run()