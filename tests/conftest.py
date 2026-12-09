import os
import sys

# чтобы тесты видели модули проекта при запуске `pytest` из корня репозитория
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
