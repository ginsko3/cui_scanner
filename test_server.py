from http.server import SimpleHTTPRequestHandler, HTTPServer
import threading

HTML_CONTENT = """
<html>
<head><title>Test Page</title></head>
<body>
    <h1>Welcome to the test page</h1>
    <p>This is a normal paragraph.</p>
    <p>This paragraph contains Controlled Unclassified Information.</p>
    <p>Another one with DISTRIBUTION STATEMENT A.</p>
    <a href="/page2">Link to Page 2</a>
</body>
</html>
"""

HTML_CONTENT_2 = """
<html>
<head><title>Page 2</title></head>
<body>
    <h1>Page 2</h1>
    <p>Nothing to see here.</p>
    <p>Wait, here is some FOUO data.</p>
</body>
</html>
"""

class TestHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode())
        elif self.path == '/page2':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML_CONTENT_2.encode())
        else:
            self.send_response(404)
            self.end_headers()

def run_server():
    server = HTTPServer(('localhost', 8000), TestHandler)
    print("Starting test server on port 8000...")
    server.serve_forever()

if __name__ == "__main__":
    run_server()
