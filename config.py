from tkinter import *
from tkinter import ttk, filedialog
from random import randrange 
from gen_map import gen_map

# NOTE: this only takes care of the configuration
# when everything is chosen, another window will be created which will take care of the game itself

# choose map/ generate one
# 20 lines of 30 tiles

# choose player config + their respective files
# 2-6 players
# they choose their initial pos. and their .rbt file
# ^ this means i need to draw the map at this stage and let the players choose their position here
# (optional: their color, their name)
# initial energy: 500-3000
# visibility radius: 2-6 tiles, 4 by default


class Player:
    def __init__(self, name, color):
        self.name = name
        self.color = color
        
        self.no_position = "choose position"
        self.position = self.no_position

        self.no_path = "choose path"
        self.path = self.no_path

class Model:
    def __init__(self):
        self.map_path = None
        self.map_width = 30
        self.map_height = 20

        self.player_count = 0 # 2-6
        self.initial_energy = 500 # 500-3000
        self.visibility_radius = 4 # 2-6

        self.available_colors = ["red", "orange", "green", "blue", "yellow", "purple"]
        self.used_colors = []
        self.players = []


class MapSection:
    def __init__(self, parent):
        self.parent = parent

        self.label_frame = ttk.Labelframe(self.parent.frame, text="Map selection")
        self.label_frame.grid(column=0, row=0, sticky="nsew")
        #self.label_frame.rowconfigure(0, weight=1)
        self.label_frame.columnconfigure(0, weight=1)

        self.frame = ttk.Frame(self.label_frame, padding=5)
        self.frame.grid(column=0, row=0)
        self.frame.columnconfigure(0, weight=1)
        
        self.label_var = StringVar()
        self.label = ttk.Label(self.frame, textvariable=self.label_var)
        self.label.grid(column=0, row=0)

        self.pixel_size = None
        self.c_width = self.c_height = None
        self.canvas = None

        self.choose_button = ttk.Button(self.frame, text="Choose map file", command=lambda: self.handle_map("choose"))
        self.choose_button.grid(column=0, row=2, sticky="nsew")
        self.gen_button = ttk.Button(self.frame, text="Generate random map", command=lambda: self.handle_map("generate"))
        self.gen_button.grid(column=0, row=3, sticky="nsew")

    def init_map(self, width, height):
        self.pixel_size = 15
        self.c_width, self.c_height = width * self.pixel_size, height * self.pixel_size
        self.canvas = Canvas(self.frame, width=self.c_width, height=self.c_height, background="#ffffff")
        self.canvas.grid(column=0, row=1)
        self.c_text_id = self.canvas.create_text(self.c_width/2, self.c_height/2, text="no map chosen yet...", fill="#000000")

    def handle_map(self, command):
        if self.parent.controller:
            raw = self.parent.controller.handle_map(command)

            if raw:
                self.canvas.delete("tile")
                for abs_y in range(len(raw)):
                    for abs_x in range(len(raw[abs_y])):
                        rel_y = abs_y * self.pixel_size
                        rel_x = abs_x * self.pixel_size
                        self.canvas.create_rectangle(rel_x, rel_y, 
                                                     rel_x+self.pixel_size, rel_y+self.pixel_size, 
                                                     fill="white" if raw[abs_y][abs_x] == ' ' else "black", 
                                                     outline="black", tag=("tile", str((abs_x, abs_y))))

    def update_player_position(self, player, btn_var):
        def handle_click(e):
            id_ = self.canvas.find_closest(e.x, e.y)[0]
            if self.canvas.itemcget(id_, "fill") == "white":
                if player.position != player.no_position:
                    pos = eval(player.position)
                    x, y = (i * self.pixel_size for i in pos)
                    id_old = self.canvas.find_closest(x, y)
                    self.canvas.itemconfigure(id_old, fill="white")
                self.canvas.itemconfigure(id_, fill=player.color)
                pos_str = self.canvas.gettags(id_)[1]
                btn_var.set(pos_str)
                player.position = pos_str
                self.canvas.unbind("<1>")
                self.parent.controller.check_validity()

        self.canvas.bind("<1>", handle_click)

    def erase_player(self, player):
        if player.position != player.no_position:
            pos = eval(player.position)
            x, y = (i * self.pixel_size for i in pos)
            id_ = self.canvas.find_closest(x, y)
            self.canvas.itemconfigure(id_, fill="white")


