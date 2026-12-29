"""Local fallback for browsers that do not open HTML files directly."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import shutil
PAGE=Path(__file__).with_name('Prism.html')
class StudioHandler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path not in ('/','/Prism.html'):return self.send_error(404)
  if self.headers.get('Host')!=f'127.0.0.1:{self.server.server_port}':return self.send_error(403)
  self.send_response(200)
  self.send_header('Content-Type','text/html; charset=utf-8')
  self.send_header('Content-Length',str(PAGE.stat().st_size))
  self.send_header('X-Content-Type-Options','nosniff')
  self.send_header('X-Frame-Options','DENY')
  self.end_headers()
  with PAGE.open('rb') as f:shutil.copyfileobj(f,self.wfile)
if __name__=='__main__':
 with ThreadingHTTPServer(('127.0.0.1',0),StudioHandler) as server:
  print(f'http://127.0.0.1:{server.server_port}/',flush=True)
  try:server.serve_forever()
  except KeyboardInterrupt:pass
