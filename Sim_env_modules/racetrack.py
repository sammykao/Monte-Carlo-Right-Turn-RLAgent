import random
from .models import RacetrackConfig, UpdateState, Action, Position

class Racetrack:
    START_POSITION = 0
    FINISH_LINE_POSITION = 2
    OUT_OF_BOUNDS_POSITION = -1
    TRACK_POSITION = 1
    ENUM_CELL_VALUES = [OUT_OF_BOUNDS_POSITION, START_POSITION, TRACK_POSITION, FINISH_LINE_POSITION]

    # actions are tuples of (x, y)
    VELOCITY_UP_ACTION = (0, 1)
    VELOCITY_DOWN_ACTION = (0, -1)
    VELOCITY_LEFT_ACTION = (-1, 0)
    VELOCITY_RIGHT_ACTION = (1, 0)
    NO_ACTION = (0, 0)
    VELOCITY_UP_LEFT_ACTION = (-1, 1)
    VELOCITY_UP_RIGHT_ACTION = (1, 1)
    VELOCITY_DOWN_LEFT_ACTION = (-1, -1)
    VELOCITY_DOWN_RIGHT_ACTION = (1, -1)
    ENUM_ACTIONS = [VELOCITY_UP_ACTION, VELOCITY_DOWN_ACTION, VELOCITY_LEFT_ACTION, VELOCITY_RIGHT_ACTION, NO_ACTION, VELOCITY_UP_LEFT_ACTION, VELOCITY_UP_RIGHT_ACTION, VELOCITY_DOWN_LEFT_ACTION, VELOCITY_DOWN_RIGHT_ACTION]

    
    def __init__(self, TrackConfig: RacetrackConfig):
        track_matrix = TrackConfig.track_matrix
        finish_line_positions = TrackConfig.finish_line_positions
        start_positions = TrackConfig.start_positions
        # matrix bounds to draw track in, should be a rectangle or square, not actual track
        self.grid_width = len(track_matrix[0])
        self.grid_height = len(track_matrix)
        # actual track matrx to draw track in our
        for row in track_matrix:
            if len(row) != self.grid_width:
                raise ValueError("Track matrix is not a rectangle or square")
            for cell in row:
                if cell not in self.ENUM_CELL_VALUES:
                    raise ValueError("Track matrix contains invalid values")
        for x, y in finish_line_positions:
            if x >= self.grid_width or y >= self.grid_height:
                raise ValueError("Finish line position is out of bounds")
            # Only validate if the position is already set to finish line, otherwise just set it
            if track_matrix[y][x] != self.FINISH_LINE_POSITION:
                track_matrix[y][x] = self.FINISH_LINE_POSITION
        for x, y in start_positions:
            if x >= self.grid_width or y >= self.grid_height:
                raise ValueError("Start position is out of bounds")
            # Only validate if the position is already set to start position, otherwise just set it
            if track_matrix[y][x] != self.START_POSITION:
                track_matrix[y][x] = self.START_POSITION

        self.finish_line_positions = finish_line_positions
        print(f"Finish line positions: {self.finish_line_positions}")
        self.start_positions = start_positions
        self.track = track_matrix
        self.car_position = self.random_start_position()
        self.velocity = (0, 0)
        
    
    def random_start_position(self):
        return random.choice(self.start_positions)

    def move_car(self, velocity: Action):
        return self.car_position[0] + velocity[0], self.car_position[1] + velocity[1]
       
        
    def is_out_of_bounds(self, position: Position):
        # Check matrix bounds: x runs 0 to width-1, y runs 0 to height-1
        try:
            x, y = position[0], position[1]
            if x < 0 or x >= self.grid_width or y < 0 or y >= self.grid_height:
                return True
            # Check if cell exists and is out of bounds
            if self.track[y][x] == self.OUT_OF_BOUNDS_POSITION:
                return True
            return False
        except Exception as e:
            print(f"Error in is_out_of_bounds: {e}")
            print(f"Position: {position}")
            print(f"Grid width: {self.grid_width}")
            print(f"Grid height: {self.grid_height}")
            print(f"Track: {self.track}")
            raise e

    def is_finish_line(self, position: Position):
        # on finish line or crosses it laterally
        # we want same y as one finish line position while x >= that respective finish line position
        for x, y in self.finish_line_positions:
            if position[1] == y and position[0] >= x:
                return True
        return False

    
    def give_reward(self, position: Position):
        if self.is_finish_line(position):
            return 10  # Reward for reaching finish line
        
        return -1  # Step penalty
    
    def get_velocity_actions(self):
        """Velocity cannot be negqtive and must be less than 5 for any dimension"""
        match self.velocity:
            case (0, 0):
                return [self.VELOCITY_UP_ACTION, self.VELOCITY_RIGHT_ACTION, self.VELOCITY_UP_RIGHT_ACTION, self.NO_ACTION]
            case (0, 5):
                return [self.VELOCITY_DOWN_ACTION, self.VELOCITY_RIGHT_ACTION, self.VELOCITY_DOWN_RIGHT_ACTION, self.NO_ACTION]
            case (5, 0):
                return [self.VELOCITY_UP_ACTION, self.VELOCITY_LEFT_ACTION, self.VELOCITY_UP_LEFT_ACTION, self.NO_ACTION]
            case (5, 5):
                return [self.VELOCITY_DOWN_ACTION, self.VELOCITY_LEFT_ACTION, self.VELOCITY_DOWN_LEFT_ACTION, self.NO_ACTION]
            case (0, _):
                return [self.VELOCITY_UP_ACTION, self.VELOCITY_DOWN_ACTION, self.VELOCITY_RIGHT_ACTION, self.VELOCITY_UP_RIGHT_ACTION, self.VELOCITY_DOWN_RIGHT_ACTION, self.NO_ACTION]
            case (_, 0):
                return [self.VELOCITY_UP_ACTION, self.VELOCITY_RIGHT_ACTION, self.VELOCITY_LEFT_ACTION, self.VELOCITY_UP_LEFT_ACTION, self.VELOCITY_UP_RIGHT_ACTION, self.NO_ACTION]
            case (5, _):
                return [self.VELOCITY_DOWN_ACTION, self.VELOCITY_UP_ACTION, self.VELOCITY_LEFT_ACTION, self.VELOCITY_DOWN_LEFT_ACTION, self.VELOCITY_UP_LEFT_ACTION, self.NO_ACTION]
            case (_, 5):
                return [self.VELOCITY_DOWN_ACTION, self.VELOCITY_RIGHT_ACTION, self.VELOCITY_LEFT_ACTION, self.VELOCITY_DOWN_LEFT_ACTION, self.VELOCITY_DOWN_RIGHT_ACTION, self.NO_ACTION]
            case _:
                return self.ENUM_ACTIONS  # fallback if nothing matches

    def update_velocity(self, action: Action):
        if action not in self.get_velocity_actions():
            raise ValueError(f"Invalid action. Valid actions are: {str(self.get_velocity_actions())}. Action: {action}. Velocity: {self.velocity}")
        self.velocity = (self.velocity[0] + action[0], self.velocity[1] + action[1])
        if self.velocity[0] < 0 or self.velocity[0] > 5 or self.velocity[1] < 0 or self.velocity[1] > 5:
            raise ValueError("Velocity is out of bounds")

    def get_velocity(self):
        return self.velocity

    def get_car_position(self):
        return self.car_position
    
    def increment_state(self, action: Action) -> UpdateState:
        try:
            self.update_velocity(action)
            new_position = self.move_car(self.velocity)
            

            reward = self.give_reward(new_position)
            is_done = (reward > -1)
            if self.is_out_of_bounds(new_position) or is_done:
                new_position = self.random_start_position()
                self.velocity = (0, 0)
            # Update the car position regardless
            self.car_position = new_position
            
            return (reward, new_position, is_done)

        except Exception as e:
            print(f"Error in increment_state: {e}")
            print(f"Action: {action}")
            print(f"Velocity: {self.velocity}")
            print(f"Car position: {self.car_position}")
            print(f"New position: {new_position}")
            print(f"Reward: {reward}")
            print(f"Is done: {is_done}")
            raise e
            
