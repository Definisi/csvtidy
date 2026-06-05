"""csvtidy: clean messy CSV files without fixing them by hand."""

from csvtidy.core import TidyReport, tidy_rows

__version__ = "0.1.0"
__all__ = ["tidy_rows", "TidyReport", "__version__"]
