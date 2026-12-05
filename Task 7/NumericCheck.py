"""
Hinger Project
Coursework 001 for: CMP-5058A Artificial Intelligence

Task 6 - Exploratory data analysis (EDA)

@author: B26 (100457714, 100500854, 100464375, 100501057)
@date:   25/11/2026
"""


""" Check the numeric ranges of features in the dataset

This script reads the final dataset and
checks the minimum and maximum values of each feature column.
It helps ensure that the features are within expected ranges and
can be used effectively by the classifier.

k-NN uses distances to decide which photographs are most similar.
If some measurements have much larger numerical ranges than others,
they can have a disproportionate influence on those distances.
"""


import csv
from pathlib import Path

# These are the 68 measurements the classifier will use.
# Student names, filenames and letter labels are deliberately excluded.
feature_columns = [
    f"{axis}{point}"
    for point in range(21)
    for axis in ("x", "y", "z")
] + [
    "distance_thumb",
    "distance_index",
    "distance_middle",
    "distance_ring",
    "distance_pinky"
]

# Read the actual dataset so we can inspect the feature ranges.
with Path("Task456/features_final.csv").open(
    "r", newline="", encoding="utf-8"
) as file:
    rows = list(csv.DictReader(file))

print("FEATURE VALUE CHECK")
print("-------------------")

for column in feature_columns:
    values = [float(row[column]) for row in rows]

    print(
        f"{column:18} "
        f"min: {min(values):10.4f} "
        f"max: {max(values):10.4f}"
    )

print("\nTotal feature columns checked:", len(feature_columns))