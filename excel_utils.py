"""
excel_utils.py - Excel File Utilities
=======================================
Handles all Excel read/write operations using the openpyxl library.
- read_test_cases()  : Reads test cases from the Excel file
- write_result()     : Writes the actual output and status for a single test case
- write_classification() : Writes input type and evidence to columns G & H
- ensure_headers()   : Ensures column G & H headers exist
"""

from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from config import (
    COL_TC_ID,
    COL_INPUT_LENGTH,
    COL_INPUT,
    COL_EXPECTED,
    COL_ACTUAL,
    COL_STATUS,
    COL_INPUT_TYPES,
    COL_EVIDENCE,
    DATA_START_ROW,
)


def read_test_cases(file_path: str) -> list[dict]:
    """
    Reads all test cases from the given Excel file.

    Parameters
    ----------
    file_path : str
        Path to the Excel (.xlsx) file.

    Returns
    -------
    list[dict]
        A list of dictionaries, each representing one test case with keys:
        - tc_id        : Test Case ID
        - input_length : Input length type (S / M / L)
        - input_text   : Singlish input text
        - expected      : Expected Sinhala output
        - row_number   : The Excel row number (needed to write results back)
    """
    # Load the workbook and get the active sheet
    workbook = load_workbook(file_path)
    sheet = workbook.active

    test_cases = []

    # Iterate through rows starting from the data row (skip header)
    for row_num in range(DATA_START_ROW, sheet.max_row + 1):
        tc_id = sheet.cell(row=row_num, column=COL_TC_ID).value
        input_length = sheet.cell(row=row_num, column=COL_INPUT_LENGTH).value
        input_text = sheet.cell(row=row_num, column=COL_INPUT).value
        expected = sheet.cell(row=row_num, column=COL_EXPECTED).value

        # Skip rows with missing critical data
        if tc_id is None or input_text is None:
            continue

        test_cases.append({
            "tc_id": str(tc_id).strip(),
            "input_length": str(input_length).strip() if input_length else "",
            "input_text": str(input_text).strip(),
            "expected": str(expected).strip() if expected else "",
            "row_number": row_num,
        })

    workbook.close()
    return test_cases


def write_result(file_path: str, row_number: int, actual_output: str, status: str) -> None:
    """
    Writes the actual output and pass/fail status back to the Excel file.

    Parameters
    ----------
    file_path : str
        Path to the Excel (.xlsx) file.
    row_number : int
        The row to update (1-indexed).
    actual_output : str
        The Sinhala text captured from the website.
    status : str
        "PASS" or "FAIL".
    """
    # Load workbook (must keep data + formatting intact)
    workbook = load_workbook(file_path)
    sheet = workbook.active

    # Write the actual output and status to the correct columns
    sheet.cell(row=row_number, column=COL_ACTUAL).value = actual_output
    sheet.cell(row=row_number, column=COL_STATUS).value = status

    # Save and close
    workbook.save(file_path)
    workbook.close()


def write_classification(file_path: str, row_number: int, input_types: str, evidence: str) -> None:
    """
    Writes the input type classification and evidence/rationale to columns G & H.

    Parameters
    ----------
    file_path : str
        Path to the Excel (.xlsx) file.
    row_number : int
        The row to update (1-indexed).
    input_types : str
        Newline-separated list of input types covered.
    evidence : str
        Newline-separated list of evidence/rationale strings.
    """
    workbook = load_workbook(file_path)
    sheet = workbook.active

    # Write input types (Column G) and evidence (Column H)
    cell_g = sheet.cell(row=row_number, column=COL_INPUT_TYPES)
    cell_h = sheet.cell(row=row_number, column=COL_EVIDENCE)

    cell_g.value = input_types
    cell_h.value = evidence

    # Enable text wrapping so multi-line content displays properly
    cell_g.alignment = Alignment(wrap_text=True, vertical="top")
    cell_h.alignment = Alignment(wrap_text=True, vertical="top")

    workbook.save(file_path)
    workbook.close()


def ensure_headers(file_path: str) -> None:
    """
    Ensures that columns G and H have proper headers in row 1.
    Only writes headers if they are currently empty.

    Parameters
    ----------
    file_path : str
        Path to the Excel (.xlsx) file.
    """
    workbook = load_workbook(file_path)
    sheet = workbook.active

    # Header styling to match existing headers
    header_font = Font(bold=True, size=11)
    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    header_font_white = Font(bold=True, size=11, color="FFFFFF")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Column G header
    cell_g = sheet.cell(row=1, column=COL_INPUT_TYPES)
    if cell_g.value is None or str(cell_g.value).strip() == "":
        cell_g.value = "Singlish input types covered"
        cell_g.font = header_font_white
        cell_g.fill = header_fill
        cell_g.alignment = header_alignment
        cell_g.border = thin_border
        # Set column width
        sheet.column_dimensions["G"].width = 35

    # Column H header
    cell_h = sheet.cell(row=1, column=COL_EVIDENCE)
    if cell_h.value is None or str(cell_h.value).strip() == "":
        cell_h.value = "Evidence or rationale for the input type covered"
        cell_h.font = header_font_white
        cell_h.fill = header_fill
        cell_h.alignment = header_alignment
        cell_h.border = thin_border
        # Set column width
        sheet.column_dimensions["H"].width = 55

    workbook.save(file_path)
    workbook.close()


def get_total_test_count(file_path: str) -> int:
    """
    Returns the total number of test case rows in the Excel file.

    Parameters
    ----------
    file_path : str
        Path to the Excel (.xlsx) file.

    Returns
    -------
    int
        Number of data rows (excluding the header).
    """
    workbook = load_workbook(file_path)
    sheet = workbook.active
    count = sheet.max_row - (DATA_START_ROW - 1)
    workbook.close()
    return max(count, 0)
