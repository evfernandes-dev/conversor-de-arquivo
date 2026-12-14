# File Converter

Preview and convert XLSX, CSV, JSON and TSV files on your desktop.
CSV and TSV columns containing IDs like `00123` stay as text in JSON.

## Run

Use Python 3.10 or later with Tkinter. From the repository root on Linux or macOS,
run the following commands. On Windows, activate with `.venv\Scripts\activate.bat`
in Command Prompt.

```bash
cd conversor-arquivos
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Run `python -m unittest` in the same directory to check round trips through JSON.

[Usage guide](conversor-arquivos/README.md)
