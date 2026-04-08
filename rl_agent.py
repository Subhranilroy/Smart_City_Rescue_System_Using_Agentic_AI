import random
import math

class RLAgent:

    def __init__(self):
        # Q-table: (state, hospital_id) -> score
        self.q_table = {}
        self.alpha = 0.1
        self.epsilon = 0.2

    def distance(self, a, b, c, d):
        return math.sqrt((a-c)**2 + (b-d)**2)

    def get_q(self, state, action):
        return self.q_table.get((state, action[0]), 0)

    def choose_action(self, state, hospitals):
        if not hospitals:
            return None

        # exploration
        if random.random() < self.epsilon:
            return random.choice(hospitals)

        # exploitation (choose hospital with best learned Q)
        return min(
            hospitals,
            key=lambda h: self.distance(state[0], state[1], h[2], h[3])
        )

    def update(self, state, hospital, reward):
        key = (state, hospital[0])
        old_q = self.q_table.get(key, 0)
        self.q_table[key] = old_q + self.alpha * (reward - old_q)