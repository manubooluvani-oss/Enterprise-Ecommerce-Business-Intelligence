# This Python file can be opened as a script.
# For a notebook, create a new Jupyter Notebook in VS Code and select the .venv kernel.

from pathlib import Path
import pandas as pd

try:
    from IPython.display import display
except ImportError:
    display = print

project_dir = Path(__file__).resolve().parent.parent if "__file__" in globals() else Path.cwd()
raw_dir = project_dir / "data" / "raw"
orders_file = raw_dir / "olist_orders_dataset.csv"

if orders_file.exists():
    orders = pd.read_csv(orders_file)
    display(orders.head())
    print("Rows and columns:", orders.shape)
else:
    print("Dataset not found. Add the Olist CSV files to data/raw/.")
