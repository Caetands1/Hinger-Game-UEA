# Group: B26
# Student IDs:
# 100457714
# 100500854
# 100464375
# 100501057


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