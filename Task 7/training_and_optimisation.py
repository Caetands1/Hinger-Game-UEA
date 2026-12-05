"""
Hinger Project
Coursework 001 for: CMP-5058A Artificial Intelligence

Task 6 - Exploratory data analysis (EDA)

@author: B26 (100457714, 100500854, 100464375, 100501057)
@date:   25/11/2026
"""
# Train, optimise and evaluate the supervised classifiers.
# Keeping this separate from knn.py makes it easier to compare
# all three classifiers using the same training and test data.

# csv lets us read the dataset without relying on an extra data-handling library.
import csv

# Pickle lets us save the trained k-NN data so Task 8 can reuse it.
import pickle

# Path makes the dataset location work even if the project is opened from a different folder.
from pathlib import Path

# Cross-validation scores show how consistently a model performs across different folds.
from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_val_score
)

# Import the two additional classifiers required for the comparison.
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import Perceptron

# Import our own k-NN functions rather than using sklearn's implementation.
from knn import (
    predict,
    euclidean_distance,
    manhattan_distance
)

# These metrics show how well the model recognises each letter.
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score
)

# These tools help us visualise which letters the classifier confuses.
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay

# Matplotlib creates the confusion matrix figure.
import matplotlib.pyplot as plt


# Find features_final.csv in Task456, one level above the Task 7 folder.
DATASET_PATH = (
    Path(__file__).resolve().parent.parent
    / "Task456"
    / "features_final.csv"
)


# Keep the saved classifier alongside the Task 7 training code.
MODEL_PATH = Path(__file__).resolve().parent / "best_knn_model.pkl"


# Create the plots folder if it does not already exist.
PLOTS_PATH = Path(__file__).resolve().parent / "plots"
PLOTS_PATH.mkdir(parents=True, exist_ok=True)


