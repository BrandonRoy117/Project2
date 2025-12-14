import csv
import os

# Raised when there is an issue reading from or writing to the CSV file
class CSVFileError(Exception):
    pass

# Raised when grade-related input validation fails
class GradeValidationError(Exception):
    pass

# Handles grade validation, calculations, and CSV storage
class GradeLogic:

    # Initializes the grade logic and loads existing student data
    def __init__(self, csv_path='grades.csv'):
        self.csv_path = csv_path
        self.saved_data = set()
        self._load_existing_grades()

    # Loads existing student names from the CSV file
    def _load_existing_grades(self):
        if not os.path.exists(self.csv_path):
            return

        try:
            with open(self.csv_path, "r", newline="") as f:
                reader = csv.reader(f)
                rows = list(reader)

                # Skip header row if it exists
                if rows and rows[0][0] == "Name":
                    rows = rows[1:]

                # Store existing student names for reference
                for row in rows:
                    if len(row) >= 1:
                        self.saved_data.add(row[0].strip())
        except Exception as e:
            print(f"Error loading CSV: {e}")

    # Computes the average score from a list of scores
    def compute_average(self, scores):
        if not scores:
            return 0.0
        return sum(scores) / len(scores)

    # Validates student name, attempts, and score inputs
    def validate_data(self, name, attempts_str, score_inputs):
        # Validate student name
        name = name.strip()
        if not name:
            raise GradeValidationError("Name cannot be empty.")

        # Validate number of attempts
        try:
            attempts = int(attempts_str.strip())
            if not (1 <= attempts <= 4):
                raise GradeValidationError("Attempts must be between 1 and 4.")
        except ValueError:
            raise GradeValidationError("Attempts must be a valid number (1-4).")

        scores = []

        # Ensure the number of scores matches the number of attempts
        if len(score_inputs) != attempts:
            raise GradeValidationError("Number of scores does not match number of attempts.")

        # Validate each score input
        for inp in score_inputs:
            score_val = inp.text().strip()
            if not score_val:
                raise GradeValidationError("Empty score field.")
            try:
                score = int(score_val)
                if not (0 <= score <= 100):
                    raise GradeValidationError("Score must be between 0 and 100.")
                scores.append(score)
            except ValueError:
                raise GradeValidationError("Score must be a valid integer.")

        return name, scores

    # Saves student grades and final average to the CSV file
    def save_student_data(self, name, scores):
        # Determine whether the CSV header needs to be written
        write_header = not os.path.exists(self.csv_path) or os.path.getsize(self.csv_path) == 0

        try:
            # Calculate final grade and pad scores to four entries
            final_grade = self.compute_average(scores)
            padded_scores = scores + [0] * (4 - len(scores))
            row = [name] + padded_scores + [f"{final_grade:.2f}"]

            with open(self.csv_path, mode='a', newline='') as file:
                writer = csv.writer(file)

                # Write header if this is a new file
                if write_header:
                    writer.writerow(("Name", "Score 1", "Score 2", "Score 3", "Score 4", "Final"))

                writer.writerow(row)
            return True

        except IOError as e:
            raise CSVFileError(f"Error saving data: {e}")
