# this holds the rest of the gameplay

from config import *
from tkinter import *
from tkinter import ttk, filedialog
from random import randrange, choice
from math import sqrt, dist

from gen_map import print_grid

import config
c_model = config.configure()

# NOTE: for testing
#import pickle
#c_model = None
#with open("model.pickle", "rb") as f:
#    c_model = pickle.load(f)
#
#def obj_attrs(obj):
#    for attr in obj.__static_attributes__:
#        print(f"{attr}:", eval(f"c_model.{attr}"))
#obj_attrs(c_model)
############################

def sign(x):
    if x == 0:
        return 0
    return 1 if x > 0 else -1

class Robot:
    view = None
    model = None
    mines = []
    
    def __init__(self, player, initial_energy, visibility_radius, model):
        self.model = model

        self.name = player.name
        self.color = player.color

        # r for robot, i for invisible
        self.state = 'r'
        
        self.x, self.y = eval(player.position)
        self.model.map[self.y][self.x] = self.state

        self.path = player.path
        self.emergency_protocol, self.script = self.load_script(self.path)
        self.length = len(self.script)
        self.line = 0

        self.energy = initial_energy

        self.mines = []

    def load_script(self, path):
        with open(path, 'r') as f:
            raw = [line[:-1] for line in f.readlines()]
        return raw[0], raw[1:]
    
    def execute_step(self):
        line = self.script[self.line].split(' ')
        
        if line[0] in "AL MI IN PS FT TH TV":
            eval(f"self.{line[0]}()")
        elif line[0] == "DD":
            self.DD(line[1])
        elif line[0] == "TT":
            self.TT(line[1], line[2])

        self.line = (self.line + 1) % self.length

    def display(self):
        v = Robot.view
        uid = str((self.x, self.y))
        if self.state == 'i': # are we invisible?
            v.canvas.itemconfigure(uid, outline=self.color, width=3)
            v.canvas.tag_raise(uid, "tile")
        else:
            v.canvas.itemconfigure(uid, fill=self.color, width=1)
        v.canvas.addtag_withtag("robot", uid)

    
    def update_pos(self, nx, ny):
        self.model.map[self.y][self.x] = ' '
        self.model.map[ny][nx] = self.state

        self.x = nx
        self.y = ny

    def check_energy(self):
        # TODO: check energy levels before any action
        # if there's not enough energy, skip it
        # if energy levels reach 0, 
        # or if there's not enough energy for ANY action in the script
        # then it's over
        pass

    def check_mine(self, x, y):
        ITS_THERE = self.model.map[y][x] == 'm'
        mine = (x, y)
        if ITS_THERE:
            if (mine in self.mines):
                self.mines.remove(mine)
            else:
                for rbt in self.model.robots:
                    if mine in rbt.mines:
                        rbt.mines.remove(mine)

                self.script[self.line] = self.emergency_protocol
                self.energy -= 200

            Robot.mines.remove(mine)

        return ITS_THERE

    def is_free(self, x, y):
        return Robot.model.map[y][x] == ' '

    def DD(self, direction, energy=5):
        self.energy -= energy
        match direction:
            case 'H':
                nx, ny = (self.x, self.y-1)
            case 'B':
                nx, ny = (self.x, self.y+1)
            case 'G':
                nx, ny = (self.x-1, self.y)
            case 'D':
                nx, ny = (self.x+1, self.y)

        if self.is_free(nx, ny) or self.check_mine(nx, ny):
            self.update_pos(nx, ny)

    def AL(self):
        # i guess it chooses a direction at random?
        direction = choice("HBGD")
        self.DD(direction, energy=1)

    def MI(self):
        self.energy -= 10
        nx, ny = choice([(self.x+1, self.y),
                         (self.x-1, self.y),
                         (self.x, self.y+1),
                         (self.x, self.y-1)])

        if self.is_free(nx, ny):
            Robot.model.map[ny][nx] = 'm'
            self.mines.append((nx, ny))
            Robot.mines.append((nx, ny))

    def IN(self):
        self.energy -= 20
        self.state = 'i'
    
    def distance(self, other):
        return dist((self.x, self.y), (other.x, other.y))

    def PS(self, mode="PS"):
        # PS = follow closest
        # FT = run bro
        self.energy -= 4
        others = Robot.model.robots.copy()
        others.remove(self)

        closest = others[0]
        for rbt in others[1:]:
            if rbt.state != 'i' and (self.distance(rbt) < self.distance(closest)):
                closest = rbt
        
        if closest.state == 'i':
            return
        
        direction = (1 if mode == "PS" else -1)
        nx = self.x + direction * sign(closest.x - self.x)
        ny = self.y + direction * sign(closest.y - self.y)

        if self.is_free(nx, ny) or self.check_mine(nx, ny):
            self.update_pos(nx, ny)

    def FT(self):
        self.PS(mode="FT")

    def TT(self, if_close, if_far):
        self.energy -= 4
        others = Robot.model.robots.copy()
        others.remove(self)

        closest = others[0]
        for rbt in others[1:]:
            if rbt.state != 'i' and self.distance(rbt) < self.distance(closest):
                closest = rbt

        if closest.state == 'i':
            return

        if self.distance(closest) <= self.model.visibility_radius:
            eval(f"self.{if_close}()")
        else:
            eval(f"self.{if_far}()")

    def TV(self, mode="TV"):
        # TV: vertical shot
        # TH: horizontal shot
        self.energy -= 3

        m = self.model
        direction = choice([-1, 1])
        
        x, y = self.x, self.y
        while m.map[y][x] == ' ':
            if mode == "TV":
                y += direction
            else:
                x += direction

        if m.map[y][x] in "ri":
            for rbt in m.robots:
                if rbt.x == x and rbt.y == y:
                    rbt.energy -= 20
                    break

        elif m.map[y][x] == 'm':
            mine = (x, y)
            if mine not in self.mines:
                m.map[y][x] = ' '

                for rbt in m.robots:
                    if mine in rbt.mines:
                        rbt.remove(mine)
                Robot.mines.remove(mine)

    def TH(self):
        self.TV(mode="TH")



