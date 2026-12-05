"""
Hinger Project
Coursework 001 for: CMP-5058A Artificial Intelligence

Task 6 - Exploratory data analysis (EDA)

@author: B26 (100457714, 100500854, 100464375, 100501057)
@date:   25/11/2026
"""

"""
This script checks for duplicate filenames in the final dataset and
counts the number of examples contributed by each student for each letter.
It helps ensure that the dataset is clean and that each student has contributed
a balanced number of examples to the dataset.

check whether the same image filename appears more than once and
how many examples each student contributed for each letter.
This helps us understand the dataset before splitting it.
"""




import csv
from pathlib import Path
from collections import Counter, defaultdict

# Read the final dataset so we can check how examples are distributed.
csv_path = Path("Task456/features_final.csv")

with csv_path.open("r", newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

# Check whether any photograph appears more than once.
filenames = [row["filename"] for row in rows]
duplicate_count = len(filenames) - len(set(filenames))

print("DUPLICATE CHECK")
print("----------------")
print("Duplicate filenames:", duplicate_count)

# Count the examples contributed by each student for each letter.
student_letters = defaultdict(Counter)

for row in rows:
    student_letters[row["student"]][row["label"]] += 1

print("\nSTUDENT CONTRIBUTIONS BY LETTER")
print("--------------------------------")

for student, counts in sorted(student_letters.items()):
    print(f"\n{student}")
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        print(f"{letter}: {counts[letter]}", end=" | ")
    print()