from p5 import *
import random

screen_width = 800
screen_height = 640
left_board = []
right_board = []
l_b_edges = []
r_b_edges = []
board = [left_board, right_board]
players = []
# Where the dots should appear relative to the dice size
dot_cords = {
    #  [multiply x by, mulitply y by, radius]
    0: [],
    1: [1/2, 1/2, 1/3],
    2: [1/3, 1/3, 1/4,
        2/3, 2/3, 1/4],
    3: [1/4, 1/4, 1/5,
        2/4, 2/4, 1/5,
        3/4, 3/4, 1/5],
    4: [1/3, 1/3, 1/5,
        1/3, 2/3, 1/5,
        2/3, 1/3, 1/5,
        2/3, 2/3, 1/5],
    5: [1/4, 1/4, 1/5,
        1/4, 3/4, 1/5,
        2/4, 2/4, 1/5,
        3/4, 1/4, 1/5,
        3/4, 3/4, 1/5],
    6: [1/4, 1/4, 1/5,
        1/4, 3/4, 1/5,
        2/4, 1/4, 1/5,
        2/4, 3/4, 1/5,
        3/4, 1/4, 1/5,
        3/4, 3/4, 1/5],
}
dots = []
options = []
projections = []
# Only one indicator, so it is just overwritten
turn_indicator = ''
# Moves are explained in the rules
# The names are from my original draft, subject to change
text_reqs = ["Survey", 1, "Void", 2, "Expand", 3, "Recharge", "Reset and Flip"]

def create_board(cStart, cEnd, side):
    square_size = 40
    for i in range(3, 9):
        row = square_size*i+60
        for j in range (cStart, cEnd):
            column = square_size*j+40
            # There is probably a way to shortcut the if/else but this should work for now
            if side == "left":
                left_board.append(GridSquare(column, row, square_size, side))
            elif side == "right":
                right_board.append(GridSquare(column, row, square_size, side))
    y_low = square_size*3+60
    y_high = square_size*9+60
    x_low = square_size*cStart+40
    x_high = square_size*cEnd+40
    if side == "left":
        l_b_edges.extend([x_low, x_high, y_low, y_high])
    elif side == "right":
        r_b_edges.extend([x_low, x_high, y_low, y_high])


def create_players(player_board, color, side):
    start = random.choice(player_board)
    x, y, s = center_cords_in_grid(start.x, start.y, start.s)
    players.append(DicePlayer(x, y, s, color, start, side))


def center_cords_in_grid(sq_x, sq_y, sq_s):
    s_length = sq_s/10 * 6
    x_cord = sq_x + (sq_s/2 - s_length/2)
    y_cord = sq_y + (sq_s/2 - s_length/2) 
    return x_cord, y_cord, s_length


def create_options_and_indicator(text_reqs):
    # Centers on the screen
    x = screen_width/2 - (120*4+20*4+60)/2
    for i in range(0, len(text_reqs), 2):
        options.append(MoveOptions(x, 80, 120, 60, text_reqs[i], text_reqs[i+1]))
        x += 140
    return TurnIndicator(x, 80, 60)


def update_dice_location(x, y, s, square, num, side):
    # Updates all the dice information
    x1, y1, s1 = center_cords_in_grid(x, y, s)
    active = next((dice for dice in players if dice.color == turn_indicator.color), None)
    i = players.index(active)
    players[i].x = x1
    players[i].y = y1
    players[i].s = s1
    players[i].square = square
    players[i].num = num
    # Update side in case of recharge
    players[i].side = side

    # Sets the grids with projected tiles to tiled
    for projection in projections:
        if projection.type == "tile":
            # Tiles can only be created on the same board as the square that was moved to
            # Recharge doesn't create tiles
            if square in left_board:
                j = left_board.index(projection.square)
                left_board[j].color = turn_indicator.color
                left_board[j].tiled = True
            elif square in right_board:
                j = right_board.index(projection.square)
                right_board[j].color = turn_indicator.color
                right_board[j].tiled = True

    # Updates all variables to next turn values
    projections.clear()
    if active.color == "salmon":
        turn_indicator.color = "green"
    elif active.color == "green":
        turn_indicator.color = "salmon"
    set_option_colors()

# This is its own function because it is also for the initial option colors
def set_option_colors():
    for option in options:
        active = next((dice for dice in players if dice.color == turn_indicator.color), None)
        if isinstance(option.cost, (int, float)):
            if active.num + option.cost > 6:
                option.color = "darkslategray"
            elif option.action == "Expand":
                if active.square.tiled and (active.color == active.square.color):
                    option.color = "blue"
                else:
                    option.color = "darkslategray"        
            else:
                option.color = "blue"
        else:
            option.color = "blue"


# Used for options and grid, but there are no hitboxes on their own
class Hitbox:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    def checkmousepressed(self):
        is_x_inside = self.x < mouse_x < self.x + self.w
        is_y_inside = self.y < mouse_y < self.y + self.h
        if is_x_inside and is_y_inside:
            self.clicked()


