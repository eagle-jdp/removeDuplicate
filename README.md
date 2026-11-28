# removeDuplicate Utility

Cleans instrument CSV files (raw data or enriched model/prediction files) by:

1. **Removing duplicate records**: rows with the same `Date` (the first one is kept).
2. **Removing weekend records**: rows whose `Date` falls on a Saturday or Sunday.
3. **Reporting missing records**: gaps of more than 4 calendar days between consecutive trading days are written to the log.

The cleaned files are written to `output/`, and a report of everything removed or missing is written to the log file.

---

## 1. Prerequisites

| Requirement | Version |
|-------------|---------|
| Python      | **3.12** (run inside a virtual environment) |
| pandas      | `>=2.2.3,<3.0` (see `requirements.txt`) |
| numpy       | `>=2.0,<3.0` |

> **Why pandas is kept below 3.0:** the script puts a time-difference value (a Timedelta) into a float column (line 60). pandas 2.x only warns about this, but pandas 3.x stops with an error. Don't upgrade pandas past 2.x until the script is fixed.

We recommend running the utility inside a **Python 3.12 virtual environment (venv)**. That keeps its dependencies separate from the system Python and from other projects.

---

## 2. Install Python 3.12 (skip if already installed)

### Check whether Python 3.12 is installed

| OS | Command | Expected |
|----|---------|----------|
| Ubuntu | `python3.12 --version` | `Python 3.12.x` |
| Windows | `py -3.12 --version` | `Python 3.12.x` |

If the command is not found, install Python 3.12 as shown below.

### Ubuntu

**Ubuntu 24.04** (Python 3.12 is the default):

```bash
sudo apt update
sudo apt install -y python3.12 python3.12-venv
```

**Ubuntu 22.04 / 20.04** (Python 3.12 comes from the deadsnakes PPA):

```bash
sudo apt update
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python3.12 python3.12-venv
```

> Do **not** change the system `python3` link to point at 3.12. Ubuntu system tools depend on the default version. Always call `python3.12` directly, or use the venv.

Verify:

```bash
python3.12 --version
```

### Windows

**Option A: winget** (Windows 10/11):

```powershell
winget install -e --id Python.Python.3.12
```

**Option B: installer**

1. Download the **Python 3.12 Windows installer (64-bit)** from https://www.python.org/downloads/windows/
2. Run it and tick:
   - **"Add python.exe to PATH"**
   - **"Use admin privileges when installing py.exe"** (installs the `py` launcher)
3. Click **Install Now**.

Close and reopen the terminal, then verify:

```powershell
py -3.12 --version
```

---

## 3. Create and activate the virtual environment

Run these commands **once**, from inside the `removeDuplicate` folder.

### Ubuntu

```bash
cd removeDuplicate
python3.12 -m venv .venv            # create the venv
source .venv/bin/activate           # activate it
```

### Windows: Command Prompt

```bat
cd removeDuplicate
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
```

### Windows: PowerShell

```powershell
cd removeDuplicate
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

> If PowerShell reports *"running scripts is disabled on this system"*, allow scripts for the **current session only**, then activate again:
>
> ```powershell
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
> .venv\Scripts\Activate.ps1
> ```
>
> This setting is reset when the window closes. Don't change the machine-wide policy.

### Confirm the venv is active

Once activated, the prompt starts with `(.venv)`. Check the version:

```bash
python --version        # must show Python 3.12.x
```

> Once the venv is active, use `python` and `pip` (not `python3` / `py`). They automatically point to the venv's Python 3.12.

---

## 4. Install the dependencies

With the venv **active**:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Check for missing dependencies

```bash
python -c "import pandas, numpy; print('pandas', pandas.__version__, '| numpy', numpy.__version__)"
```

- If it prints the versions, everything is installed.
- If it shows `ModuleNotFoundError`, run `pip install -r requirements.txt` again, and check that the prompt shows `(.venv)`.

To see everything installed in the venv:

```bash
pip list
```

---

## 5. Folder layout

```
removeDuplicate/
├── removeDuplicate.py      # The script
├── requirements.txt        # Python dependencies
├── README.md
├── .gitignore
├── dirFiles/               # Put the input CSV files here (e.g. CL_predictions.csv, CHF_predictions.csv ...)
├── output/                 # Cleaned files are written here (created automatically)
├── removeDup_report.log    # Report of the last run (created automatically)
└── .venv/                  # Virtual environment (created in step 3)
```

> **Data files are not stored in git.** `dirFiles/` is committed empty; copy the input CSV files into it before running. `output/`, `*.log`, `.venv/` and the contents of `dirFiles/` are excluded by `.gitignore`.

---

## 6. Input file requirements

- Put **only** the CSV files to be processed in the input folder. **Every file** in that folder is processed; any non-CSV file will cause the run to fail.
- Each file must have a header row containing a **date column** named `Date`, `date` or `DATE` (any capitalisation). Values are in MM/DD/YYYY format (e.g. `01/02/2018`). The original column name is kept in the output. Files without a date column are skipped and reported in the console and the log.
- The part of the file name **before the first `_`** is used as the instrument code in the log (e.g. `CL_predictions.csv` → `CL`, `CHF_predictions.csv` → `CHF`).
- Rows should be sorted by `Date` in ascending order, otherwise the missing-records check gives incorrect results.

---

## 7. How to run

> **Activate the venv first (step 3) and run from inside the `removeDuplicate` folder.** The `output/` folder and the log file are created in the current working directory.

### Syntax

```bash
python removeDuplicate.py <input_directory> <log_file_name> [-m {info,warn,error}]
```

| Argument          | Required | Description |
|-------------------|----------|-------------|
| `input_directory` | Yes      | Folder containing the CSV files to clean (e.g. `dirFiles`). |
| `log_file_name`   | Yes      | Name of the report file (e.g. `removeDup_report.log`). |
| `-m`, `--mode`    | No       | Log level: `info` (default), `warn` or `error`. **Use `info`**; the report is written at INFO level, so `warn`/`error` produce an empty log. |

### Examples

Ubuntu:

```bash
cd removeDuplicate
source .venv/bin/activate
python removeDuplicate.py dirFiles removeDup_report.log
```

Windows (Command Prompt):

```bat
cd removeDuplicate
.venv\Scripts\activate.bat
python removeDuplicate.py dirFiles removeDup_report.log
```

Clean the raw data files in `withDupRecords` instead:

```bash
python removeDuplicate.py withDupRecords removeDup_report.log
```

Show help:

```bash
python removeDuplicate.py -h
```

### Expected console output

```
Copy records script is initiated...!

