# Linux System Monitor

A dependency-free, local web dashboard for monitoring a Linux computer. It reads standard Linux system files and shows live usage in the browser—no data is sent to a third party.

![License](https://img.shields.io/badge/license-MIT-56d5ba)

## Features

- CPU usage
- Memory and swap usage
- Mounted-disk usage
- Top running processes
- Per-interface network totals
- Temperature sensors, when exposed by Linux

## Requirements

- Linux with `/proc` and `/sys` available
- Python 3.8 or later
- A modern web browser

## Run locally

```bash
python3 app.py
```

Then open [http://localhost:8000](http://localhost:8000) in your browser. The dashboard refreshes every two seconds.

Press `Ctrl+C` in the terminal to stop the server.

## Run the terminal version

```bash
chmod +x monitor.sh
./monitor.sh
```

Pass a refresh interval in seconds if desired:

```bash
./monitor.sh 5
```

The project relies on standard Linux interfaces and common command-line tools: `/proc`, `/sys`, `free`, `df`, and `ps`. Temperature output depends on whether the operating system exposes readable thermal zones; on virtual machines this may be unavailable.

## Publish to GitHub

Create an empty repository named `linux-system-monitor` on GitHub, then run the following from this project folder. Replace `YOUR-USERNAME` with your GitHub username:

```bash
git init
git add .
git commit -m "Initial commit: Linux system monitor"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/linux-system-monitor.git
git push -u origin main
```

GitHub Actions will automatically validate the Python and Bash syntax on each push and pull request.

## Project structure

```text
├── app.py             # Local HTTP server and Linux statistics API
├── index.html         # Dashboard markup
├── app.js             # Live dashboard updates
├── style.css          # Responsive styles
├── monitor.sh         # Optional terminal dashboard
└── .github/workflows  # GitHub Actions validation
```