class Model:
    def __init__(self, config_model):
        cm = config_model
        self.map_path = cm.map_path
        self.map_width = int(cm.map_width)
        self.map_height = int(cm.map_height)
        self.map = self.load_map()

        self.player_count = int(cm.player_count)
        self.initial_energy = int(cm.initial_energy)
        self.visibility_radius = int(cm.visibility_radius)

        self.robots = [Robot(player, self.initial_energy, self.visibility_radius, self) for player in cm.players]

    def load_map(self):
        with open(self.map_path, 'r') as f:
            raw = f.readlines()

        return [list(line[:-1]) for line in raw]


class View:
    def __init__(self, title):
        self.root = Tk()
        self.root.title(title)
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.done)

        self.frame = ttk.Frame(self.root, padding=5)
        self.frame.grid(column=0, row=0, sticky="nsew")

        self.pixel_size = 25
        self.canvas = None

        # TODO: will hold player names, colors and whatever
        # a pointer to the current player playing
        self.info_frame = ttk.Frame(self.root, padding=5)
        self.info_frame.grid(column=0, row=1)

        # TODO: holds the current line of the current player's script
        # + some context lines before & after
        self.script_frame = ttk.Frame(self.root, padding=5)
        self.script_frame.grid(column=1, row=1)

        self.playpause_btn_var = StringVar()
        self.playpause_btn_var.set("Play")
        self.playpause_btn = ttk.Button(self.frame, textvariable=self.playpause_btn_var, command=self.game_playpause)
        self.playpause_btn.grid(column=0, row=2, columnspan=2)

        self.controller = None
    
    def init_canvas(self, map_, width, height):
        self.canvas = Canvas(self.frame, width=width * self.pixel_size, height=height * self.pixel_size)
        self.canvas.grid(column=0, row=0, rowspan=2)

        for abs_y in range(len(map_)):
            for abs_x in range(len(map_[abs_y])):
                rel_y = abs_y * self.pixel_size
                rel_x = abs_x * self.pixel_size
                self.canvas.create_rectangle(rel_x, rel_y, 
                                             rel_x+self.pixel_size, rel_y+self.pixel_size, 
                                             fill="white" if map_[abs_y][abs_x] == ' ' else "black", 
                                             outline="black", tag=("tile", str((abs_x, abs_y)), "testtag"))

    def game_playpause(self):
        self.controller.game_playpause()
        self.playpause_btn_var.set("Pause" * self.controller.running or "Play")

    def done(self):
        self.root.destroy()

class Controller:
    def __init__(self, model, view):
        self.running = False
        self.running_time = 0

        # in ms
        self.running_delta = 500
        self.frame_delta = 1

        self.current_player = 0

        Robot.model = model
        Robot.view = view

        self.model = model

        self.view = view
        self.view.controller = self
        
        self.view.init_canvas(self.model.map, self.model.map_width, self.model.map_height)
        self.display_step()
        self.view.root.mainloop()


    def game_playpause(self):
        self.running = not self.running

        if self.running:
            self.game_step()

    def display_step(self):
        v = self.view
        
        # clear robot tiles (to get rid of ghost robots)
        robot_tiles = v.canvas.find_withtag("robot")
        for uid in robot_tiles:
            v.canvas.itemconfigure(uid, fill="white", outline="black", width=1)
            v.canvas.dtag(uid, "robot")

        # clear ghost mines
        mine_tiles = v.canvas.find_withtag("mine")
        for uid in mine_tiles:
            v.canvas.itemconfigure(uid, outline="black", dash=(1, 1), width=1)
            v.canvas.dtag(uid, "mine")

        # display robots...
        for rbt in self.model.robots:
            rbt.display()
            
            # ...and mines
            for mine in rbt.mines:
                uid = str(mine)
                v.canvas.itemconfigure(uid, outline="red", dash=(4,), width=2)
                v.canvas.tag_raise(uid, "tile")
                v.canvas.addtag_withtag("mine", uid)

        self.running_time += self.frame_delta
        v.root.after(self.frame_delta, self.display_step)

    def game_step(self):
        v = self.view
        if not self.running:
            return

        self.model.robots[self.current_player].execute_step()

        self.current_player = (self.current_player + 1) % self.model.player_count
        v.root.after(self.running_delta, self.game_step)

model = Model(c_model)
view = View("Game")
controller = Controller(model, view)