class PlayersSection:
    def __init__(self, parent):
        self.parent = parent

        self.frame = ttk.Frame(self.parent.frame)
        self.frame.grid(column=2, row=0, sticky="nsew")
        self.frame.columnconfigure(0, weight=1)

        ttk.Label(self.frame, text="Player count").grid(column=0, row=0)
        self.player_count_scale = Scale(self.frame, 
                                        orient=HORIZONTAL, 
                                        length=200, 
                                        from_=2, 
                                        to=6,
                                        command=self.update_player_count,
                                        )
        self.player_count_scale.grid(column=0, row=1, sticky="nsew")

        ttk.Label(self.frame, text="Initial energy").grid(column=0, row=2)
        self.initial_energy_scale = Scale(self.frame, 
                                          orient=HORIZONTAL, 
                                          length=200, 
                                          from_=500, 
                                          to=3000,
                                          tickinterval=500,
                                          command=self.update_initial_energy
                                          )
        self.initial_energy_scale.grid(column=0, row=3, sticky="nsew")
        
        ttk.Label(self.frame, text="Visibility radius").grid(column=0, row=4)
        self.visibility_radius_scale = Scale(self.frame, 
                                             orient=HORIZONTAL, 
                                             length=200, 
                                             from_=2, 
                                             to=6,
                                             command=self.update_visibility_radius
                                             )
        self.visibility_radius_scale.grid(column=0, row=5, sticky="nsew")

        self.players_frame = ttk.Frame(self.frame, padding=10)
        self.players_frame.grid(column=0, row=6, sticky="nsew")
        self.players_frame.columnconfigure(0, weight=1)

    def set_defaults(self):
        if self.parent.controller:
            self.initial_energy_scale.set(self.parent.controller.model.initial_energy)
            self.visibility_radius_scale.set(self.parent.controller.model.visibility_radius)

    def update_initial_energy(self, new):
        if self.parent.controller:
            self.parent.controller.update_initial_energy(new)
            
    def update_visibility_radius(self, new):
        if self.parent.controller:
            self.parent.controller.update_visibility_radius(int(new))

    def update_player_count(self, new_count):
        if self.parent.controller:
            self.parent.controller.update_player_count(new_count)

    def add_filedialog(self, frame, player, column, row):
        if self.parent.controller:
            self.parent.controller.add_filedialog(frame, player, column, row)

    def update_position(self, player, btn_var):
        self.parent.map.update_player_position(player, btn_var)
        
    def add_map_positioner(self, frame, player, column, row):
        btn_var = StringVar()
        btn_var.set(player.no_position)
        button = ttk.Button(frame, textvariable=btn_var, command=lambda: self.update_position(player, btn_var))
        button.grid(column=column, row=row)

    def update_players_ui(self, players):
        for child in self.players_frame.winfo_children():
            child.destroy()

        for i in range(len(players)):
            player = players[i]
            p_frame = ttk.Frame(self.players_frame)
            p_frame.grid(column=0, row=7+i, sticky="nsew")

            Canvas(p_frame, width=20, height=20, background=player.color).grid(column=0, row=0)
            l_frame = ttk.Frame(p_frame, padding=10)
            l_frame.grid(column=1, row=0)
            ttk.Label(l_frame, text=player.name).grid(column=0, row=0)
            self.add_filedialog(p_frame, player, column=2, row=0)
            self.add_map_positioner(p_frame, player, column=3, row=0)
        self.parent.controller.check_validity()

