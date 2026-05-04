# 🔤 Singlish → Sinhala Transliteration Test Automation System

> **Student ID:** IT23319110  
> **Module:** ITPM  
> **Semester:** Y3S2  

An automated test system built with **Python**, **Playwright**, and **openpyxl** that tests Singlish-to-Sinhala transliteration on [pixelssuite.com/chat-translator](https://www.pixelssuite.com/chat-translator).

---

## Project Structure

```
IT23319110/
├── main.py              # Entry point with CLI support
├── automation.py        # Playwright browser automation logic
├── excel_utils.py       # Excel read/write operations (openpyxl)
├── config.py            # All configurable constants
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

---

## 🛠️ Prerequisites

- **Python 3.10+** installed  
- **pip** (Python package manager)  
- **Google Chrome** or **Chromium** browser  

---

## 🚀 Setup & Installation

### 1. Clone or navigate to the project directory

```bash
cd IT23319110
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
```

Activate it:

- **Windows (PowerShell):**
  ```bash
  .\venv\Scripts\Activate.ps1
  ```
- **Windows (CMD):**
  ```bash
  venv\Scripts\activate.bat
  ```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright browsers

```bash
playwright install chromium
```

---

## How to Run

```bash
python main.py --excel "path/to/your/test_cases.xlsx"
```

---

## 📊 Excel File Format

Your Excel file must have these columns (starting from Row 1 as the header):

| Column A | Column B | Column C | Column D | Column E | Column F |
|----------|----------|----------|----------|----------|----------|
| **TC ID** | **Input Length Type** | **Input (Singlish)** | **Expected Output (Sinhala)** | **Actual Output** | **Status** |
| TC001 | S | ayubowan | අයුබෝවන් | *(auto-filled)* | *(auto-filled)* |
| TC002 | M | kohomada | කොහොමද | *(auto-filled)* | *(auto-filled)* |

- **Input Length Type**: `S` (Short), `M` (Medium), `L` (Long)  
- **Actual Output** and **Status** are filled automatically by the system  

---

## ⚙️ Configuration

All configurable values are in `config.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `HEADLESS` | `False` | Run browser without GUI |
| `TYPING_DELAY` | `50` ms | Delay between keystrokes |
| `POST_CLICK_WAIT` | `3000` ms | Wait after clicking Transliterate |
| `MAX_RETRIES` | `3` | Retry count for empty output |
| `SLOW_MO` | `100` ms | Slow down all browser operations |

---

## 🔍 How It Works

1. **Read** test cases from the Excel file  
2. **Launch** a Chromium browser via Playwright  
3. **For each test case:**
   - Clear the input textarea  
   - Type the Singlish text (with simulated human typing)  
   - Click the "Transliterate" button  
   - Wait and capture the Sinhala output  
   - Compare with expected output → **PASS** or **FAIL**  
   - Write results back to Excel  
4. **Print** a summary report in the terminal  
5. **Close** the browser  

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Browser doesn't open | Run `playwright install chromium` |
| Selectors not working | Inspect the website and update selectors in `config.py` |
| Slow performance | Increase `POST_CLICK_WAIT` and `OUTPUT_WAIT_TIMEOUT` in `config.py` |
| Excel file error | Ensure the file is `.xlsx` format and not open in Excel |

---

## 📝 Notes

- The browser opens in **visible mode** by default so you can observe the automation  
- Set `HEADLESS = True` in `config.py` to run silently  
- Results are saved to the Excel file **after each test case** (not at the end)  
- If the website changes its layout, update the CSS selectors in `config.py`  
