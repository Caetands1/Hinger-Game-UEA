"""
Hinger Project
Coursework 001 for: CMP-6058A Artificial Intelligence

Includes an game class for Task 3

@author: {B26} (100464375, 100457714, 100500854, and 100501057)
@date:   29/11/2026

"""

from a1_state import State
from a2_agent import Agent

def play(state: State, agentA: Agent | None, agentB: Agent | None):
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
    state = state.clone()
    player_a = agentA if agentA is not None else Agent(name="Player A")
    player_b = agentB if agentB is not None else Agent(name="Player B")
    players = [player_a, player_b]
    humans = [agentA is None, agentB is None]
    scores = [100, 100]
    turn = 0


    while not state.is_terminal():
        print(f"\nCurrent board:\n{state}")
        print(f"{players[0].name}: {scores[0]} | {players[1].name}: {scores[1]}")
        me = turn
        opp = 1 - turn

        if humans[me]:
            move = input(f"{players[me].name}, enter your move (A-Y or Z to quit): ").strip().upper()
        else:
            move = players[me].next_move(state)
            print(f"{players[me].name} has chosen move: {move}")

        if move == 'Z':
            print(f"{players[me].name} has chosen to quit the game.")
            return (scores[opp], players[opp].name)

        previous_state = state.clone()
        if not state.move(move):
            print(f"Illegal move by {players[me].name}: {move}. {players[opp].name} wins!")
            return (scores[opp], players[opp].name)

        move_score = players[me].evaluate_move(previous_state, move)
        scores[me] += move_score
        print(f"{move_score} to {players[me].name}'s score")

        turn = 1 - turn

    print(f"\nFinal board:\n{state}")
    if scores[0] > scores[1]:
        return (scores[0], players[0].name)
    elif scores[1] > scores[0]:
        return (scores[1], players[1].name)
    else:
        return None  # Draw

class ScriptedAgent(Agent):
    """helper agent: an agent that plays a fixed list of moves, in order."""
    def __init__(self, name, moves):
        super().__init__(name)
        self.moves = iter(moves)
 
    def next_move(self, state, mode="minimax"):
        return next(self.moves)
    
def tester():
    """
    A simple tester function to demonstrate the play function.
    """

    s1_grid = [
        [1, 1, 0, 0, 1],
        [1, 1, 0, 0, 0],
        [0, 0, 1, 1, 1],
        [0, 0, 0, 1, 1],
        [0, 0, 0, 0, 1],
    ]
    two_isolated = [[1, 0, 0, 0, 1]] + [[0] * 5 for _ in range(4)]
    three_in_row = [[1, 1, 1, 0, 0]] + [[0] * 5 for _ in range(4)]
 
    # The spec's example: Y costs 2 (no bonus), M is a hinger (+100 - 3)
    result = play(State(s1_grid), ScriptedAgent("Alice", ["Y", "Z"]), ScriptedAgent("Bob", ["M"]))
    assert result == (197, "Bob"), result
 
    # Playing Z loses immediately
    assert play(State(s1_grid), ScriptedAgent("A", ["Z"]), Agent("B")) == (100, "B")
 
    # Illegal moves lose: an empty cell, and a non-existent cell
    assert play(State(two_isolated), ScriptedAgent("A", ["C"]), Agent("B")) == (100, "B")
    assert play(State(two_isolated), ScriptedAgent("A", ["AA"]), Agent("B")) == (100, "B")
 
    # Equal final scores is a draw
    assert play(State(two_isolated), Agent("A"), Agent("B")) is None
 
    # Board empties and the higher score wins (middle cell is a hinger: +100 - 2)
    assert play(State(three_in_row), Agent("A"), Agent("B")) == (198, "A")

    print("\nAll Task 3 tests passed.")

    # Interactive demo (uncomment to play against the agent)

    # agent vs human test
    # result2 = play(state, Agent("Agent A"), None)
    # print("Game 2 result:", result2)

    # human vs human test
    # result3 = play(state, None, None)
    # print("Game 3 result:", result3)

if __name__ == "__main__":
    tester()