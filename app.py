import os
import json
import threading
import time
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, make_response, jsonify
import scanner
import dorker
import config
import csv
from io import BytesIO, StringIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from logger import setup_logger

logger = setup_logger()
import uuid
import getpass
from datetime import datetime

SCAN_STATUS = {}

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Change this for production
app.config['SERVER_NAME'] = 'localhost:5000'

REPORTS_DIR = "reports"
if not os.path.exists(REPORTS_DIR):
    os.makedirs(REPORTS_DIR)

@app.route('/')
def index():
    # Calculate Dashboard Stats
    total_scans = 0
    total_findings = 0
    
    if os.path.exists(REPORTS_DIR):
        report_files = [f for f in os.listdir(REPORTS_DIR) if f.endswith('.json')]
        total_scans = len(report_files)
        
        for f in report_files:
            try:
                with open(os.path.join(REPORTS_DIR, f), 'r') as file:
                    data = json.load(file)
                    total_findings += len(data)
            except Exception:
                pass # Skip malformed files

    return render_template('index.html', total_scans=total_scans, total_findings=total_findings)

@app.route('/scan', methods=['POST'])
def scan():
    scan_type = request.form.get('scan_type')
    target = request.form.get('target')
    
    if not target:
        return jsonify({'error': 'Target is required'}), 400

    scan_id = str(uuid.uuid4())
    SCAN_STATUS[scan_id] = {
        'status': 'queued',
        'progress': 0,
        'message': 'Initializing...',
        'findings': 0
    }

    thread = threading.Thread(target=run_scan_background, args=(scan_id, scan_type, target))
    thread.start()
    
    return jsonify({'scan_id': scan_id, 'status': 'started'})

@app.route('/status/<scan_id>')
def scan_status(scan_id):
    status = SCAN_STATUS.get(scan_id)
    if not status:
        return jsonify({'error': 'Scan ID not found'}), 404
    return jsonify(status)

def run_scan_background(scan_id, scan_type, target):
    with app.app_context():
        logger.info(f"Started {scan_type} scan for {target}")
        
        def progress_callback(progress, message):
            if scan_id in SCAN_STATUS:
                SCAN_STATUS[scan_id]['progress'] = progress
                SCAN_STATUS[scan_id]['message'] = message

        try:
            SCAN_STATUS[scan_id]['status'] = 'running'
            
            if scan_type == 'crawl':
                # Default depth is 2 for now, could be made configurable in UI later
                depth = 2
                results = scanner.crawl_and_scan(target, depth=depth, progress_callback=progress_callback)
            elif scan_type == 'dork':
                results = dorker.perform_dork_scan(target, progress_callback=progress_callback)
            else:
                results = []

            SCAN_STATUS[scan_id]['findings'] = len(results)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_filename = f"scan_{timestamp}.json"
            report_path = os.path.join(REPORTS_DIR, report_filename)
            
            with open(report_path, 'w') as f:
                json.dump(results, f, indent=4)
                
            logger.info(f"Completed {scan_type} scan for {target}. Found {len(results)} items.")
            
            SCAN_STATUS[scan_id]['status'] = 'completed'
            SCAN_STATUS[scan_id]['message'] = 'Scan completed successfully.'
            SCAN_STATUS[scan_id]['report_url'] = url_for('report', filename=report_filename)

        except Exception as e:
            logger.error(f"Scan failed for {target}: {str(e)}")
            SCAN_STATUS[scan_id]['status'] = 'failed'
            SCAN_STATUS[scan_id]['message'] = f"Error: {str(e)}"

@app.route('/history')
def history():
    reports = []
    for filename in sorted(os.listdir(REPORTS_DIR), reverse=True):
        if filename.endswith(".json"):
            filepath = os.path.join(REPORTS_DIR, filename)
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                    item_count = len(data)
            except:
                item_count = "Error"
            
            reports.append({
                "filename": filename,
                "timestamp": filename.replace("scan_", "").replace(".json", ""),
                "item_count": item_count
            })
    return render_template('history.html', reports=reports)

@app.route('/report/<filename>')
def report(filename):
    filepath = os.path.join(REPORTS_DIR, filename)
    if not os.path.exists(filepath):
        flash('Report not found', 'error')
        return redirect(url_for('history'))
    
    with open(filepath, 'r') as f:
        items = json.load(f)
    
    return render_template('report.html', filename=filename, items=items)

@app.route('/logs')
def view_logs():
    log_content = ""
    if os.path.exists(config.LOG_FILE):
        with open(config.LOG_FILE, 'r') as f:
            log_content = f.read()
    return render_template('logs.html', log_content=log_content)

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'POST':
        action = request.form.get('action')
        pattern = request.form.get('pattern')
        
        current_patterns = config.load_patterns()
        
        if action == 'add' and pattern:
            if pattern not in current_patterns:
                current_patterns.append(pattern)
                config.save_patterns(current_patterns)
                flash(f'Pattern "{pattern}" added.', 'success')
            else:
                flash('Pattern already exists.', 'warning')
        elif action == 'remove' and pattern:
            if pattern in current_patterns:
                current_patterns.remove(pattern)
                config.save_patterns(current_patterns)
                flash(f'Pattern "{pattern}" removed.', 'success')
        
        return redirect(url_for('settings'))
    
    patterns = config.load_patterns()
    return render_template('settings.html', patterns=patterns)

@app.route('/export/<format>/<filename>')
def export_report(format, filename):
    filepath = os.path.join(REPORTS_DIR, filename)
    if not os.path.exists(filepath):
        flash('Report not found', 'error')
        return redirect(url_for('history'))
    
    with open(filepath, 'r') as f:
        items = json.load(f)
    
    if format == 'csv':
        # Generate CSV
        si = StringIO()
        writer = csv.writer(si)
        writer.writerow(['URL', 'Pattern', 'Match', 'Timestamp'])
        for item in items:
            writer.writerow([item['url'], item['pattern'], item['match'], item['timestamp']])
        
        output = make_response(si.getvalue())
        output.headers["Content-Disposition"] = f"attachment; filename={filename.replace('.json', '.csv')}"
        output.headers["Content-type"] = "text/csv"
        return output
    
    elif format == 'pdf':
        # Generate PDF
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Title
        title = Paragraph(f"<b>CUI Scan Report: {filename}</b>", styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        # Table
        data = [['URL', 'Pattern', 'Match', 'Timestamp']]
        for item in items:
            data.append([
                Paragraph(item['url'][:50] + '...' if len(item['url']) > 50 else item['url'], styles['Normal']),
                item['pattern'][:30],
                item['match'][:30],
                item['timestamp']
            ])
        
        table = Table(data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1.2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        
        doc.build(elements)
        buffer.seek(0)
        
        return send_file(buffer, as_attachment=True, download_name=filename.replace('.json', '.pdf'), mimetype='application/pdf')
    
    else:
        flash('Invalid export format', 'error')
        return redirect(url_for('report', filename=filename))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
