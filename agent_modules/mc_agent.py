import random
from Sim_env_modules.models import Position, Action, RacetrackConfig
from .models import AgentConfig, State

class MCAgent:
    def __init__(self, config: AgentConfig):
        self.environment = config.racetrack
        self.Q_table = {}
        self.episodes = config.episodes
        self.discount_factor = config.discount_factor
        self.epsilon = config.epsilon
        self.state = (self.environment.get_car_position(), self.environment.get_velocity())
        self.Q_table[(self.environment.get_car_position(), self.environment.get_velocity())] = {action: [0, 1] for action in self.environment.get_velocity_actions()}
        self.policy_type = "MC_on_policy"
    
    def run(self):
        for episode in range(self.episodes):
            self.generate_episode()
        #print the Q-table
        final_episode = self.generate_optimal_episode()

        return self.Q_table, final_episode

    
    def policy(self, state: State):
        try:
            if random.random() < self.epsilon:
                return random.choice(list(self.Q_table[state].keys()))
            
            # Find actions with highest Q-value, then randomly break ties
            max_q_value = max(self.Q_table[state][action][0] for action in self.Q_table[state].keys())
            best_actions = [action for action in self.Q_table[state].keys() if self.Q_table[state][action][0] == max_q_value]
            
            return random.choice(best_actions)
        except Exception as e:
            print(f"Error in policy: {e}")
            print(f"State: {state}")
            print(f"Q-table: {self.Q_table}")
            raise e
    
    def optimal_policy(self, state: State):
         # Find actions with highest Q-value, then randomly break ties
        max_q_value = max(self.Q_table[state][action][0] for action in self.Q_table[state].keys())
        best_actions = [action for action in self.Q_table[state].keys() if self.Q_table[state][action][0] == max_q_value]
        
        return random.choice(best_actions)

    def generate_episode_TD_policy(self):
        """Generates an episode using the current policy and updates the Q-table"""
        episode = []
        reward, new_position, is_done = None, None, False
        
        G = 0
        while not is_done:
            action = self.policy(self.state)
            reward, new_position, is_done = self.environment.increment_state(action)
            new_velocity = self.environment.get_velocity()
            new_state = (new_position, new_velocity)
            
            episode.append((self.state, action, reward))
            self.state = new_state
            G = self.discount_factor * G + reward

            # update after each step
            self.update_Q_table(self.state, action, G)

            
            # Call visual callback if in visual mode
            if hasattr(self, 'visual_mode') and self.visual_mode and hasattr(self, 'visual_callback'):
                self.visual_callback()
        
                
        return is_done

    def generate_episode_MC_on_policy(self):
        """Generates an episode using the current policy and updates the Q-table"""
        episode = []
        reward, new_position, is_done = None, None, False
        step_count = 0
        max_steps = 500

        while not is_done and step_count < max_steps:
            action = self.policy(self.state)
            reward, new_position, is_done = self.environment.increment_state(action)
            new_velocity = self.environment.get_velocity()
            new_state = (new_position, new_velocity)
            
            if new_state not in self.Q_table:
                self.Q_table[new_state] = {action: [0, 1] for action in self.environment.get_velocity_actions()}
            
            episode.append((self.state, action, reward))
            self.state = new_state
            step_count += 1
            
            # Call visual callback if in visual mode
            if hasattr(self, 'visual_mode') and self.visual_mode and hasattr(self, 'visual_callback'):
                self.visual_callback()
        
        G = 0
        for i, (state, action, reward) in enumerate(reversed(episode)):
            G = self.discount_factor * G + reward
            if (state, action, reward) not in episode[:i]:
                self.update_Q_table(state, action, G)
                
        return is_done

    def generate_episode(self):
        if self.policy_type == "MC_on_policy":
            return self.generate_episode_MC_on_policy()
        elif self.policy_type == "TD_policy":
            return self.generate_episode_TD_policy()
        else:
            raise ValueError(f"Invalid policy: {self.policy}")

    def update_Q_table(self, state: State, action: Action, G: float):
            self.Q_table[state][action][1] = self.Q_table[state][action][1] + 1
            self.Q_table[state][action][0] = self.Q_table[state][action][0] + ((G - self.Q_table[state][action][0]) / self.Q_table[state][action][1])

    # Only for off-policy control
    # def calculate_choice_probability(self, state: State, action: Action):
    #     n = len(self.Q_table[state])
    #     optimal_action = self.optimal_policy(state)
    #     if action == optimal_action:
    #         prob = 1 - self.epsilon + (self.epsilon / n)
    #     else:
    #         prob = self.epsilon / n
    #     return prob

    def generate_optimal_episode(self):
        episode = []
        reward, new_position, is_done = None, None, False
        while not is_done:
            action = self.optimal_policy(self.state)
            reward, new_position, is_done = self.environment.increment_state(action)
            new_velocity = self.environment.get_velocity()
            new_state = (new_position, new_velocity)
            episode.append((self.state, action, reward))
            self.state = new_state
        
        return episode

    # Only for off-policy control
    # def is_optimal_action(self, state: State, action: Action) -> bool:
    #     max_q_value = max(self.Q_table[state][action][0] for action in self.Q_table[state].keys())
    #     action_q_value = self.Q_table[state][action][0]
    #     return action_q_value == max_q_value
        