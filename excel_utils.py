"""
excel_utils.py - Excel File Utilities
=======================================
Handles all Excel read/write operations using the openpyxl library.
- read_test_cases()  : Reads test cases from the Excel file
- write_result()     : Writes the actual output and status for a single test case
"""

from openpyxl import load_workbook
from config import (
    COL_TC_ID,
    COL_INPUT_LENGTH,
    COL_INPUT,
    COL_EXPECTED,
    COL_ACTUAL,
    COL_STATUS,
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
