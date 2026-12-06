import tkinter as tk
from tkinter import Toplevel, Label, Scrollbar, Text, Button, Frame
from PIL import Image, ImageTk
import pygame
import math
import random
import time
from itertools import cycle

# ======================
# DISEASE CONFIGURATIONS
# ======================
DISEASES = {
    "Progeria": {
        "color": (255, 100, 100),
        "infection_rate": 0.04,
        "transmission": "air",
        "radius": 5,
        "max_spread_distance": 10,
        "description": "Rapid aging disease affecting children",
        "dialogue": [
            "Child complaining of joint pain...",
            "Pediatrician reports accelerated aging symptoms",
            "Parents worried about rapid hair loss",
            "Nurse notes stunted growth in patient",
            "Doctor confirms progeria diagnosis"
        ]
    },
    "FOP": {
        "color": (150, 75, 0),
        "infection_rate": 0.02,
        "transmission": "land",
        "radius": 8,
        "max_spread_distance": 10,
        "description": "Muscle tissue turns to bone",
        "dialogue": [
            "Patient reports muscle stiffness...",
            "X-ray shows abnormal bone growth",
            "Doctor confirms FOP diagnosis",
            "Physical therapy session cancelled - too painful",
            "New case of muscle ossification reported"
        ]
    },
    "Stiff Person": {
        "color": (0, 150, 200),
        "infection_rate": 0.03,
        "transmission": "both",
        "radius": 6,
        "max_spread_distance": 10,
        "description": "Severe muscle stiffness and spasms",
        "dialogue": [
            "Patient experiencing severe muscle spasms...",
            "Neurologist notes hyperactive reflexes",
            "Muscle relaxants prescribed",
            "Patient falls due to sudden stiffness",
            "New case of SPS confirmed"
        ]
    },
    "Harlequin": {
        "color": (255, 0, 255),
        "infection_rate": 0.05,
        "transmission": "air",
        "radius": 4,
        "max_spread_distance": 10,
        "description": "Severe skin disorder",
        "dialogue": [
            "Newborn with thick, plate-like skin...",
            "Dermatologist confirms harlequin ichthyosis",
            "Nursing staff applying intensive moisturizers",
            "Parents receiving genetic counseling",
            "Neonatal team monitoring skin cracking"
        ]
    }
}

# ====================
# MAIN MENU WINDOW
# ====================
class MainMenu:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title('Infectio - Main Menu')
        self.root.geometry('800x800')
        self.root.configure(bg='#111111')
        self.load_background()
        self.create_widgets()

    def load_background(self):
        try:
            self.bg_image = Image.open('MainMenuWorldMap.jpg')
            self.bg_photo = ImageTk.PhotoImage(self.bg_image)
            Label(self.root, image=self.bg_photo).place(relx=0, rely=0, relwidth=1, relheight=1)
        except Exception as e:
            print(f"Background error: {e}")

    def create_widgets(self):
        main_frame = Frame(self.root, bg='#111111')
        main_frame.place(relx=0.5, rely=0.5, anchor='center')

        Button(
            main_frame, text='Start', font=('Arial', 14, 'bold'),
            width=20, height=2, bg='#333333', fg='white',
            command=self.show_disease_selection
        ).pack(pady=10)

        bottom_frame = Frame(main_frame, bg='#111111')
        bottom_frame.pack(pady=10)

        Button(
            bottom_frame, text='Settings', font=('Arial', 12), width=12,
            bg='#333333', fg='white', command=self.show_settings
        ).pack(side='left', padx=5)

        Button(
            bottom_frame, text='Help', font=('Arial', 12), width=12,
            bg='#333333', fg='white', command=self.show_help
        ).pack(side='left', padx=5)

    def show_disease_selection(self):
        DiseaseSelection(self.root)

    def show_settings(self):
        SettingsWindow()

    def show_help(self):
        HelpWindow()

    def run(self):
        self.root.mainloop()