Entered in to remove_Duplicates function......! Namespace(dirFiles='dirFiles', LogFile='removeDup_report.log', mode='info')

 Current running instrument.........  CL
 ...
*********** Removed all the duplicate and weekend records successfully. Please check log file **********
```

### Deactivate the venv when finished

```bash
deactivate
```

Next time, skip steps 2–4: just `cd removeDuplicate`, activate the venv (step 3) and run.

---

## 8. Output

### Cleaned files: `output/<same file name>.csv`

Same columns as the input, plus these added columns:

| Column       | Description |
|--------------|-------------|
| `index`      | Original row position in the input file. |
| `weekday`    | Day of week (0 = Monday … 4 = Friday). |
| `ID`         | New sequential row number starting at 1 (overwrites any existing `ID` column). |
| `no_of_days` | Calendar days since the previous row (0 for the first row). |

### Log file: `<log_file_name>`

For each instrument, the log lists:

- duplicate rows that were removed (prints `Empty DataFrame` if none),
- weekend dates that were removed (prints `Series([] ...)` if none),
- missing record ranges, for example:

```
*************Duplicate, Weekend and missing records for Instrument CL ******************
Missing records between: 11/23/1983 to 11/28/1983 --> 4.0 Records
```

> A 4-day gap is commonly a market holiday (e.g. Thanksgiving, Christmas). Review the gaps before treating them as data errors.

---

## 9. Important notes

- **Files are overwritten.** Files in `output/` with the same name, and the log file, are replaced on every run. Back them up first if you need to keep them.
- **The log file is always written to the current folder.** Only the file name part of `log_file_name` is used; a directory path such as `C:\reports\removeDup_report.log` is ignored and the log is created as `removeDup_report.log` in the current folder.
- The input files are **not** modified.
- pandas prints `SettingWithCopyWarning` / `FutureWarning` messages on the console during the run. They do not affect the output and can be ignored.

---

## 10. Troubleshooting

| Error / symptom | Cause | Fix |
|-----------------|-------|-----|
| `python3.12: command not found` / `py -3.12` not found | Python 3.12 not installed | Follow step 2 |
| `E: Unable to locate package python3.12` (Ubuntu) | Ubuntu 22.04/20.04 without the deadsnakes PPA (check with `lsb_release -ds`) | Run the **Ubuntu 22.04 / 20.04** commands in step 2 (adds `ppa:deadsnakes/ppa`) |
| `The virtual environment was not created successfully because ensurepip is not available` (Ubuntu) | `python3.12-venv` package missing | `sudo apt install python3.12-venv`, delete `.venv`, repeat step 3 |
| `running scripts is disabled on this system` (PowerShell) | Execution policy | Use the session-only `Set-ExecutionPolicy` command in step 3 |
| `python --version` does not show 3.12 | venv not active, or created with another Python | Activate the venv; if still wrong, delete `.venv` and recreate it with `python3.12` / `py -3.12` |
| `ModuleNotFoundError: No module named 'pandas'` | Dependencies not installed in the active venv | Activate the venv, then `pip install -r requirements.txt` |
| `TypeError: Invalid value ... for dtype float64` | pandas 3.x installed | `pip install -r requirements.txt` (reinstalls pandas `<3.0`) |
| `FileNotFoundError` for the input directory | Wrong path or wrong working folder | `cd` into `removeDuplicate` or pass the full path to the input folder |
| `Skipping <file>: no 'Date' column found.` | That file's header has no `Date`/`date` column | Check the CSV header row; the other files are still processed |
| `UnicodeDecodeError` / `ParserError` | A non-CSV file (e.g. `.xlsx`, `.zip`) is in the input folder | Remove non-CSV files from the input folder |
| Log file is empty | Run with `-m warn` or `-m error` | Run with the default mode (`info`) |