class View:
    def __init__(self, title):
        self.root = Tk()
        self.root.title(title)
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.done)

        self.root.rowconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=1)
        
        self.frame = ttk.Frame(self.root, padding=5)
        self.frame.grid(column=0, row=0, sticky="nsew")
        self.frame.rowconfigure(0, weight=1)
        self.frame.columnconfigure(0, weight=1)
        self.frame.columnconfigure(2, weight=10)

        self.map = MapSection(self)

        self.sep = ttk.Separator(self.frame, orient=VERTICAL)
        self.sep.grid(column=1, row=0)

        self.players = PlayersSection(self)

        self.quit_button = ttk.Button(self.frame, text="Continue", command=self.done)
        self.quit_button.state(['disabled'])
        self.quit_button.grid(column=0, row=1, columnspan=3)

        self.controller = None 

    def done(self):
        if self.controller:
            self.controller.done()

class Controller:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.view.controller = self
        self.view.map.init_map(self.model.map_width, self.model.map_height)
        self.view.players.set_defaults()
        self.update_player_count(2)
        self.view.root.mainloop()

    def check_validity(self):
        valid = True
        for player in self.model.players:
            if player.position == player.no_position or player.path == player.no_path:
                valid = False
        self.view.quit_button.state([f"{valid * '!'}disabled"])
        return valid

    def done(self):
        if self.check_validity():
            self.view.root.destroy()

    def handle_map(self, command):
        # TODO: finish the map generation script!!!
        raw = None

        # FIXME: here, we reset the position of each player (because we changed the map)
        # HOWEVER, we need to reset the position shown on each player's position selector button
        # so change each StringVar attached to them, and idk how

        # to be completely honest this whole thing sucks
        # i may be using a MVC model to develop this app,
        # but it's probably THE WORST implementation of the MVC model there exists...
        # i should technically rewrite this whole thing.
        # will think about it...
        for player in self.model.players:
            player.position = player.no_position
        
        if command == "generate":
            raw, path = gen_map(self.model.map_width, self.model.map_height)
            self.model.map_path = path
        elif command == "choose":
            filename = filedialog.askopenfilename(defaultextension='.map',
                                                  filetypes=[("Map Files", "*.map"), ("All Files", "*")],
                                                  title=f"Choose map:")
            if filename:
                self.model.map_path = filename
                with open(filename, 'r') as f:
                    raw = [list(line)[:-1] for line in f.readlines()]
        self.check_validity()
        return raw

    def update_player_count(self, new_count):
        new_count = int(new_count)
        if new_count < self.model.player_count:
            while new_count < self.model.player_count:
                player = self.model.players.pop()
                self.view.map.erase_player(player)
                color = player.color
                self.model.used_colors.remove(color)
                self.model.available_colors.append(color)
                self.model.player_count -= 1
        else:
            while self.model.player_count < new_count:
                self.model.player_count += 1
                color = self.model.available_colors.pop(randrange(len(self.model.available_colors)))
                self.model.used_colors.append(color)
                self.model.players.append(Player(f"Player {self.model.player_count}", color))
        self.view.players.update_players_ui(self.model.players)

    def add_filedialog(self, frame, player, column, row):
        def update_path(player, btn_var):
            filename = filedialog.askopenfilename(defaultextension='.rbt',
                                    filetypes=[("Robot Files", "*.rbt"), ("All Files", "*")],
                                    title=f"Choose {player.name} script:")
            if filename:
                btn_var.set(filename)
                player.path = filename
                self.check_validity()

        btn_var = StringVar()
        btn_var.set(player.no_path)
        ttk.Button(frame, textvariable=btn_var, command=lambda: update_path(player, btn_var)).grid(column=column, row=row)

    def update_initial_energy(self, new):
        self.model.initial_energy = new

    def update_visibility_radius(self, new):
        self.model.visibility_radius = new

def configure(save=False):
    model = Model()
    view = View(title="Configuration")
    controller = Controller(model, view)

    if save:
        import pickle
        
        with open("model.pickle", "wb") as f:
            pickle.dump(model, f)

    return model
