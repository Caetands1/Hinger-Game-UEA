"""
Hinger Project
Coursework 001 for: CMP-5058A Artificial Intelligence

Task 6 - Exploratory data analysis (EDA)

@author: B26 (100457714, 100500854, 100464375, 100501057)
@date:   25/11/2026
"""

"""
This script checks for the availability of certain Python libraries and
prints whether they are installed or not.
"""



import importlib.util

# Check the libraries available before choosing our implementation.
libraries = ["numpy", "matplotlib", "sklearn", "pandas"]

for library in libraries:
    available = importlib.util.find_spec(library) is not None
    print(f"{library}: {'Available' if available else 'Not installed'}")