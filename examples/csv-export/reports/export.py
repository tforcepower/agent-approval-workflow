import csv
import io


def export_csv(rows):
    """Rows as CSV text, one line for each row."""
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue()
