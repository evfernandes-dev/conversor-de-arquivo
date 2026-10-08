
# File Converter

A desktop application developed in Python to convert files between different data formats quickly and easily.

## Features

- Conversion between Excel, CSV, JSON, and TSV
- File selection through a graphical user interface
- Output format selection
- Option to choose where the converted file will be saved
- Clean, dark-themed, and user-friendly interface
- Confirmation messages and error handling

## Supported Formats

| Format | Extension |
|--------|-----------|
| Excel | `.xlsx` |
| CSV | `.csv` |
| JSON | `.json` |
| TSV | `.tsv` |

## Technologies Used

- Python
- pandas
- openpyxl
- tkinter

> `tkinter` is usually included with Python installations on Windows.

## Requirements

Before getting started, install:

- Python 3.10 or higher
- Visual Studio Code
- Python extension for VS Code

## How to Run on Windows

Clone the repository:

```bash
git clone https://github.com/SEU-USUARIO/conversor-de-arquivo.git
```

Navigate to the project directory:

```bash
cd conversor-de-arquivo
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment in PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

## How to Run on Linux or macOS

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Run the application:

```bash
python3 app.py
```

## How to Use

1. Click **Select File**.
2. Choose the file you want to convert.
3. Select the output format.
4. Click **Convert File**.
5. Choose the destination folder and filename.
6. Wait for the confirmation message.

## Project Structure

```text
conversor-de-arquivo/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Dependencies

The main dependencies are listed in `requirements.txt`:

```text
pandas
openpyxl
```

## Project Purpose

This project was created to practice Python development, data manipulation using pandas, file format conversion, and graphical user interface development with tkinter.

## Author

Developed by **Emanuel Vítor Fernandes Nascimento**.

[GitHub](https://github.com/emanuelvitorfn7-gif)