class GridSquare(Hitbox):
    def __init__(self, x, y, s, side):
        # hitbox uses w and h so the squares will have those stored a the same as s
        super().__init__(x, y, s, s)
        self.s = s
        self.color = "white"
        self.tiled = False
        self.side = side

    def checkmousepressed(self):
        super().checkmousepressed()

    # could add something that if no values hit, it displays a temporary message saying you can't move there
    def clicked(self):
        for projection in projections:
            if self.x < projection.x < self.x+self.s and self.y < projection.y < self.y+self.s:
                # This is a global function because I wasn't sure how else to update the dice from within the gridSquare
                update_dice_location(self.x, self.y, self.s, self, projection.num, self.side) 

    def render(self):
        fill(self.color)
        stroke("black")
        stroke_weight(5)
        square(self.x, self.y, self.s)


class MoveOptions(Hitbox):
    def __init__(self, x, y, w, h, action, cost):
        super().__init__(x, y, w, h)
        self.action = action
        self.cost = cost
        self.color = "blue"

    def render(self):
        fill(self.color)
        stroke_weight(4)
        stroke("black")
        text_align("CENTER")
        text_size(15)
        rect(self.x, self.y, self.w, self.h)
        no_stroke()
        fill("white")
        text(self.action, self.x+self.w/2, self.y+self.h/3)
        text(str(self.cost), self.x+self.w/2, self.y+self.h*2/3)

    def checkmousepressed(self):
        super().checkmousepressed()

    def clicked(self):
        # Probably not the most efficient way to filter but it works for now
        # Worth keeping in mind that this could amount to lag if mulitple functions have to iterate through whole lists
        nothing_active = True
        for option in options:
            if option.color == "gray":
                nothing_active = False
        if nothing_active and self.color != "darkslategray":
            self.color = "gray"
            self.create_projections()
        elif self.color == "gray":
            self.color = "blue"
            projections.clear()

    def create_projections(self):
        # Active player matches turn indicator color
        active = next((dice for dice in players if dice.color == turn_indicator.color), None)
        other = next((dice for dice in players if dice.color != turn_indicator.color), None)
        color = "light" + active.color
        if self.action == "Survey" or self.action == "Void":
            sq_x = active.square.x
            sq_y = active.square.y
            sq_s = active.square.s       
            self.create_orthagonal_projections(sq_x, sq_y, sq_s, color, self.cost, active.side, active.num, other)
            if self.action == "Survey":
                self.create_diagonal_projections(sq_x, sq_y, sq_s, color, self.cost, active.side, active.num, other)
            if self.action == "Void":
                self.create_tile_projection(sq_x, sq_y, sq_s, color, active.square)
        elif self.action == "Recharge":
            if active.side == "left":
                i = left_board.index(active.square)
                target = right_board[i]
            elif active.side == "right":
                i = right_board.index(active.square)
                target = left_board[i]
            sq_x = target.x
            sq_y = target.y
            sq_s = target.s
            self.create_recharge_projection(sq_x, sq_y, sq_s, color, self.cost)
        elif self.action == "Expand":
            sq_x = active.square.x
            sq_y = active.square.y
            sq_s = active.square.s 
            self.create_orthagonal_tile_projections(sq_x, sq_y, sq_s, color, active.side)
            
            
    # Dice projections is seperate to make it easier to loop. Also used for diagonals
    def create_orthagonal_projections(self, x, y, s, color, cost, side, num, opposing_dice):
        # Created in clockwise order starting from top to make it easier to debug
        self.create_dice_projections(x, y-s, s, color, cost, side, num, opposing_dice)
        self.create_dice_projections(x+s, y, s, color, cost, side, num, opposing_dice)
        self.create_dice_projections(x, y+s, s, color, cost, side, num, opposing_dice)
        self.create_dice_projections(x-s, y, s, color, cost, side, num, opposing_dice)
    
    def create_diagonal_projections(self, x, y, s, color, cost, side, num, opposing_dice):
            # Created in clockwise order starting from topright to make it easier to debug
            self.create_dice_projections(x+s, y-s, s, color, cost, side, num, opposing_dice)
            self.create_dice_projections(x+s, y+s, s, color, cost, side, num, opposing_dice)
            self.create_dice_projections(x-s, y+s, s, color, cost, side, num, opposing_dice)
            self.create_dice_projections(x-s, y-s, s, color, cost, side, num, opposing_dice)

    def create_dice_projections(self, x, y, s, color, cost, side, num, opposing_dice):
        x1, y1, s1 = center_cords_in_grid(x, y, s)
        square = self.find_grid_square_from_cords(x, y, side)
        if self.check_valid_move(x1, y1, side, square, color, opposing_dice):
            projections.append(Projections(x1, y1, s1, color, cost, num, 'dice', ''))

    def find_grid_square_from_cords(self, x, y, side):
        possible_sq = []
        if side == "left":
            for sq in left_board:
                if sq.x == x:
                    possible_sq.append(sq)
        elif side == "right":
            for sq in right_board:
                if sq.x == x:
                    possible_sq.append(sq)
        for squa in possible_sq:
            if squa.y == y:
                return squa

    def create_orthagonal_tile_projections(self, x, y, s, color, side):
        sq1 = self.find_grid_square_from_cords(x+s, y, side)
        self.create_tile_projection(x+s, y, s, color, sq1)
        sq2 = self.find_grid_square_from_cords(x-s, y, side)
        self.create_tile_projection(x-s, y, s, color, sq2)
        sq3 = self.find_grid_square_from_cords(x, y+s, side)
        self.create_tile_projection(x, y+s, s, color, sq3)
        sq4 = self.find_grid_square_from_cords(x, y-s, side)
        self.create_tile_projection(x, y-s, s, color, sq4)

    # I feel like it will probably be useful in the future to have this as a function even if it is only one line
    def create_tile_projection(self, x, y, s, color, square):
        projections.append(Projections(x, y, s, color, '', '', 'tile', square))

    def create_recharge_projection(self, x, y, s, color, cost):
        x1, y1, s1 = center_cords_in_grid(x, y, s)
        projections.append(Projections(x1, y1, s1, color, cost, '', 'dice', ''))

    def check_valid_move(self, x, y, side, square, color, opposing_dice):
        if self.cords_in_board(x, y, side):
            if self.no_tile_there(square, color):
                if self.no_opponent_switching_there(opposing_dice, square):
                    return True

    def cords_in_board(self, x, y, side):
        if side == "left":
            edges = l_b_edges
        elif side == "right":
            edges = r_b_edges
        if edges[0] < x < edges[1] and edges[2] < y < edges[3]:
            return True
        else:
            return False

    def no_tile_there(self, square, color):
        # The color passed through here is the lighter projection color
        dice_color = color.removeprefix("light")
        if square.tiled and square.color != dice_color:
            return False
        else:
            return True

    def no_opponent_switching_there(self, dice, square):
        if dice.side == "left":
            i = left_board.index(dice.square)
            target = right_board[i]
        elif dice.side == "right":
            i = right_board.index(dice.square)
            target = left_board[i]
        if (dice.num == 6 and target == square) or dice.square == square:
            return False
        else:
            return True

