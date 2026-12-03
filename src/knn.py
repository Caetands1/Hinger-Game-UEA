"""
Hinger Project
Coursework 001 for: CMP-6058A Artificial Intelligence

Includes an game class for Task 3

@author: {B26} (100464375, 100457714, 100500854, and 100501057)
@date:   29/11/2026

"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter
from sklearn.model_selection import train_test_split


try:
    data = pd.read_csv('../Task456/features_final.csv')
except FileNotFoundError:
    # If the file is not found in the parent directory, try the current directory
    data = pd.read_csv('Task456/features_final.csv')

# Drop unnecessary columns and separate features and labels
x = data.drop(columns=['student', 'filename', 'label', 'label_id']).values
y = data['label'].values

# Split the dataset into training and testing sets 80% training and 20% testing
X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)
# print(f"Unique labels: {np.unique(y_train)}")

def euclidean_distance(point1, point2):
    """
    Computes the Euclidean distance between two points.
    """
    #numpy arrays are used for efficient computation
    return np.sqrt(np.sum((np.array(point1) - np.array(point2)) ** 2))

class KNN:
    def __init__(self, k=3):
        self.k = k

    def fit(self, X_train, y_train):
        '''Store the training data for later use in prediction.'''
        self.X_train = X_train
        self.y_train = y_train

    def predict(self, X_test):
        '''Predict the labels for the test data based on the k-nearest neighbors algorithm.'''
        predictions = []
        for new_point in X_test:
            predictions.append(self.predict_class(new_point))
        return np.array(predictions)

    def predict_class(self, new_point):
        '''Predict the class label for a single new point based on the k-nearest neighbors algorithm.'''
        # Calculate the Euclidean distance from the new point to all training points
        distances = [euclidean_distance(new_point, train_point) for train_point in self.X_train]
        # Get the indices of the k nearest neighbors
        k_nearest_indices = np.argsort(distances)[:self.k]
        # Get the labels of the k nearest neighbors and determine the most common label
        k_nearest_labels = [self.y_train[i] for i in k_nearest_indices]
        # counter class to find the most common label among the k nearest neighbors
        most_common = Counter(k_nearest_labels).most_common(1)
        return most_common[0][0]

    def score(self, X_test, y_test):
        '''Calculate the accuracy of the model on the test data.'''
        predictions = self.predict(X_test)
        accuracy = np.mean(predictions == y_test) * 100
        return accuracy


def plot_2d_data(X_train, y_train):
    """
    Plots the 2D scatter plot of the training data.
    """
    plt.figure(figsize=(8, 6))
    # skipped columns: 'x0', 'y0', 'z0' as they are all 0 so they don't provide any useful information for the model
    plt.scatter(X_train[y_train == 'A', 3], X_train[y_train == 'A', 4], color='red', label='Letter A')
    plt.scatter(X_train[y_train == 'B', 3], X_train[y_train == 'B', 4], color='blue', label='Letter B')
    plt.scatter(X_train[y_train == 'C', 3], X_train[y_train == 'C', 4], color='green', label='Letter C')
    new_point = np.array([0.0, 0.0, 0.0, 0.5, -0.2, 0.5])  # Example new point for prediction
    plt.scatter(new_point[3], new_point[4], color='black', label=' New Point', marker='x', s=100)
    plt.xlabel('X1')
    plt.ylabel('Y1')
    plt.title('KNN Training Data (2D) demo using the first two features')
    plt.legend()
    plt.show()

def plot_3d_data(X_train, y_train):
    """
    Plots the 3D scatter plot of the training data.
    """
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(projection='3d')
    # skipped columns: 'x0', 'y0', 'z0' as they are all 0 so they don't provide any useful information for the model
    ax.scatter(X_train[y_train == 'A', 3], X_train[y_train == 'A', 4], X_train[y_train == 'A', 5], color='red', label='Letter A')
    ax.scatter(X_train[y_train == 'B', 3], X_train[y_train == 'B', 4], X_train[y_train == 'B', 5], color='blue', label='Letter B')
    ax.scatter(X_train[y_train == 'C', 3], X_train[y_train == 'C', 4], X_train[y_train == 'C', 5], color='green', label='Letter C')
    ax.set_xlabel('X1')
    ax.set_ylabel('Y1')
    ax.set_zlabel('Z1')
    ax.set_title('KNN Training Data (3D) demo using the first three features')
    ax.legend()
    plt.show()

def tester(k=3, show_plots=False, sample_count=5):
    """
    Evaluate KNN with the configured neighbor count and optionally show plots.
    """
    knn = KNN(k=k)
    knn.fit(X_train, y_train)
    predictions = knn.predict(X_test)
    accuracy = np.mean(predictions == y_test) * 100
    print(f"KNN evaluation (k={k})")
    print(f"Training samples: {len(X_train)} | Test samples: {len(X_test)}")
    print(f"Features per sample: {X_train.shape[1]}")
    print(f"Test accuracy: {accuracy:.2f}%")

    sample_count = max(0, min(sample_count, len(X_test)))
    print(f"\nExample test classifications (first {sample_count} samples):")
    for index in range(sample_count):
        actual = y_test[index]
        predicted = predictions[index]
        result = "Correct" if predicted == actual else "Incorrect"
        print(f"Test sample {index + 1}: actual={actual}, predicted={predicted} - {result}")

    # k(1) = 92.57%
    # k(2) = 92.57%
    # k(3) = 88.57%
    # k(5) = 86.29%
    # k(7) = 84.57%
    # k(9) = 81.71%

    if show_plots:
        plot_2d_data(X_train, y_train)
        plot_3d_data(X_train, y_train)

    return accuracy

if __name__ == "__main__":
    tester()