# ========================
# DISEASE SELECTION WINDOW
# ========================
class DiseaseSelection:
    def __init__(self, parent):
        self.window = Toplevel(parent)
        self.window.title("Select Disease")
        self.window.geometry("600x400")
        self.window.configure(bg='#222222')

        Label(
            self.window, text="Choose Your Disease",
            font=('Arial', 16), bg='#222222', fg='white'
        ).pack(pady=20)

        disease_frame = Frame(self.window, bg='#222222')
        disease_frame.pack(expand=True)

        for i, (name, config) in enumerate(DISEASES.items()):
            btn = Button(
                disease_frame,
                text=f"{name}\n{config['description']}",
                width=20, height=3, wraplength=150,
                bg=f"#{config['color'][0]:02x}{config['color'][1]:02x}{config['color'][2]:02x}",
                command=lambda n=name: self.start_game(n)
            )
            btn.grid(row=i//2, column=i%2, padx=10, pady=10)

    def start_game(self, disease_name):
        self.window.destroy()
        PandemicSimulator(DISEASES[disease_name], disease_name).run()

# ====================
# PANDEMIC SIMULATOR
# ====================
class PandemicSimulator:
    def __init__(self, disease_config, disease_name):
        self.disease = disease_config
        self.disease_name = disease_name
        pygame.init()
        self.load_assets()
        self.init_game_vars()

    def load_assets(self):
        # Load the world map and build a mask for precise land detection
        self.map_image = pygame.image.load('WorldMap.jpg')
        self.w, self.h = self.map_image.get_size()
        self.screen = pygame.display.set_mode((self.w, self.h))
        self.map_image = self.map_image.convert_alpha()  # needs a display mode first
        caption = 'Infectio - {} Simulation'.format(self.disease_name)
        pygame.display.set_caption(caption)

        # Create a binary mask of all pixels close to the silver continent color
        self.continent_mask = pygame.mask.from_threshold(
            self.map_image,
            (200, 200, 200),  # target silver
            (60, 60, 60)      # tolerance
        )

        # Precompute a simple boolean land mask from the mask for speed
        self.land_mask = [
            [self.continent_mask.get_at((x, y)) == 1 for y in range(self.h)]
            for x in range(self.w)
        ]

    def init_game_vars(self):
        self.clock = pygame.time.Clock()
        self.infection_frontier = []
        self.infected_pixels = set()
        self.airplanes = []
        self.paused = False
        self.back_button_rect = pygame.Rect(20, 20, 100, 40)
        self.back_hover = False
        self.hover_stats = False
        self.stats_alpha = 0
        self.back_alpha = 0
        self.total_land = sum(sum(row) for row in self.land_mask)
        self.last_plane_time = 0
        self.button_click_animations = []

        # Stats
        self.infected_count = 0
        self.death_count = 0
        self.cured_count = 0
        self.death_pixels = set()
        self.cured_pixels = set()

        # Dialogue
        self.dialogue_box = pygame.Rect(50, self.h - 50, self.w - 50, 20)
        self.current_dialogue = ''
        self.display_dialogue = ''
        self.dialogue_index = 0
        self.last_dialogue_time = 0
        self.dialogue_cooldown = 8000
        self.typewriter_speed = 1
        self.dialogue_cycle = cycle(self.disease['dialogue'])
        self.last_dialogue = ''
        self.next_dialogue()

    def run(self):
        running = True
        while running:
            running = not self.handle_events()
            if not self.paused:
                self.spread_infection()
                self.update_airplanes()
                self.update_stats()
                self.update_dialogue()
                self.update_animations()
            self.draw_frame()
            self.clock.tick(60)
        pygame.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return True
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.back_button_rect.collidepoint(event.pos):
                    self.add_button_animation(self.back_button_rect)
                    return True
                self.handle_click(event.pos)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_p:
                self.paused = not self.paused
            if event.type == pygame.MOUSEMOTION:
                self.handle_hover(event.pos)
        return False

    def handle_hover(self, pos):
        stats_rect = pygame.Rect(self.w - 200, 10, 190, 100)
        self.hover_stats = stats_rect.collidepoint(pos)
        self.back_hover = self.back_button_rect.collidepoint(pos)

    def add_button_animation(self, rect):
        self.button_click_animations.append({
            'rect': pygame.Rect(rect),
            'alpha': 255,
            'time': pygame.time.get_ticks()
        })

    def handle_click(self, pos):
        x, y = pos
        if 0 <= x < self.w and 0 <= y < self.h and self.land_mask[x][y]:
            if (x, y) not in self.infected_pixels:
                self.infected_pixels.add((x, y))
                self.infection_frontier.append(((x, y), 0))
                self.infected_count += 1
                self.add_button_animation(pygame.Rect(x-10, y-10, 20, 20))

    def spread_infection(self):
        new = []
        for (x, y), dist in self.infection_frontier[:]:
            if dist < self.disease['max_spread_distance']:
                for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                    nx, ny = x+dx, y+dy
                    if (0 <= nx < self.w and 0 <= ny < self.h
                        and self.land_mask[nx][ny]
                        and (nx, ny) not in self.infected_pixels
                        and random.random() < self.disease['infection_rate']):
                        self.infected_pixels.add((nx, ny))
                        new.append(((nx, ny), dist+1))
                        self.infected_count += 1
        self.infection_frontier.extend(new)

    def update_airplanes(self):
        now = pygame.time.get_ticks()
        if (self.disease['transmission'] in ['air','both']
            and len(self.airplanes) < 5
            and now - self.last_plane_time > 3000
            and len(self.infected_pixels) > 10):
            src = random.choice(tuple(self.infected_pixels))
            dest = (random.randint(0, self.w-1), random.randint(0, self.h-1))
            if self.land_mask[dest[0]][dest[1]]:
                self.airplanes.append({
                    'pos': pygame.Vector2(src),
                    'dest': pygame.Vector2(dest),
                    'speed': 0.8 + random.random()*0.4,
                    'path': [],
                    'color': self.disease['color']
                })
                self.last_plane_time = now
        for plane in self.airplanes[:]:
            plane['path'].append(plane['pos'].copy())
            if len(plane['path']) > 30:
                plane['path'].pop(0)
            direction = plane['dest'] - plane['pos']
            if direction.length() > plane['speed']:
                direction.scale_to_length(plane['speed'])
            plane['pos'] += direction
            if plane['pos'].distance_to(plane['dest']) < plane['speed']:
                ix, iy = int(plane['pos'].x), int(plane['pos'].y)
                if (ix, iy) not in self.infected_pixels:
                    self.infected_pixels.add((ix, iy))
                    self.infection_frontier.append(((ix, iy), 0))
                    self.infected_count += 1
                self.airplanes.remove(plane)

    def update_stats(self):
        if random.random() < 0.01 and self.infected_pixels:
            deaths = random.randint(1, max(1, len(self.infected_pixels)//1000))
            for _ in range(deaths):
                pos = random.choice(tuple(self.infected_pixels))
                self.infected_pixels.remove(pos)
                self.death_pixels.add(pos)
            self.death_count += deaths
        if random.random() < 0.005 and self.infected_pixels:
            cures = random.randint(1, max(1, len(self.infected_pixels)//2000))
            for _ in range(cures):
                pos = random.choice(tuple(self.infected_pixels))
                self.infected_pixels.remove(pos)
                self.cured_pixels.add(pos)
            self.cured_count += cures

    def next_dialogue(self):
        while True:
            dlg = next(self.dialogue_cycle)
            if dlg != self.last_dialogue:
                self.last_dialogue = dlg
                self.current_dialogue = dlg
                self.display_dialogue = ''
                self.dialogue_index = 0
                break

    def update_dialogue(self):
        now = pygame.time.get_ticks()
        if self.dialogue_index < len(self.current_dialogue):
            end = self.dialogue_index + self.typewriter_speed
            self.display_dialogue += self.current_dialogue[self.dialogue_index:end]
            self.dialogue_index = end
        elif now - self.last_dialogue_time > self.dialogue_cooldown:
            self.next_dialogue()
            self.last_dialogue_time = now

    def update_animations(self):
        now = pygame.time.get_ticks()
        for anim in self.button_click_animations[:]:
            if now - anim['time'] > 300:
                self.button_click_animations.remove(anim)
            else:
                anim['alpha'] = int(255 * (1 - (now - anim['time'])/300))
        self.stats_alpha = min(200, max(0, self.stats_alpha + (15 if self.hover_stats else -15)))
        self.back_alpha = min(200, max(0, self.back_alpha + (15 if self.back_hover else -15)))

    def draw_frame(self):
        self.screen.blit(self.map_image, (0,0))
        self.draw_infection()
        self.draw_outcomes()
        self.draw_airplanes()
        self.draw_ui()
        self.draw_back_button()
        self.draw_dialogue_box()
        self.draw_click_animations()
        pygame.display.flip()

    def draw_infection(self):
        surf = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        for x, y in self.infected_pixels:
            pygame.draw.circle(surf, (*self.disease['color'], 200), (x,y), self.disease['radius'])
        self.screen.blit(surf, (0,0))

    def draw_outcomes(self):
        surf = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        for x,y in self.cured_pixels:
            pygame.draw.circle(surf, (0,255,0,200), (x,y), self.disease['radius'])
        for x,y in self.death_pixels:
            pygame.draw.circle(surf, (0,0,0,200), (x,y), self.disease['radius'])
        self.screen.blit(surf, (0,0))

    def draw_airplanes(self):
        for plane in self.airplanes:
            for i,pos in enumerate(plane['path']):
                alpha = int(255*(i+1)/len(plane['path']))
                pygame.draw.circle(
                    self.screen, (*plane['color'], alpha),
                    (int(pos.x), int(pos.y)), 2
                )
            pygame.draw.circle(
                self.screen, plane['color'],
                (int(plane['pos'].x), int(plane['pos'].y)), 5
            )

    def draw_ui(self):
        if self.stats_alpha > 0:
            ui = pygame.Surface((190,100), pygame.SRCALPHA)
            ui.fill((0,0,0,int(self.stats_alpha*0.8)))
            stats = [
                f"Infected: {self.infected_count}",
                f"Deaths: {self.death_count}",
                f"Cured: {self.cured_count}",
                f"Coverage: {len(self.infected_pixels)/self.total_land*100:.1f}%"
            ]
            y=10
            font = pygame.font.SysFont('Arial',14)
            for line in stats:
                ui.blit(font.render(line,True,(255,255,255)), (10,y))
                y += 20
            self.screen.blit(ui, (self.w-200,10))
        if self.paused:
            txt = pygame.font.SysFont('Arial',40).render("PAUSED",True,(255,255,255))
            self.screen.blit(txt, (
                self.w//2-txt.get_width()//2,
                self.h//2-txt.get_height()//2
            ))

    def draw_back_button(self):
        if self.back_alpha > 0:
            font = pygame.font.SysFont('Arial',18)
            txt = font.render("← Back",True,(255,255,255))
            pad=8
            w,h = txt.get_width()+pad*2, txt.get_height()+pad*2
            surf = pygame.Surface((w,h), pygame.SRCALPHA)
            surf.fill((50,50,50,self.back_alpha))
            surf.blit(txt,(pad,pad))
            self.screen.blit(surf, (20,20))

    def draw_dialogue_box(self):
        pygame.draw.rect(self.screen,(30,30,30),self.dialogue_box,border_radius=10)
        pygame.draw.rect(self.screen,(100,100,100),self.dialogue_box,2,border_radius=10)
        font = pygame.font.SysFont('Arial',16)
        max_w = self.dialogue_box.width-30
        words = self.display_dialogue.split(' ')
        lines=[]; line=''
        for w in words:
            t=line+(' ' if line else '')+w
            if font.size(t)[0] <= max_w:
                line=t
            else:
                lines.append(line); line=w
        if line: lines.append(line)
        for i,l in enumerate(lines):
            ts = font.render(l,True,(220,220,220))
            x = self.dialogue_box.x + (self.dialogue_box.width-ts.get_width())//2
            y = self.dialogue_box.y + i*font.get_linesize()
            self.screen.blit(ts,(x,y))

    def draw_click_animations(self):
        for anim in self.button_click_animations:
            w,h = anim['rect'].width*2, anim['rect'].height*2
            surf = pygame.Surface((w,h), pygame.SRCALPHA)
            radius = anim['rect'].width * (1-anim['alpha']/255)
            pygame.draw.circle(surf,(255,255,255,anim['alpha']), (anim['rect'].width,anim['rect'].height), int(radius))
            self.screen.blit(
                surf,
                (anim['rect'].x - anim['rect'].width//2,
                 anim['rect'].y - anim['rect'].height//2)
            )

# ====================
# SUPPORT WINDOWS
# ====================
class HelpWindow:
    def __init__(self):
        self.window = Toplevel()
        self.window.title('Help')
        self.window.geometry('500x500')
        self.create_content()

    def create_content(self):
        scrollbar = Scrollbar(self.window)
        scrollbar.pack(side='right', fill='y')
        text_area = Text(self.window, wrap='word', yscrollcommand=scrollbar.set)
        text_area.insert('1.0', '''Rare Diseases Overview

Progeria (Hutchinson-Gilford Progeria Syndrome)
Cause: Genetic mutation in the LMNA gene
Symptoms: Rapid aging in children, hair loss, growth delay, joint stiffness
Treatment: No cure; experimental drugs like lonafarnib may help

Fibrodysplasia Ossificans Progressiva (FOP)
Cause: Mutation in the ACVR1 gene
Symptoms: Muscles, tendons, and ligaments turn into bone
Treatment: Avoid trauma; no effective treatment

Stiff Person Syndrome
Cause: Autoimmune condition with anti-GAD antibodies
Symptoms: Muscle stiffness, spasms, sensitivity to stimuli
Treatment: Muscle relaxants, IVIG, immunosuppressants

Harlequin Ichthyosis
Cause: Mutation in the ABCA12 gene
Symptoms: Thick, plate-like skin, facial deformities
Treatment: Intensive skin care, antibiotics, retinoids''')
        text_area.config(state='disabled')
        text_area.pack(expand=True, fill='both')
        scrollbar.config(command=text_area.yview)

class SettingsWindow:
    def __init__(self):
        self.window = Toplevel()
        self.window.title('Settings')
        self.window.geometry('300x200')
        Label(self.window, text='Game Settings', font=('Arial', 14)).pack(pady=20)

# ==============
# MAIN EXECUTION
# ==============
if __name__ == "__main__":
    menu = MainMenu()
    menu.run()