"""
main.py - Entry Point
======================
Orchestrates the test automation workflow:
1. Parse command-line arguments (Excel file path)
2. Read test cases from Excel
3. Launch the browser
4. Run each test case through the transliteration website
5. Compare actual output with expected output
6. Write results (Actual Output + PASS/FAIL) back to Excel
7. Print a summary report

Usage
-----
    python main.py --excel "test_cases.xlsx"
    python main.py --excel "path/to/your/test_file.xlsx"
"""

import argparse
import os
import sys

# Fix Windows terminal encoding — allows printing Sinhala Unicode characters
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

from excel_utils import read_test_cases, write_result, write_classification, ensure_headers
from automation import TransliterationAutomation
from input_classifier import classify_input, format_classifications


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns
    -------
    argparse.Namespace
        Parsed arguments with 'excel' attribute.
    """
    parser = argparse.ArgumentParser(
        description="Singlish to Sinhala Transliteration Test Automation System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --excel "test_cases.xlsx"
  python main.py --excel "C:/path/to/tests.xlsx"
        """,
    )

    parser.add_argument(
        "--excel",
        type=str,
        required=True,
        help="Path to the Excel file containing test cases (.xlsx)",
    )

    return parser.parse_args()


def print_banner() -> None:
    """Print a styled banner at the start of execution."""
    banner = """
+----------------------------------------------------------+
|   Singlish -> Sinhala Transliteration Test System         |
|   Playwright + openpyxl Automation                        |
|   ITPM Assignment - IT23319110                            |
+----------------------------------------------------------+
    """
    print(banner)


def print_summary(results: list[dict]) -> None:
    """
    Print a formatted summary of all test results.

    Parameters
    ----------
    results : list[dict]
        List of result dictionaries with keys:
        tc_id, input_text, expected, actual, status
    """
    total = len(results)
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = total - passed

    print("\n" + "=" * 60)
    print("  TEST EXECUTION SUMMARY")
    print("=" * 60)
    print(f"  Total Test Cases  : {total}")
    print(f"  Passed            : {passed}")
    print(f"  Failed            : {failed}")
    print(f"  Pass Rate         : {(passed / total * 100) if total > 0 else 0:.1f}%")
    print("=" * 60)

    # Detailed results table
    print(f"\n{'TC ID':<10} {'Status':<8} {'Input':<25} {'Expected':<25} {'Actual':<25}")
    print("-" * 93)
    for r in results:
        status_icon = "[PASS]" if r["status"] == "PASS" else "[FAIL]"
        print(
            f"{r['tc_id']:<10} "
            f"{status_icon:<8} "
            f"{r['input_text'][:23]:<25} "
            f"{r['expected'][:23]:<25} "
            f"{r['actual'][:23]:<25}"
        )
    print()


def main() -> None:
    """Main execution flow."""
    # Step 0: Print banner
    print_banner()

    # Step 1: Parse CLI arguments
    args = parse_arguments()
    excel_path = args.excel

    # Step 2: Validate the Excel file exists
    if not os.path.isfile(excel_path):
        print(f"[ERROR] File not found: '{excel_path}'")
        print("   Please check the file path and try again.")
        sys.exit(1)

    if not excel_path.endswith(".xlsx"):
        print(f"[ERROR] File must be an .xlsx Excel file: '{excel_path}'")
        sys.exit(1)

    # Step 3: Read test cases from Excel
    print(f"[INFO] Reading test cases from: {excel_path}")
    test_cases = read_test_cases(excel_path)

    if not test_cases:
        print("[ERROR] No test cases found in the Excel file.")
        print("   Make sure the file has data starting from row 2.")
        sys.exit(1)

    print(f"   Found {len(test_cases)} test case(s).\n")

    # Step 3.5: Ensure columns G & H headers exist
    ensure_headers(excel_path)
    print("[INFO] Ensured columns G & H headers are present.\n")

    # Step 4: Run automation
    results = []

    # Use context manager to ensure browser is properly closed
    with TransliterationAutomation() as bot:

        for index, tc in enumerate(test_cases, start=1):
            tc_id = tc["tc_id"]
            input_text = tc["input_text"]
            expected = tc["expected"]
            row_number = tc["row_number"]

            print(f">> [{index}/{len(test_cases)}] Running TC: {tc_id}")
            print(f"   Input      : {input_text}")
            print(f"   Expected   : {expected}")

            try:
                # Run the transliteration
                actual_output = bot.transliterate(input_text)

                # Compare actual vs expected output
                if actual_output == expected:
                    status = "PASS"
                else:
                    status = "FAIL"

                print(f"   Actual     : {actual_output}")
                print(f"   Status     : {'[PASS]' if status == 'PASS' else '[FAIL]'}")

            except Exception as e:
                # If automation fails, mark as FAIL with error message
                actual_output = f"ERROR: {str(e)}"
                status = "FAIL"
                print(f"   [ERROR]    : {e}")

            # Step 5: Write result back to Excel immediately
            write_result(excel_path, row_number, actual_output, status)

            # Step 6: Classify the input and write to columns G & H
            classifications = classify_input(input_text)
            input_types_str, evidence_str = format_classifications(classifications)
            write_classification(excel_path, row_number, input_types_str, evidence_str)

            type_count = len(classifications)
            print(f"   [CLASSIFIED] {type_count} input type(s) identified")
            print(f"   [SAVED] Result + classification saved to Excel (Row {row_number})\n")

            # Store result for summary
            results.append({
                "tc_id": tc_id,
                "input_text": input_text,
                "expected": expected,
                "actual": actual_output,
                "status": status,
            })

    # Step 6: Print summary report
    print_summary(results)
    print(f"[INFO] Results have been saved to: {excel_path}")
    print("[DONE] Automation complete!")


if __name__ == "__main__":
    main()
