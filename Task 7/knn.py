"""
Hinger Project
Coursework 001 for: CMP-5058A Artificial Intelligence

Task 6 - Exploratory data analysis (EDA)

@author: B26 (100457714, 100500854, 100464375, 100501057)
@date:   25/11/2026
"""

# Custom k-Nearest Neighbour (k-NN) classifier.
# This implementation uses Python's standard library for its calculations.

from math import sqrt


# Calculate the Euclidean distance between two examples.
# This measures the straight-line distance between their feature values.
def euclidean_distance(first, second):
    # Comparing different numbers of features would produce an invalid result.
    if len(first) != len(second):
        raise ValueError("Both examples must contain the same number of features.")

    # Empty examples have no features to compare, so a distance cannot be calculated.
    if not first:
        raise ValueError("Examples must contain at least one feature.")

    # Squaring the differences prevents negative values from cancelling each other out.
    squared_differences = sum(
        (a - b) ** 2 for a, b in zip(first, second)
    )

    return sqrt(squared_differences)


# Calculate the Manhattan distance between two examples.
# This adds the absolute difference across all features, rather than squaring them.
def manhattan_distance(first, second):
    # Both examples need the same number of features to be compared fairly.
    if len(first) != len(second):
        raise ValueError("Both examples must contain the same number of features.")

    # Empty examples have no features to compare, so a distance cannot be calculated.
    if not first:
        raise ValueError("Examples must contain at least one feature.")

    return sum(
        abs(a - b) for a, b in zip(first, second)
    )


# Find the k closest training examples to one example we want to classify.
# Keeping the distance calculation separate allows us to test different distance measures.
def get_neighbours(training_data, test_example, k, distance_function):
    # Without training examples, there is nothing to compare against.
    if not training_data:
        raise ValueError("The training dataset cannot be empty.")
    # k must be positive and cannot exceed the available training examples.
    if k <= 0 or k > len(training_data):
        raise ValueError("k must be between 1 and the number of training examples.")

    # Each training record contains its feature values and its correct letter label.
    distances = []

    for features, label in training_data:
        distance = distance_function(test_example, features)
        distances.append((distance, label))

    # Sorting places the most similar training examples first.
    distances.sort(key=lambda item: item[0])

    # Only the k closest examples are needed to make a prediction.
    return distances[:k]


# Predict the class of a test example using majority voting.
# The most frequently occurring label among the nearest neighbours wins.
def predict(training_data, test_example, k, distance_function):
    neighbours = get_neighbours(
        training_data,
        test_example,
        k,
        distance_function
    )

    # Count how often each letter appears among the nearest neighbours.
    votes = {}

    for distance, label in neighbours:
        votes[label] = votes.get(label, 0) + 1

    # Sorting makes the result predictable if two or more labels receive equal votes.
    predicted_label = sorted(
        votes.items(),
        key=lambda item: (-item[1], item[0])
    )[0][0]

    return predicted_label
