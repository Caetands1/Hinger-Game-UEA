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
    player_a = agentA if agentA is not None else Agent(name="Player A")
    player_b = agentB if agentB is not None else Agent(name="Player B")
    current_agent, next_agent = player_a, player_b
    current_is_human, next_is_human = agentA is None, agentB is None
    scores = {player_a.name: 100, player_b.name: 100}


    while not state.is_terminal():
        print(f"\nCurrent board:\n{state}")
        print(f"Scores: {scores}")

        if current_is_human:
            move = input(f"{current_agent.name}, enter your move (A-Y or Z to quit): ").strip().upper()
        else:
            move = current_agent.next_move(state)
            print(f"{current_agent.name} has chosen move: {move}")

        if move == 'Z':
            print(f"{current_agent.name} has chosen to quit the game.")
            return (scores[next_agent.name], next_agent.name)

        previous_state = state.clone()
        if not state.move(move):
            print(f"Illegal move by {current_agent.name}: {move}. {next_agent.name} wins!")
            return (scores[next_agent.name], next_agent.name)

        move_score = current_agent.evaluate_move(previous_state, move)
        scores[current_agent.name] += move_score
        print(f"{move_score} to {current_agent.name}'s score")

        current_agent, next_agent = next_agent, current_agent
        current_is_human, next_is_human = next_is_human, current_is_human

    print(f"\nFinal board:\n{state}")
    if scores[player_a.name] > scores[player_b.name]:
        return (scores[player_a.name], player_a.name)
    elif scores[player_b.name] > scores[player_a.name]:
        return (scores[player_b.name], player_b.name)
    else:
        return None  # Draw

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
    state = State(sample_grid)
    agentA = Agent(name="Agent A")
    agentB = Agent(name="Agent B")
    
    # agent vs agent test
    # result1 = play(state, agentA, agentB)
    # print("Game result:", result1)

    # agent vs human test
    result2 = play(state, agentA, None)
    print("Game 2 result:", result2)

    # human vs human test
    # result3 = play(state, None, None)
    # print("Game 3 result:", result3)

if __name__ == "__main__":
    tester()
    
