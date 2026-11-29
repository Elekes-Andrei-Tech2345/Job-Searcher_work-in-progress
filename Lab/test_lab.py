import http.server
import socketserver
import os

PORT = 8000
HTML_CONTENT = """
<!DOCTYPE html>
<html>
<head>
    <title>Mock Job Board Lab Environment</title>
</head>
<body>
    <h1>Testing Sandbox Engine v1.0</h1>
    
    <!-- INDEED DATA MATRIX SCHEMA SIMULATION -->
    <div class="test-card-indeed">
        <h2>Senior Software Engineer Listing</h2>
        <p>Location: Budapest</p>
        <script type="text/javascript">
            window._initialData = {
                "jobKey": "abc12345xyz",
                "companyName": "Matusz-Vad Zrt.",
                "logoAltText": "Matusz-Vad Zrt. logo"
            };
        </script>
    </div>

    <!-- PROFESSION.HU DOM SCHEMA SIMULATION -->
    <div class="dsx-card__body">
        <div class="dsx-job-card-compact-header">
            <a class="job-link" href="https://profession.hu">FoxPost Kft. Application Hub</a>
        </div>
    </div>
</body>
</html>
"""

class MockHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_CONTENT.encode("utf-8"))

if __name__ == "__main__":
    print(f"🔬 Launching Local Testing Lab on http://localhost:{PORT}")
    print("[*] Keep this terminal open! Press Ctrl+C to shut down the server.")
    with socketserver.TCPServer(("", PORT), MockHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n♻️ Test server closed safely.")
