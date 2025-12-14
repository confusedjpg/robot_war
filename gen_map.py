# TODO: Perlin noise?

import os, datetime
from random import randrange, choice

def clamp(x, mi, ma):
    return min(max(mi, x), ma)

def print_grid(grid):
    for line in grid:
        print(''.join(line))

def empty_grid(width, height):
    MAP = [list('#' * width) for _ in range(2)]
    
    for y in range(1, height-1):
        line = list(f"#{' ' * (width-2)}#")
        MAP.insert(y, line)

    return MAP


# rules:
# - max 20% walls (excluding border)
# - no indirect neighbours: #   or  #
#                            #     #
# - fairly compact clumps (my rule, idk how i could formally check this)
def check_grid(grid, info=True):
    no = ("#  #", " ## ")
    width, height = len(grid[0]), len(grid)
    border_length = width*2 + height*2
    max_walls = int(width * height * 0.2) + border_length

    count_walls = 0
    for line in grid:
        count_walls += line.count('#')
    if info:
        print(f"Total wall count: {count_walls}/{max_walls}.")
    if count_walls > max_walls:
        if info:
            print("Too many walls.")
        return False

    x = y = 0
    while (y < height-1):
        pattern = grid[y][x] + grid[y][x+1] + grid[y+1][x] + grid[y+1][x+1]
        if pattern in no:
            if info:
                print(f"Indirect neighbours at {(x, y)}!")
            return False

        x += 2

        if x >= width-1:
            x = 0
            y += 1

    if info:
        print("Valid grid.")
    return True

def valid_proportion(width, height, sample=10_000):
    valid_count = 0
    for _ in range(sample):
        grid = fill_grid(width, height)
        result = check_grid(grid, info=False)
        valid_count += result
    print(f"{round(valid_count/sample * 100, 2)}% of generated maps are valid. ({valid_count}/{sample})")

def fill_grid(width, height):
    grid = empty_grid(width, height)
    max_walls = int(width * height * 0.2) # 20% is imposed by the project's instructions
    filled_walls = 0

    # if the next chosen tile is a diagonal neighbour of the current one
    # i provide the current tile as the 3rd element so that we fulfill the rule of no diagonal neighbours
    # otherwise, the 3rd element is None
    current_tiles = [(width//2, height//2, None)]

    while filled_walls <= max_walls:
        next_tiles = []
        for x, y, old in current_tiles:
            if old:
                ox, oy = old
                dx, dy = x - ox, y - oy
                x_, y_ = choice([(ox+dx, oy), (ox, oy+dy)])
                old = None
            else:
                x_, y_ = x+randrange(-1, 2), y+randrange(-1, 2)
                if x_ != x and y_ != y:
                    old = (x, y)

            x_ = clamp(x_, 1, width-1)
            y_ = clamp(y_, 1, height-1)

            filled_walls += (grid[y_][x_] != '#')
            grid[y_][x_] = '#'
            next_tiles.append((x_, y_, old))
        current_tiles = next_tiles

    return grid

def import_grid(path):
    with open(path, 'r') as f:
        grid = [list(line[:-1]) for line in f.readlines()]

    return grid

def save_grid(grid, path=None):
    if not path:
        d = datetime.datetime.now()
        path = f"{d.year}{d.month}{d.day}{d.hour}{d.minute}{d.second}.map"
    path = os.path.abspath(path)

    with open(path, 'w') as f:
        for line in grid:
            f.write(''.join(line) + '\n')

    return path

def gen_map(width, height):
    grid = fill_grid(width, height)
    path = save_grid(grid)

    return grid, path