# Read the prepared dataset so every classifier can use the same examples.
def load_dataset():
    # newline="" lets Python's CSV reader handle line endings correctly.
    with open(DATASET_PATH, "r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        rows = list(reader)

    # Stop early if the dataset is missing or contains no examples.
    if not rows:
        raise ValueError("The dataset is empty or could not be read.")

    return rows


# Separate the hand measurements from the correct letter for classification.
def prepare_data(rows):
    # These columns either identify the photograph or contain no useful variation.
    excluded_columns = {
        "student", "filename", "label", "label_id",
        "x0", "y0", "z0"
    }

    # Every remaining column is a numerical measurement of the hand.
    feature_names = [
        column for column in rows[0]
        if column not in excluded_columns
    ]

    # Convert CSV text values into numbers so classifiers can perform calculations.
    X = [
        [float(row[column]) for column in feature_names]
        for row in rows
    ]

    # Keep the actual letters as labels so predictions are easy to interpret.
    y = [row["label"] for row in rows]

    return X, y, feature_names


# Split the dataset before training so we can evaluate models on unseen photographs.
def split_data(X, y):
    # Keep 20% aside for final testing and use the remaining 80% for training.
    # Stratification preserves the proportion of each letter in both datasets.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    return X_train, X_test, y_train, y_test


# Create five balanced folds for comparing model settings on training data.
def create_cross_validation():
    # Shuffling gives each fold a varied selection of examples.
    # A fixed seed keeps the folds consistent between experiments.
    cross_validation = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    return cross_validation


# Create a Decision Tree with settings that can be adjusted during optimisation.
def create_decision_tree(criterion="gini", max_depth=None):
    # Gini and entropy are two ways to measure the quality of a tree split.
    # Keeping max_depth as None allows the tree to grow without a depth limit.
    decision_tree = DecisionTreeClassifier(
        criterion=criterion,
        max_depth=max_depth,
        random_state=42
    )

    return decision_tree


# Create a Perceptron with settings that can be adjusted during optimisation.
def create_perceptron(max_iter=1000, learning_rate=1.0):

    # The learning rate controls how much the Perceptron adjusts its weights.
    # max_iter limits how many training iterations it can perform.
    perceptron = Perceptron(
        max_iter=max_iter,
        eta0=learning_rate,
        random_state=42
    )

    return perceptron


# Evaluate custom k-NN across the same five folds used by the other classifiers.
def evaluate_knn(X, y, cross_validation, k, distance_function):
    fold_scores = []

    for train_indices, validation_indices in cross_validation.split(X, y):

        # Build each fold using only its assigned training examples.
        fold_training_data = [
            (X[index], y[index])
            for index in train_indices
        ]

        # Predict the letter for each example in the validation fold.
        predictions = [
            predict(
                fold_training_data,
                X[index],
                k=k,
                distance_function=distance_function
            )
            for index in validation_indices
        ]

        # Accuracy shows the proportion of validation examples classified correctly.
        correct_predictions = sum(
            prediction == y[index]
            for prediction, index in zip(predictions, validation_indices)
        )

        fold_accuracy = correct_predictions / len(validation_indices)
        fold_scores.append(fold_accuracy)

    return fold_scores


# Run the full training, optimisation and evaluation workflow when this file is executed directly.
if __name__ == "__main__":
    rows = load_dataset()
    X, y, feature_names = prepare_data(rows)

    X_train, X_test, y_train, y_test = split_data(X, y)


    # k-NN needs each training example paired with its correct letter.
    # This keeps the features and labels together when finding neighbours.
    knn_training_data = list(zip(X_train, y_train))

    # Use the first test example to check that our custom classifier can make a prediction.
    knn_test_prediction = predict(
        knn_training_data,
        X_test[0],
        k=3,
        distance_function=euclidean_distance
    )

    print("Actual test letter:", y_test[0])
    print("k-NN predicted letter:", knn_test_prediction)


    # Check that each training example has 65 features and one letter label.
    print("k-NN training examples:", len(knn_training_data))
    print("Features in first k-NN example:", len(knn_training_data[0][0]))
    print("First k-NN example label:", knn_training_data[0][1])

    # Keep all 26 letters in the same order across all three confusion matrices.
    letter_labels = sorted(set(y))


    # Show how many photographs are available for each sign-language letter.
    letter_counts = [
        y.count(letter)
        for letter in letter_labels
    ]

    plt.figure(figsize=(12, 6))
    plt.bar(letter_labels, letter_counts)

    # Describe the full dataset rather than suggesting this only shows training examples.
    plt.title("Number of Dataset Examples per Letter")
    plt.xlabel("Sign Language Letter")
    plt.ylabel("Number of Photographs")

    plt.tight_layout()
    # Save the class distribution inside the shared plots folder.
    plt.savefig(PLOTS_PATH / "class_distribution.png")
    plt.close()

    print("Total examples:", len(X))
    print("Training examples:", len(X_train))
    print("Testing examples:", len(X_test))
    print("Number of features:", len(feature_names))
    print("Letters in training set:", len(set(y_train)))
    print("Letters in test set:", len(set(y_test)))

    # Check that cross-validation creates five folds from training data only.
    cross_validation = create_cross_validation()

    for fold_number, (train_indices, validation_indices) in enumerate(
        cross_validation.split(X_train, y_train),
        start=1
    ):
        print(
            f"Fold {fold_number}: "
            f"{len(train_indices)} training examples, "
            f"{len(validation_indices)} validation examples"
        )


    # Establish a baseline for our custom k-NN using three neighbours.
    knn_baseline_scores = evaluate_knn(
        X_train,
        y_train,
        cross_validation,
        k=3,
        distance_function=euclidean_distance
    )

    # Average the five folds to give one baseline performance score.
    print(
        "k-NN baseline cross-validation scores:",
        [round(score, 4) for score in knn_baseline_scores]
    )

    print(
        "k-NN baseline mean cross-validation accuracy:",
        round(sum(knn_baseline_scores) / len(knn_baseline_scores), 4)
    )


    # Test different neighbour counts and distance metrics to improve k-NN.
    neighbour_values = [1, 3, 5, 7, 9]

    distance_metrics = {
        "Euclidean": euclidean_distance,
        "Manhattan": manhattan_distance
    }


    # Store each configuration so we can identify the strongest combination.
    knn_optimisation_results = []

    for k in neighbour_values:
        for distance_name, distance_function in distance_metrics.items():

            # Evaluate each combination using the same five training folds.
            scores = evaluate_knn(
                X_train,
                y_train,
                cross_validation,
                k=k,
                distance_function=distance_function
            )

            mean_accuracy = sum(scores) / len(scores)

            knn_optimisation_results.append(
                (mean_accuracy, k, distance_name, distance_function)
            )

            print(
                f"k: {k}, "
                f"Distance: {distance_name}, "
                f"Mean accuracy: {mean_accuracy:.4f}"
            )

    # Compare how neighbour count and distance metric affect k-NN accuracy.
    knn_config_labels = [
        f"k={k}\n{distance_name}"
        for accuracy, k, distance_name, distance_function in knn_optimisation_results
    ]

    knn_config_accuracies = [
        accuracy
        for accuracy, k, distance_name, distance_function in knn_optimisation_results
    ]

    plt.figure(figsize=(12, 6))
    plt.bar(knn_config_labels, knn_config_accuracies)

    plt.title("k-NN Hyperparameter Optimisation")
    plt.xlabel("Neighbour Count and Distance Metric")
    plt.ylabel("Mean 5-Fold Cross-Validation Accuracy")
    plt.ylim(0, 1)

    plt.tight_layout()
    # Save the k-NN tuning results inside the shared plots folder.
    plt.savefig(PLOTS_PATH / "knn_optimisation.png")
    plt.close()



    # Select the k-NN configuration with the highest mean validation accuracy.
    best_knn_result = max(
        knn_optimisation_results,
        key=lambda result: result[0]
    )

    best_knn_accuracy, best_knn_k, best_knn_distance_name, best_knn_distance = best_knn_result

    print("\nBest k-NN configuration:")
    print("Number of neighbours:", best_knn_k)
    print("Distance metric:", best_knn_distance_name)
    print("Mean cross-validation accuracy:", round(best_knn_accuracy, 4))


    # Retrain the best k-NN configuration using the entire training dataset.
    best_knn_training_data = list(zip(X_train, y_train))


    # Save the training examples and settings needed to reuse k-NN in Task 8.
    # The distance metric is stored by name so Task 8 can select the correct function.
    saved_knn_model = {
        "training_data": best_knn_training_data,
        "k": best_knn_k,
        "distance_metric": best_knn_distance_name,
        "feature_names": feature_names
    }

    # Write the model information to a file for the next coursework task.
    with open(MODEL_PATH, "wb") as model_file:
        pickle.dump(saved_knn_model, model_file)

    print("Saved k-NN model to:", MODEL_PATH)



    # Measure training performance without allowing examples to match themselves.
    best_knn_training_predictions = [
        predict(
            best_knn_training_data[:index] + best_knn_training_data[index + 1:],
            example,
            k=best_knn_k,
            distance_function=best_knn_distance
        )
        for index, example in enumerate(X_train)
    ]

    best_knn_training_accuracy = sum(
        prediction == actual
        for prediction, actual in zip(best_knn_training_predictions, y_train)
    ) / len(y_train)

    print(
        "Optimised k-NN leave-one-out training accuracy:",
        round(best_knn_training_accuracy, 4)
    )

    # Evaluate the final configuration on photographs excluded from training.
    knn_test_predictions = [
        predict(
            best_knn_training_data,
            example,
            k=best_knn_k,
            distance_function=best_knn_distance
        )
        for example in X_test
    ]

    knn_test_accuracy = sum(
        prediction == actual
        for prediction, actual in zip(knn_test_predictions, y_test)
    ) / len(y_test)

    print(
        "Optimised k-NN test accuracy:",
        round(knn_test_accuracy, 4)
    )

    # Macro averaging gives every letter equal importance in the evaluation.
    knn_test_precision = precision_score(
        y_test,
        knn_test_predictions,
        average="macro",
        zero_division=0
    )

    print(
        "Optimised k-NN test precision:",
        round(knn_test_precision, 4)
    )

    knn_test_recall = recall_score(
        y_test,
        knn_test_predictions,
        average="macro",
        zero_division=0
    )

    print(
        "Optimised k-NN test recall:",
        round(knn_test_recall, 4)
    )

    knn_test_f1 = f1_score(
        y_test,
        knn_test_predictions,
        average="macro",
        zero_division=0
    )

    print(
        "Optimised k-NN test F1-score:",
        round(knn_test_f1, 4)
    )

    # Show which letters the custom k-NN recognises and which it confuses.
    knn_matrix = confusion_matrix(
        y_test,
        knn_test_predictions,
        labels=letter_labels
    )

    knn_display = ConfusionMatrixDisplay(
        confusion_matrix=knn_matrix,
        display_labels=letter_labels
    )

    knn_display.plot(
        cmap="Blues",
        xticks_rotation="vertical",
        values_format="d"
    )

    plt.title("Custom k-NN Confusion Matrix")
    plt.tight_layout()
    # Save the k-NN confusion matrix inside the shared plots folder.
    plt.savefig(PLOTS_PATH / "knn_confusion_matrix.png")
    plt.close()


    # Train the baseline Decision Tree using the full training dataset.
    decision_tree = create_decision_tree()
    decision_tree.fit(X_train, y_train)

    # Check how well the tree recognises examples it has already seen.
    training_accuracy = decision_tree.score(X_train, y_train)

    print("Decision Tree training accuracy:", round(training_accuracy, 4))


    # Evaluate the baseline model across five unseen validation folds.
    decision_tree_scores = cross_val_score(
        create_decision_tree(),
        X_train,
        y_train,
        cv=cross_validation,
        scoring="accuracy"
    )

    # The average gives us an overall view of performance across all five folds.
    print(
        "Decision Tree cross-validation scores:",
        [round(score, 4) for score in decision_tree_scores]
    )
    print(
        "Decision Tree mean cross-validation accuracy:",
        round(decision_tree_scores.mean(), 4)
    )


    # Train a baseline Perceptron using the same training examples.
    perceptron = create_perceptron()
    perceptron.fit(X_train, y_train)

    # Check how well the Perceptron recognises examples it has already seen.
    perceptron_training_accuracy = perceptron.score(X_train, y_train)

    print(
        "Perceptron training accuracy:",
        round(perceptron_training_accuracy, 4)
    )

    # Evaluate the Perceptron using the same five folds as the Decision Tree.
    perceptron_scores = cross_val_score(
        create_perceptron(),
        X_train,
        y_train,
        cv=cross_validation,
        scoring="accuracy"
    )

    print(
        "Perceptron cross-validation scores:",
        [round(score, 4) for score in perceptron_scores]
    )

    print(
        "Perceptron mean cross-validation accuracy:",
        round(perceptron_scores.mean(), 4)
    )


    # Test different training lengths and learning rates to improve performance.
    perceptron_iterations = [500, 1000, 2000]
    learning_rates = [0.001, 0.01, 0.1, 1.0]

    # Store each configuration so we can identify the strongest combination.
    perceptron_results = []

    for max_iter in perceptron_iterations:
        for learning_rate in learning_rates:

            # Create a fresh Perceptron for each combination of settings.
            perceptron = create_perceptron(
                max_iter=max_iter,
                learning_rate=learning_rate
            )

            # Compare settings using the same five training folds.
            scores = cross_val_score(
                perceptron,
                X_train,
                y_train,
                cv=cross_validation,
                scoring="accuracy"
            )

            mean_accuracy = scores.mean()

            perceptron_results.append(
                (mean_accuracy, max_iter, learning_rate)
            )

            print(
                f"Iterations: {max_iter}, "
                f"Learning rate: {learning_rate}, "
                f"Mean accuracy: {mean_accuracy:.4f}"
            )


    # Compare how training length and learning rate affect Perceptron accuracy.
    perceptron_config_labels = [
        f"Iterations: {max_iter}\nRate: {learning_rate}"
        for accuracy, max_iter, learning_rate in perceptron_results
    ]

    perceptron_config_accuracies = [
        accuracy
        for accuracy, max_iter, learning_rate in perceptron_results
    ]

    plt.figure(figsize=(12, 6))
    plt.bar(perceptron_config_labels, perceptron_config_accuracies)

    # Rotate the labels so all 12 parameter combinations remain readable.
    plt.xticks(rotation=45, ha="right")

    plt.title("Perceptron Hyperparameter Optimisation")
    plt.xlabel("Maximum Iterations and Learning Rate")
    plt.ylabel("Mean 5-Fold Cross-Validation Accuracy")
    plt.ylim(0, 1)

    plt.tight_layout()
    # Save the Perceptron tuning results inside the shared plots folder.
    plt.savefig(PLOTS_PATH / "perceptron_optimisation.png")
    plt.close()


    # Select the Perceptron settings with the highest mean validation accuracy.
    best_perceptron_result = max(
        perceptron_results,
        key=lambda result: result[0]
    )

    best_perceptron_accuracy, best_perceptron_iterations, best_perceptron_rate = best_perceptron_result

    print("\nBest Perceptron configuration:")
    print("Maximum iterations:", best_perceptron_iterations)
    print("Learning rate:", best_perceptron_rate)
    print("Mean cross-validation accuracy:", round(best_perceptron_accuracy, 4))


    # Retrain the best Perceptron using all available training examples.
    best_perceptron = create_perceptron(
        max_iter=best_perceptron_iterations,
        learning_rate=best_perceptron_rate
    )

    best_perceptron.fit(X_train, y_train)

    # Check whether the model has memorised the training examples.
    best_perceptron_training_accuracy = best_perceptron.score(
        X_train,
        y_train
    )

    print(
        "Optimised Perceptron training accuracy:",
        round(best_perceptron_training_accuracy, 4)
    )

    # Keep predictions from photographs the model has never seen.
    perceptron_test_predictions = best_perceptron.predict(X_test)

    # Measure how accurately the optimised model recognises unseen letters.
    perceptron_test_accuracy = best_perceptron.score(X_test, y_test)

    print(
        "Optimised Perceptron test accuracy:",
        round(perceptron_test_accuracy, 4)
    )


    # Macro averaging gives every letter equal importance in the evaluation.
    perceptron_test_precision = precision_score(
        y_test,
        perceptron_test_predictions,
        average="macro",
        zero_division=0
    )

    print(
        "Optimised Perceptron test precision:",
        round(perceptron_test_precision, 4)
    )

    # Recall shows how many actual examples of each letter the model recognises.
    perceptron_test_recall = recall_score(
        y_test,
        perceptron_test_predictions,
        average="macro",
        zero_division=0
    )

    print(
        "Optimised Perceptron test recall:",
        round(perceptron_test_recall, 4)
    )

    # F1 balances precision and recall into one overall measure.
    perceptron_test_f1 = f1_score(
        y_test,
        perceptron_test_predictions,
        average="macro",
        zero_division=0
    )

    print(
        "Optimised Perceptron test F1-score:",
        round(perceptron_test_f1, 4)
    )


    # Compare the actual letters with the letters predicted by the Perceptron.
    # Alphabetical ordering keeps the matrix consistent with the Decision Tree.
    perceptron_matrix = confusion_matrix(
        y_test,
        perceptron_test_predictions,
        labels=letter_labels
    )

    # Display the Perceptron's correct predictions and classification mistakes.
    perceptron_display = ConfusionMatrixDisplay(
        confusion_matrix=perceptron_matrix,
        display_labels=letter_labels
    )

    perceptron_display.plot(
        cmap="Blues",
        xticks_rotation="vertical",
        values_format="d"
    )

    plt.title("Perceptron Confusion Matrix")
    plt.tight_layout()
    # Save the Perceptron confusion matrix inside the shared plots folder.
    plt.savefig(PLOTS_PATH / "perceptron_confusion_matrix.png")
    plt.close()


    # Compare different split criteria and tree depths using the same five folds.
    criteria = ["gini", "entropy"]
    tree_depths = [None, 5, 10, 15, 20]

    # Store each configuration so we can identify the strongest result.
    optimisation_results = []

    for criterion in criteria:
        for max_depth in tree_depths:

            # Create a fresh tree for each combination of settings.
            decision_tree = create_decision_tree(
                criterion=criterion,
                max_depth=max_depth
            )

            # Evaluate this configuration without using the held-out test set.
            scores = cross_val_score(
                decision_tree,
                X_train,
                y_train,
                cv=cross_validation,
                scoring="accuracy"
            )

            mean_accuracy = scores.mean()

            optimisation_results.append(
                (mean_accuracy, criterion, max_depth)
            )

            print(
                f"Criterion: {criterion}, "
                f"Max depth: {max_depth}, "
                f"Mean accuracy: {mean_accuracy:.4f}"
            )


    # Compare how split criteria and tree depth affect classification accuracy.
    tree_config_labels = [
        f"{criterion}\nDepth: {max_depth}"
        for accuracy, criterion, max_depth in optimisation_results
    ]

    tree_config_accuracies = [
        accuracy
        for accuracy, criterion, max_depth in optimisation_results
    ]

    plt.figure(figsize=(12, 6))
    plt.bar(tree_config_labels, tree_config_accuracies)

    plt.title("Decision Tree Hyperparameter Optimisation")
    plt.xlabel("Split Criterion and Maximum Depth")
    plt.ylabel("Mean 5-Fold Cross-Validation Accuracy")
    plt.ylim(0, 1)

    plt.tight_layout()
    # Save the Decision Tree tuning results inside the shared plots folder.
    plt.savefig(PLOTS_PATH / "decision_tree_optimisation.png")
    plt.close()


    # Identify the configuration with the highest mean validation accuracy.
    best_result = max(
        optimisation_results,
        key=lambda result: result[0]
    )

    best_accuracy, best_criterion, best_depth = best_result

    print("\nBest Decision Tree configuration:")
    print("Criterion:", best_criterion)
    print("Maximum depth:", best_depth)
    print("Mean cross-validation accuracy:", round(best_accuracy, 4))


    # Train the selected configuration using all available training examples.
    best_decision_tree = create_decision_tree(
        criterion=best_criterion,
        max_depth=best_depth
    )

    best_decision_tree.fit(X_train, y_train)

    # Measure training accuracy for comparison with the unseen test results.
    best_training_accuracy = best_decision_tree.score(X_train, y_train)

    print(
        "Optimised Decision Tree training accuracy:",
        round(best_training_accuracy, 4)
    )


    # Keep the model's predictions so we can calculate more than just accuracy.
    test_predictions = best_decision_tree.predict(X_test)

    # Test the final model on photographs it has never seen before.
    test_accuracy = best_decision_tree.score(X_test, y_test)

    print(
        "Optimised Decision Tree test accuracy:",
        round(test_accuracy, 4)
    )


    # Macro averaging gives every letter equal importance, even if class sizes differ.
    test_precision = precision_score(
        y_test,
        test_predictions,
        average="macro",
        zero_division=0
    )

    print(
        "Optimised Decision Tree test precision:",
        round(test_precision, 4)
    )

    # Recall measures how many actual examples of each letter the model identifies.
    test_recall = recall_score(
        y_test,
        test_predictions,
        average="macro",
        zero_division=0
    )

    print(
        "Optimised Decision Tree test recall:",
        round(test_recall, 4)
    )

    # F1 balances precision and recall into one overall measure.
    test_f1 = f1_score(
        y_test,
        test_predictions,
        average="macro",
        zero_division=0
    )

    print(
        "Optimised Decision Tree test F1-score:",
        round(test_f1, 4)
    )


    decision_tree_matrix = confusion_matrix(
        y_test,
        test_predictions,
        labels=letter_labels
    )

    # Display where the classifier gets letters right and where it makes mistakes.
    matrix_display = ConfusionMatrixDisplay(
        confusion_matrix=decision_tree_matrix,
        display_labels=letter_labels
    )

    matrix_display.plot(
        cmap="Blues",
        xticks_rotation="vertical",
        values_format="d"
    )

    plt.title("Decision Tree Confusion Matrix")
    plt.tight_layout()
    # Save the Decision Tree confusion matrix inside the shared plots folder.
    plt.savefig(PLOTS_PATH / "decision_tree_confusion_matrix.png")
    plt.close()


    # Compare all three classifiers using the same unseen test examples.
    classifier_names = [
        "Custom k-NN",
        "Decision Tree",
        "Perceptron"
    ]

    classifier_accuracies = [
        knn_test_accuracy,
        test_accuracy,
        perceptron_test_accuracy
    ]

    plt.figure(figsize=(9, 6))
    plt.bar(classifier_names, classifier_accuracies)

    plt.title("Comparison of Classifier Test Accuracy")
    plt.xlabel("Classifier")
    plt.ylabel("Test Accuracy")
    plt.ylim(0, 1)

    # Display the accuracy above each bar to make the results easier to compare.
    for index, accuracy in enumerate(classifier_accuracies):
        plt.text(
            index,
            accuracy + 0.02,
            f"{accuracy:.2%}",
            ha="center"
        )

    plt.tight_layout()
    # Save the final comparison inside the shared plots folder.
    plt.savefig(PLOTS_PATH / "classifier_comparison.png")
    plt.close()