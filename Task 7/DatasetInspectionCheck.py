"""
Hinger Project
Coursework 001 for: CMP-5058A Artificial Intelligence

Task 6 - Exploratory data analysis (EDA)

@author: B26 (100457714, 100500854, 100464375, 100501057)
@date:   25/11/2026
"""



"""
This script inspects the Task456 dataset to provide an overview of its contents.
It counts the number of photographs, columns, and examples per letter and per student.
It also checks for missing values and displays a sample row from the dataset.
This helps ensure that the dataset is complete and balanced before training the classifier.

The dataset is expected to be in CSV format with the following columns:
- student: The name of the student who contributed the photograph.
- filename: The filename of the photograph.
- label: The letter label associated with the photograph.

The script reads the dataset from Task456/features_final.csv and
outputs the following information:
- Total number of photographs in the dataset.
- Total number of columns in the dataset.
- Column headings.
- Number of photographs per letter.
- Number of photographs per student.
- Count of missing values for each column.
- A sample row from the dataset for inspection.

When it runs, it should tell us:
1. Number of photographs: how many usable examples we have.
2. Number of columns: whether the file has the expected metadata and numerical features.
3. Photographs per letter: whether the dataset is balanced across A–Z.
4. Photographs per student: how the examples are distributed between group members.
5. Missing values: whether any records have empty fields.
The student counts will also matter later: we need to think carefully about how to split
the data so that we don't accidentally make our model look better than it really is.

"""



import csv
from pathlib import Path
from collections import Counter

# Use the existing Task456 dataset rather than creating a separate copy.
csv_path = Path("Task456/features_final.csv")

if not csv_path.exists():
    raise FileNotFoundError("Could not find Task456/features_final.csv")

# Read each photograph as a row, using the column headings as field names.
with csv_path.open("r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    rows = list(reader)
    columns = reader.fieldnames

print("\nDATASET OVERVIEW")
print("----------------")
print("Number of photographs:", len(rows))
print("Number of columns:", len(columns))
print("\nColumn headings:")
print(columns)

# These counts help us see whether some letters have more examples than others.
label_counts = Counter(row["label"] for row in rows)
print("\nPHOTOGRAPHS PER LETTER")
print("----------------------")
for letter in sorted(label_counts):
    print(f"{letter}: {label_counts[letter]}")

# This shows how many examples came from each group member.
student_counts = Counter(row["student"] for row in rows)
print("\nPHOTOGRAPHS PER STUDENT")
print("-----------------------")
for student, count in sorted(student_counts.items()):
    print(f"{student}: {count}")

# Missing values matter because the classifier needs usable numerical inputs.
missing_values = {
    column: sum(1 for row in rows if not row[column])
    for column in columns
}
print("\nMISSING VALUES")
print("--------------")
print({column: count for column, count in missing_values.items() if count > 0}
      or "No empty values found")

# A short sample lets us see what one actual photograph record looks like.
print("\nFIRST DATA ROW")
print("--------------")
print(rows[0] if rows else "The dataset is empty")