# Used gridSquare for init and render despite them having different functions
class TurnIndicator(GridSquare):
    def __init__(self, x, y, s):
        super().__init__(x, y, s, '')
        self.color = random.choice(["salmon", "green"])

    def render(self):
        super().render()


class DicePlayer:
    def __init__(self, x, y, s, color, square, side):
        self.x = x
        self.y = y
        self.s = s
        self.color = color
        self.square = square
        self.side = side
        self.num = random.randint(1, 6)

    def render(self):
        fill(self.color)
        stroke_weight(2)
        # For tile projection to look cleaner
        if self.num == 0:
            stroke_weight(5)
        square(self.x, self.y, self.s)


# The class itself is pretty simple, most of the work is how they are created
class Projections(DicePlayer):
    def __init__(self, x, y, s, color, cost, num, type, square):
        super().__init__(x, y, s, color, '', '')
        # Projection shows value after cost or reset
        self.num = num
        if isinstance(cost, (int, float)):
            self.num += cost
        # num = 0 is for tile projections
        elif cost == '':
            self.num = 0
        else:
            self.num = 1
        self.type = type
        # Only relevant for tile projections, used to set the grid equal to it
        self.square = square

    def render(self):
        super().render()


class Dots:
    def __init__(self, num, dice):
        self.num = num
        self.dice = dice

    def render(self):
        no_stroke()
        fill("white")
        for i in range(0, len(dot_cords[self.num]), 3):
            x_cord = self.dice.x+(self.dice.s*dot_cords[self.num][i])
            y_cord = self.dice.y+(self.dice.s*dot_cords[self.num][i+1])
            radius = self.dice.s*dot_cords[self.num][i+2]
            circle(x_cord, y_cord, radius)


def mouse_pressed(e):
    for option in options:
        option.checkmousepressed()
    for side in board:
        for square in side:
            square.checkmousepressed()



# Create all objects
create_board(2, 8, "left")
create_board(9, 15, "right")
create_players(left_board, "green", "left")
# Salmon is kind of ugly but I needed two colors that had a "light____" variant for projections
create_players(right_board, "salmon", "right")
# Moves are explained in rules
# Kind of a messy solution but uses return and list appends to get both
turn_indicator = create_options_and_indicator(text_reqs)
# This isn't necessary if both dice start at one, but I kind of want to try the random starts
# It also just won't do anything if the starting dice is low, so it doesn't really matter
set_option_colors()

def setup():
    size(screen_width, screen_height)
    arial = create_font("arial.ttf")
    text_font(arial)

def draw():
    background(0, 20, 60)
    for side in board:
        for square in side:
            square.render()
    for projection in projections:
        projection.render()
        dots.append(Dots(projection.num, projection))
    for dice in players:
        dice.render()
        dots.append(Dots(dice.num, dice)) 
    for dot in dots:
        dot.render()
    # Idk if this is the cleanest way to store dots
    # In game, they would reset after every move, so maybe there is way to keep it relative to that
    dots.clear()
    for option in options:
        option.render()    
    turn_indicator.render()


run()