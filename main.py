# this holds the rest of the gameplay

from config import *
from tkinter import *
from tkinter import ttk, filedialog
from random import randrange 

#c_model = config.configure()

# NOTE: remove after testing.
import pickle
c_model = None
with open("model.pickle", "rb") as f:
    c_model = pickle.load(f)

def obj_attrs(obj):
    for attr in obj.__static_attributes__:
        print(f"{attr}:", eval(f"c_model.{attr}"))
obj_attrs(c_model)
############################

class Robot:
    def __init__(self, player, initial_energy, visibility_radius):
        self.name = player.name
        self.color = player.color
        
        self.position = eval(player.position.get())

        self.path = player.path_var.get()
        self.script = self.load_script(self.path)

        self.energy = initial_energy
        self.visibility_radius = visibility_radius

    def load_script(self, path):
        with open(path, 'r') as f:
            raw = [line[:-1] for line in f.readlines()]
        return raw

class Model:
    def __init__(self, config_model):
        cm = config_model
        self.map_path = cm.map_path
        self.map_width = cm.map_width
        self.map_height = cm.map_height
        self.map = self.load_map()

        self.player_count = cm.player_count
        self.initial_energy = cm.initial_energy
        self.visibility_radius = cm.visibility_radius

        self.robots = []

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

        self.pixel_size = 30
        self.canvas = None

        # TODO: will hold player names, colors and whatever
        # a pointer to the current player playing
        self.info_frame = ttk.Frame(self.root, padding=5)
        self.info_frame.grid(column=0, row=1)

        # TODO: holds the current line of the current player's script
        # + some context lines before & after
        self.script_frame = ttk.Frame(self.root, padding=5)
        self.script_frame.grid(column=1, row=1)

        self.playpause_btn = ttk.Button(self.frame, text="Play/Pause", command=self.playpause)
        self.playpause_btn.grid(column=0, row=2, columnspan=2)

        self.controller = None
    
    def init_canvas(self, width, height):
        self.canvas = Canvas(self.frame, width=width * self.pixel_size, height=height * self.pixel_size)
        self.canvas.grid(column=0, row=0, rowspan=2)

    def playpause(self):
        pass

    def done(self):
        self.root.destroy()

class Controller:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.view.controller = self
        self.view.init_canvas(self.model.map_width, self.model.map_height)
        self.view.root.mainloop()

model = Model(c_model)
view = View("Game")
controller = Controller(model, view)
