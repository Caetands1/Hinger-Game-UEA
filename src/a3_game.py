from a1_state import State
from a2_agent import Agent

"""
Hinger Project
Coursework 001 for: CMP-6058A Artificial Intelligence

Includes an game class for Task 3

@author: {B26} (100464375, 100457714, 100500854, and 100501057)
@date:   29/11/2026

"""

def play(state: State, agentA: Agent, agentB: Agent):
    """
    A function to play a complete game of Hinger between two players.

    Params:
        state: Initial State object representing the board.
        agentA: Agent object or None for a human player.
        agentB: Agent object or None for a human player.

    Returns:
        (winner_score, winner_name) if there is a winner.
        None if the game is a draw.

    Rules:
        - Players alternate turns.
        - Each player starts with 100 points.
        - The cost of a move is the number of active neighbouring cells.
        - Removing a hinger gives a 100-point bonus.
        - Playing Z means the player loses immediately.
        - An illegal move means the player loses immediately.
        - When the board is empty, the player with the higher score wins.
    """
    raise NotImplementedError("The play function is not yet implemented.")

def tester():
    """
    A simple tester function to demonstrate the play function.
    """

    sample_grid = [
        [1, 1, 0, 0, 1],
        [1, 1, 0, 0, 0],
        [0, 0, 1, 1, 1],
        [0, 0, 0, 1, 1],
        [0, 0, 0, 0, 1],
    ]

    initial_grid = [
        [1, 0, 0, 0, 1],
        [0, 1, 1, 0, 0],
        [0, 0, 1, 1, 0],
        [1, 0, 0, 0, 1],
        [0, 1, 0, 1, 0]
    ]
    state = State(initial_grid)
    agentA = Agent(name="Agent A")
    agentB = Agent(name="Agent B")
    
    result = play(state, agentA, agentB)
    print("Game result:", result)

if __name__ == "__main__":
    tester()
    
