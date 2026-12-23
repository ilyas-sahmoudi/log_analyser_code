# Log Analyser

## About the project

This project analyzes SSH log files to spot login attempts on a server. It reads `auth.log` files, pulls out the important information and shows a small dashboard with the key results.

The goal is to find out:
- how many logins failed,
- where the attacks come from,
- which users were targeted,
- and which countries the attempts come from most often.

## Project structure

The project is split into 3 steps (a pipeline):
1. **Ingestion** (`ingestion/raw.py`): reads the log files (including `.gz` files).
2. **Process** (`process/`): extracts the events (failures, successes), finds the location of each IP and computes the statistics.
3. **Serving** (`serving/dashboard.py`): shows the dashboard in the terminal and saves it.

## What the program does

The program:
- reads the log files,
- detects failed and successful logins,
- spots invalid usernames,
- finds the country of each IP address,
- counts the results by country and by user,
- shows the statistics in the terminal.

## Example output

For example, the dashboard shows:
- the number of failed attempts by country,
- the number of successful logins by user,
- the number of failures with `invalid user`.

## Technologies

The project is written in Python with simple modules from the standard library, mainly:
- `re` to parse the log lines,
- `logging` to show info and error messages,
- `gzip` to read compressed files,
- `pathlib` to handle files and folders,
- `urllib` for geolocation (no external package).

## Data

The log files in the `data/` folder are a dataset provided by our professor for a course at ESISA. They are published here with his permission, so the project can be tested.

## How to run it

1. Make sure there is a `data` folder at the root of the project with an `auth.log` file in it.
2. Run the project:

```bash
python main.py
```
