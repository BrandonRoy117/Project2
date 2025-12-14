from PyQt6.QtWidgets import QWidget, QLabel, QLineEdit, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIntValidator
from gui import Ui_MainWindow
from logic import GradeLogic, GradeValidationError, CSVFileError

# Main application window for the grade entry system
class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # Initialize grade logic handler
        self.logic = GradeLogic()

        # Store references to dynamically created score inputs
        self.score_inputs = []
        self._setup_validators_and_connections()

    # Sets input validators and connects UI signals to methods
    def _setup_validators_and_connections(self):
        self.ui.input_attempts.setValidator(QIntValidator(1, 4))
        self.ui.input_attempts.textChanged.connect(self.update_score_fields)
        self.ui.btn_submit.clicked.connect(self.submit_data)

    # Dynamically updates score input fields based on number of attempts
    def update_score_fields(self):
        num_text = self.ui.input_attempts.text().strip()
        scores_layout = self.ui.scores_container_widget.layout()

        # Remove existing score input widgets
        for i in reversed(range(scores_layout.count())):
            widget = scores_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        self.score_inputs.clear()

        # Exit if no number of attempts is entered
        if not num_text:
            return

        try:
            num = int(num_text)
            if 1 <= num <= 4:
                for i in range(num):
                    # Create label and input for each score
                    label = QLabel(f"Score {i + 1}:")
                    inp = QLineEdit()
                    inp.setPlaceholderText("0 - 100")
                    inp.setValidator(QIntValidator(0, 100))
                    scores_layout.addWidget(label)
                    scores_layout.addWidget(inp)
                    self.score_inputs.append(inp)
        except ValueError:
            pass

    # Validates input data and submits it to be saved
    def submit_data(self):
        name = self.ui.input_name.text()
        attempts_str = self.ui.input_attempts.text()
        self.ui.label_status.setText("")

        try:
            # Validate inputs and save data
            name, scores = self.logic.validate_data(name, attempts_str, self.score_inputs)
            self.logic.save_student_data(name, scores)

            # Display success message
            self.ui.label_status.setText(
                f"Submitted! Average: {self.logic.compute_average(scores):.2f}"
            )
            self.ui.label_status.setStyleSheet("color: green;")

            # Clear inputs after successful submission
            self.ui.input_name.clear()
            self.ui.input_attempts.clear()
            self.update_score_fields()

        # Handle validation errors
        except GradeValidationError as e:
            self.ui.label_status.setText(str(e))
            self.ui.label_status.setStyleSheet("color: red;")

        # Handle CSV file errors
        except CSVFileError as e:
            self.ui.label_status.setText("Error saving data. Check console for details.")
            self.ui.label_status.setStyleSheet("color: red;")
            print(f"Critical CSV Error: {e}")

        # Catch any unexpected errors
        except Exception as e:
            self.ui.label_status.setText("System Error: Could not process request.")
            self.ui.label_status.setStyleSheet("color: red;")
            print(f"Unexpected Error: {e}")
