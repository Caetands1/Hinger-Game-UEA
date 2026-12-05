# AI-CW-UEA
Artificial Intelligence Coursework 
# CMP-6058A Artificial Intelligence, Assignment 001
 
| Name | Student ID |
|---|---|
| Azeef | 100457714 |
| Marvin | 100500854 |
| Caetan | 100464375 |
| Stevo | 100501057 |

This project is composed of 2 parts:

- Part 1: The Hinger game (Tasks 1-3)
    -
    - Contains a game state class, an AI agent (minimax and alphabeta) and a game loop for agent and human players.

- Part 2: Recognising ASL (Tasks 4-8)
    - 
    - type here 

### Requirements
- Python 3.12
- Part 1 only uses the standard Python library
- Part 2 uses [xyz]

--- 
## Project Structure
```
Hinger-Game-UEA-main/
├── README.md
├── B26_Poster.pptx              Academic poster (Task 9)
├── src/                         Part 1: Hinger game
│   ├── a1_state.py              Task 1: State class
│   ├── a2_agent.py              Task 2: Agent class (minimax, alpha-beta)
│   ├── a3_game.py               Task 3: play() game loop
│   └── a3_advGame.py            Task 8: TODO
├── Task456/                     Part 2: data collection and preparation
│   ├── processed/               Task 4: 1,040 photos, one folder per student, then per letter
│   ├── hand_landmarker.task     MediaPipe hand landmark model
│   ├── run_pipeline.py          Runs the four scripts below in order
│   ├── extract_features.py      Task 5: 21 landmarks (63 values) per photo
│   ├── data_cleaning.py         Task 6: removes failed detections, duplicates, outliers
│   ├── data_analysis.py         Task 6: dataset summary
│   ├── feature_engineering.py   Task 6: normalisation and extra features
│   ├── features_raw.csv         Output of extract_features.py
│   ├── features_clean.csv       Output of data_cleaning.py
│   └── features_final.csv       Output of feature_engineering.py (used in Task 7)
└── Task 7/                      Part 2: classifiers
    ├── knn.py                   k-NN implemented from scratch (standard library only)
    ├── training_and_optimisation.py   Trains, tunes and evaluates all classifiers
    ├── best_knn_model.pkl       Saved best k-NN model (used in Task 8)
    ├── plots/                   Class distribution, tuning plots, confusion matrices
    ├── DatasetInspectionCheck.py, DuplicateImageCheck.py,
    │   NumericCheck.py, LibraryCheck.py   Dataset and environment checks
```
 
---

## Part 1: Hinger game (Tasks 1–3)
 
Run these from the project root. Each file runs its own `tester()` when run directly.
 
```
py src/a1_state.py
py src/a2_agent.py
py src/a3_game.py
```
 
- **`a1_state.py`** prints State s1 from Figure 1.1, then checks `move()`, `successors()`, `numRegions()` and `numHingers()`.
- **`a2_agent.py`** checks that minimax and alpha-beta return the same legal move without changing the board, and that `next_move()` returns `None` on an empty board. The default mode is alpha-beta, because it picks the same move as minimax while searching fewer positions.
- **`a3_game.py`** runs automatic tests of the game rules:
  - the spec's Figure 1.1 example (Y then M)
  - playing Z loses
  - illegal moves (empty or non-existent cell) lose
  - a draw returns `None`
  - a normal game where the higher score wins
  If every test passes, it prints `All Task 3 tests passed.`
### Playing a game yourself
 
At the end of `tester()` in `src/a3_game.py`, uncomment the agent-vs-human or human-vs-human lines, then run `py src/a3_game.py`. Type a letter A–Y to remove a counter from that cell (A is the top-left, Y is the bottom-right), or Z to quit.
 
---
---
## Part 2: ASL recognition (Tasks 4–7)
 
### Tasks 4–6: data pipeline
 
The `processed/` folder holds the 1,040 prepared photos: 4 students × 26 letters × 10 photos, each 256 × 256 pixels. They are named `{studentID}_{letter}_{number}.jpg`.
 
To rebuild all three CSV files from the photos:
 
```
py Task456/run_pipeline.py
```
 
This runs `extract_features.py`, `data_cleaning.py`, `data_analysis.py` and `feature_engineering.py` in order. The finished CSV files are already included, so this step is only needed to reproduce them.
 
Summary of the results:
 
- MediaPipe detected a hand in 897 of 1,040 photos (86.2%). Failed detections are saved as 63 zeros in `features_raw.csv`, then removed during cleaning.
- After removing failed detections, duplicates and outliers, **871 records** remain, covering all 26 letters.
- Landmarks are centred on the wrist and scaled by hand size. Five wrist-to-fingertip distances are added as extra features.
### Task 7: training and evaluating classifiers
 
```
py "Task 7/training_and_optimisation.py"
```
 
This takes about a minute. It splits the data 80/20 (stratified by letter) and tunes each classifier with 5-fold cross-validation. Each classifier is compared at its default settings and its best settings, then evaluated on the test set. The plots are saved to `Task 7/plots/`, and the best k-NN model to `Task 7/best_knn_model.pkl`.
 
| Classifier | Tuned hyperparameters | Test accuracy |
|---|---|---|
| k-NN (from scratch) | k, distance metric | 90.3% |
| Decision Tree | criterion, max depth | 84.6% |
| Perceptron | max iterations, learning rate | 66.9% |
 
Run the dataset check scripts **from the project root**, because they use paths relative to it:
 
```
py "Task 7/DatasetInspectionCheck.py"
py "Task 7/DuplicateImageCheck.py"
py "Task 7/NumericCheck.py"
```
 
---
 
## Part 2: playing Hinger with ASL (Task 8)
 
<!-- TODO: fill in once a3_advGame.py is finished -->
 
```
py src/a3_advGame.py
```
 
TODO: explain how to give a move, either by entering an image filename or by taking a webcam snapshot, and which files must be present (`best_knn_model.pkl`, `hand_landmarker.task`).
 
---
 
## Use of generative AI
- README.md Finalised using AI
- Google MediaPipe Hand Landmarker, an off-the-shelf AI tool required by the coursework, was used to extract 21 hand landmarks (63 coordinates) from our ASL images
