# CUI Web Scanner 🔍

A comprehensive Python-based web application for scanning websites to detect Controlled Unclassified Information (CUI) markings, designed to meet NIST 800-171 compliance requirements for monitoring and reporting.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.0+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 📋 Table of Contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [API Endpoints](#api-endpoints)
- [Compliance](#compliance)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

### Core Scanning Capabilities
- **🕷️ Web Crawling**: Recursively crawls websites up to a specified depth to discover CUI markings
- **🔎 Google Dorking**: Performs targeted Google searches (e.g., `site:domain.com "CUI"`) to find indexed CUI documents
- **🎯 CUI Detection**: Uses configurable regex patterns to identify common CUI markings including:
  - "CUI"
  - "FOUO" (For Official Use Only)
  - "Distribution Statement"
  - Custom patterns (user-configurable)

### Web Dashboard
- **📊 Real-time Dashboard**: View scan statistics, total findings, and active scan progress
- **⚡ Live Progress Tracking**: Monitor active scans with real-time progress updates
- **📈 Scan History**: Browse and review all previous scan reports
- **📄 Report Viewing**: Detailed view of findings with URL, pattern, match, and timestamp

### Export & Reporting
- **📥 Multiple Export Formats**: Export reports to CSV or PDF
- **📝 JSON Reports**: All scan results stored in structured JSON format
- **🕐 Timestamped Reports**: Automatic timestamping for audit trail

### Security & Compliance
- **📋 Audit Logging**: Comprehensive logging of all actions with timestamps and user attribution
- **⏱️ Rate Limiting**: Configurable delay between requests (default: 0.5s) to avoid overwhelming servers
- **🔄 Retry Logic**: Automatic retry with exponential backoff for failed requests (up to 3 attempts)
- **🔒 NIST 800-171 Compliant**: Designed to meet monitoring requirements

### Customization
- **⚙️ Settings Management**: Web-based interface to add/remove CUI search patterns
- **💾 Persistent Configuration**: Pattern settings saved to `patterns.json`
- **🎨 Modern UI**: Clean, responsive web interface built with Flask

## 📸 Screenshots

### Dashboard
The main dashboard displays scan statistics and allows you to initiate new scans:
- Total scans performed
- Total CUI findings across all scans
- Quick scan options (Web Crawl or Google Dork)

### Scan Reports
Detailed reports showing:
- URL where CUI was found
- Pattern that matched
- Exact match text
- Timestamp of discovery

### Settings
Configure custom CUI patterns to match your organization's specific requirements.

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Git

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/ginsko3/cui_scanner.git
   cd cui_scanner
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   ```

3. **Activate the virtual environment**
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 💻 Usage

### Web UI (Recommended)

1. **Start the Flask application**
   ```bash
   python app.py
   ```

2. **Open your browser**
   Navigate to `http://localhost:5000`

3. **Perform a scan**
   - Enter a target URL or domain
   - Choose scan type:
     - **Web Crawl**: Recursively crawls the website
     - **Google Dork**: Searches Google's index for CUI
   - Click "Start Scan"
   - Monitor real-time progress
   - View results when complete

4. **View scan history**
   - Navigate to "History" to see all previous scans
   - Click on any report to view details
   - Export reports to CSV or PDF

### CLI (Legacy/Automation)

For automated scanning or integration with other tools:

```bash
python scanner.py --url <TARGET_URL> --depth <DEPTH>
```

**Example:**
```bash
python scanner.py --url https://example.com --depth 2
```

## ⚙️ Configuration

### CUI Patterns

Customize CUI detection patterns through the web UI:

1. Navigate to **Settings** page
2. Add new patterns using the input field
3. Remove unwanted patterns by clicking the remove button
4. All changes are automatically saved to `patterns.json`

**Manual Configuration:**
You can also directly edit `patterns.json`:
```json
[
  "CUI",
  "FOUO",
  "Distribution Statement",
  "Your Custom Pattern"
]
```

### Rate Limiting

Adjust the delay between requests in `scanner.py`:
```python
time.sleep(0.5)  # Modify this value (in seconds)
```

### Scan Depth

For web crawls, the default depth is 2. Modify in `app.py` or add UI controls:
```python
depth = 2  # Adjust as needed
```

## 🔌 API Endpoints

The application provides several REST endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main dashboard |
| `/scan` | POST | Initiate a new scan |
| `/status/<scan_id>` | GET | Get real-time scan status |
| `/history` | GET | View all scan reports |
| `/report/<filename>` | GET | View specific report |
| `/export/<format>/<filename>` | GET | Export report (csv/pdf) |
| `/settings` | GET/POST | Manage CUI patterns |
| `/logs` | GET | View audit logs |

### Example API Usage

**Start a scan:**
```bash
curl -X POST http://localhost:5000/scan \
  -d "scan_type=crawl&target=https://example.com"
```

**Check scan status:**
```bash
curl http://localhost:5000/status/<scan_id>
```

## 📜 Compliance

This tool is designed to help organizations meet **NIST 800-171** requirements for monitoring and controlling CUI:

- **3.13.1**: Monitor, control, and protect organizational communications at the external boundaries
- **3.13.2**: Employ architectural designs, software development techniques, and systems engineering principles
- **Audit Requirements**: All scans are logged with timestamps and user attribution

### Audit Logging

All activities are logged to `cui_scanner_audit.log` with:
- Timestamp
- User (system user running the scan)
- Action performed
- Results

## 📁 Project Structure

```
cui_scanner/
├── app.py                    # Main Flask application
├── scanner.py                # Web crawling and CUI detection logic
├── dorker.py                 # Google dorking functionality
├── config.py                 # Configuration management
├── logger.py                 # Audit logging setup
├── requirements.txt          # Python dependencies
├── patterns.json             # CUI search patterns (configurable)
├── cui_scanner_audit.log     # Audit log file
├── templates/                # HTML templates
│   ├── index.html           # Dashboard
│   ├── history.html         # Scan history
│   ├── report.html          # Report viewer
│   ├── settings.html        # Settings page
│   └── logs.html            # Log viewer
└── reports/                  # Scan reports (JSON)
```

## 🔧 Development

### Running Tests

```bash
python test_server.py
```

### Debug Mode

The application runs in debug mode by default. For production:

```python
# In app.py
app.run(debug=False, host='0.0.0.0', port=5000)
```

### Adding New Features

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes:

1. Open an issue first to discuss what you would like to change
2. Update tests as appropriate
3. Update documentation

## 📅 Scheduling Scans

### Using Cron (Linux/macOS)

To run automated scans monthly:

```bash
crontab -e
```

Add the following line:
```bash
0 0 1 * * /absolute/path/to/venv/bin/python /absolute/path/to/scanner.py --url <URL>
```

### Using Task Scheduler (Windows)

1. Open Task Scheduler
2. Create a new task
3. Set trigger to monthly
4. Set action to run `python.exe` with arguments pointing to `scanner.py`

## ⚠️ Disclaimer

This tool is designed for authorized security assessments and compliance monitoring only. Users are responsible for:

- Obtaining proper authorization before scanning any websites
- Complying with applicable laws and regulations
- Respecting robots.txt and website terms of service
- Using appropriate rate limiting to avoid service disruption

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [Flask](https://flask.palletsprojects.com/)
- Uses [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) for HTML parsing
- PDF generation powered by [ReportLab](https://www.reportlab.com/)

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Made with ❤️ for NIST 800-171 compliance**
