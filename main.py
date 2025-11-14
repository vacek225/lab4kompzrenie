import sys
import os
from PyQt6.QtWidgets import QApplication
from gui import CrossStitchGUI


def main():
    app = QApplication(sys.argv)

    if not os.path.exists('temp'):
        os.makedirs('temp')

    window = CrossStitchGUI()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()