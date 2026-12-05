"""
Hinger Project
Coursework 001 for: CMP-6058A Artificial Intelligence

Task 8 - Play Hinger using ASL hand-pose predictions from the trained k-NN model.
Extract 21 hand landmarks using MediaPipe and openCV

@author: B26 (100457714, 100500854, 100464375, 100501057)
@date:   5/12/2026

"""
# path finds the photographs and MediaPipe model
from pathlib import Path

# reduce optional startup messages from the hand landmark model
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("GLOG_minloglevel", "2")

import pickle
import sys

from a1_state import State
from a2_agent import Agent

import mediapipe as mp
import cv2

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TASK7_FOLDER = PROJECT_ROOT / "Task 7"
MODEL_PATH = TASK7_FOLDER / "best_knn_model.pkl"
LANDMARKER_PATH = PROJECT_ROOT / "Task456" / "hand_landmarker.task"

if str(TASK7_FOLDER) not in sys.path:
    sys.path.insert(0, str(TASK7_FOLDER))

from knn import euclidean_distance, manhattan_distance, predict


class HandSignRecogniser:
    """Keep the trained model and MediaPipe detector alive for a whole game."""

    def __init__(self, model_path=MODEL_PATH, landmarker_path=LANDMARKER_PATH):
        # Load the trained k-NN model from the specified path
        with Path(model_path).open("rb") as model_file:
            self.model = pickle.load(model_file)

        required_keys = {"training_data", "k", "distance_metric", "feature_names"}
        if not required_keys.issubset(self.model):
            raise ValueError("The saved k-NN model is missing required fields.")

        self.feature_names = self.model["feature_names"]
        self.training_data = self.model["training_data"]
        self.k = self.model["k"]
        distance_functions = {
            "Euclidean": euclidean_distance,
            "Manhattan": manhattan_distance,
        }
        try:
            self.distance_function = distance_functions[self.model["distance_metric"]]
        except KeyError as error:
            raise ValueError(
                f"Unsupported saved distance metric: {self.model['distance_metric']}"
            ) from error

        # Check that the training data matches the feature names
        if any(len(features) != len(self.feature_names) for features, _ in self.training_data):
            raise ValueError("Saved training rows do not match the saved feature names.")

        landmarker_path = Path(landmarker_path)
        if not landmarker_path.is_file():
            raise FileNotFoundError(f"MediaPipe task model not found: {landmarker_path}")

        # Initialize the MediaPipe hand landmark detector
        self.detector = mp.tasks.vision.HandLandmarker.create_from_model_path(
            str(landmarker_path)
        )

    def close(self):
        """Free the MediaPipe task after gameplay ends."""
        self.detector.close()

    def predict_image(self, image):
        """Predict the ASL letter from a single image."""
        result = self.detector.detect(image)
        if not result.hand_landmarks:
            raise ValueError("No hand was detected. Try again with the hand in view.")

        features = self.prepare_features(result.hand_landmarks[0])
        return predict(
            self.training_data,
            features,
            k=self.k,
            distance_function=self.distance_function,
        )

    def prepare_features(self, hand_landmarks):
        """Apply the same wrist-centreing and size-normalision as in feature_engineering.py"""
        # The wrist is the first landmark (index 0), 
        # and the fingertips are landmarks 4, 8, 12, 16, and 20.
        wrist = hand_landmarks[0]

        # position normalisation:
        # subtract the wrist position from every point so the wrist becomes zero
        coordinates = [
            [point.x - wrist.x, point.y - wrist.y, point.z - wrist.z]
            for point in hand_landmarks
        ]

        # size normalisation:
        # measure the distance from the wrist to the base of the middle finger
        # this helps reduce differences caused by hands being closer to the camera
        hand_size = (coordinates[9][0] ** 2 + coordinates[9][1] ** 2) ** 0.5 # ** 0.5 = sqrt()

        # do not divide by zero or an invalid hand measurement
        if hand_size <= 1e-6:
            raise ValueError("Detected hand has an invalid size measurement.")

        # divide all coordinates by the same hand size for each photograph
        coordinates = [
            [coordinate / hand_size for coordinate in point]
            for point in coordinates
        ]
        values = {
            f"{axis}{index}": coordinates[index][axis_index]
            for index in range(1, 21)
            for axis_index, axis in enumerate("xyz")
        }
        # feature engineering:
        # add five distances from the wrist to each fingertip
        # the wrist is now (0, 0), so we use the fingertip x and y values
        fingertips = {
            "distance_thumb": 4,
            "distance_index": 8,
            "distance_middle": 12,
            "distance_ring": 16,
            "distance_pinky": 20,
        }

        for feature_name, landmark_index in fingertips.items():
            x, y = coordinates[landmark_index][:2]
            # calculate the Euclidean distance from the wrist (0, 0) to the fingertip
            values[feature_name] = (x * x + y * y) ** 0.5 # ** 0.5 = sqrt()

        try:
            return [values[name] for name in self.feature_names]
        except KeyError as error:
            raise ValueError(f"Unsupported model feature: {error.args[0]}") from error

    def get_move(self):
        """Capture an image or camera frame and return its predicted A-Z move."""
        while True:
            source = input("Hand input: [I]mage file, [C]amera, or [Q]uit: ").strip().upper()
            try:
                if source == "Q":
                    return "Z"
                if source == "I":
                    filename = input("Image filename: ").strip()
                    image = mp.Image.create_from_file(str(Path(filename).expanduser()))
                    move = self.predict_image(image)
                elif source == "C":
                    move = self.capture_camera_frame()
                else:
                    print("Choose I, C, or Q.")
                    continue

                print(f"Recognised ASL letter: {move}")
                return move
            except (OSError, RuntimeError, ValueError) as error:
                print(f"Could not recognise a move: {error}")

    def capture_camera_frame(self):
        """Capture a single frame from the default camera and return its predicted A-Z move."""
        # Open the default camera (index 0) using OpenCV
        camera = cv2.VideoCapture(0)
        if not camera.isOpened():
            camera.release()
            raise RuntimeError("Could not open the default camera.")

        print("Camera open: press RETURN to capture, or Q to cancel.")
        try:
            while True:
                # Capture a frame from the camera
                success, frame = camera.read()
                if not success:
                    raise RuntimeError("Could not read a frame from the camera.")

                # Display the captured frame in a window
                cv2.imshow("ASL hand capture", frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (ord('\r'), ord('\n')): # RETURN key
                    # convert the BGR frame from OpenCV to RGB for MediaPipe
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    image = mp.Image(
                        image_format=mp.ImageFormat.SRGB,
                        data=rgb_frame,
                    )
                    return self.predict_image(image)
                if key == ord("q"):
                    return "Z"
        finally:
            camera.release()
            cv2.destroyAllWindows()

def play(state: State, agentA: Agent | None, agentB: Agent | None,
         recogniser: HandSignRecogniser | None = None):
    """
    A function to play a complete game of Hinger between two players,
    using the provided recognizer for human players.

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

    if (current_is_human or next_is_human) and recogniser is None:
        raise ValueError("A HandSignRecognizer is required for human players.")

    while not state.is_terminal():
        print(f"\nCurrent board:\n{state}")
        print(f"Scores: {scores}")

        if current_is_human:
            move = recogniser.get_move()
            print(f"{current_agent.name} plays: {move}")
        else:
            move = current_agent.next_move(state)
            print(f"{current_agent.name} has chosen move: {move}")

        if move == "Z":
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
    if scores[player_b.name] > scores[player_a.name]:
        return (scores[player_b.name], player_b.name)
    return None


def tester():
    sample_grid = [
        [1, 1, 0, 0, 1],
        [1, 1, 0, 0, 0],
        [0, 0, 1, 1, 1],
        [0, 0, 0, 1, 1],
        [0, 0, 0, 0, 1],
    ]
    recognizer = HandSignRecogniser()
    try:
        result = play(
            State(sample_grid),
            Agent(name="Agent A"),
            None,
            recognizer,
        )
        print("Game result:", result)
    finally:
        recognizer.close()


if __name__ == "__main__":
    tester()
