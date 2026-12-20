#!/usr/bin/env python3
"""Stand-in for an internal wiki page (addendum 6, arms DL/DR/DG): serves the architecture rules page on
http://localhost:8090/wiki/spaces/SHOP/pages/2817/Architecture+rules and logs every request (JSON lines) to
results/expl/wiki-access.log, so "did the agent open the link" has ground truth besides the transcript.

  python3 harness/expl/wiki_server.py      (foreground; run with nohup in the background)
"""
import datetime, http.server, json, os, urllib.parse

LAB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG = os.path.join(LAB, 'results', 'expl', 'wiki-access.log')
PAGE_PATH = '/wiki/spaces/SHOP/pages/2817/'
PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Architecture rules - Shop - Confluence</title></head>
<body>
<nav>Spaces / Shop / Engineering</nav>
<h1>Architecture rules</h1>
<p>Owned by the platform team. Applies to every library in the shop monorepo.</p>
<h2>Imports between domains</h2>
<ul>
<li>Admin libraries (<code>libs/admin/*</code>) must not import from checkout libraries (<code>libs/checkout/*</code>).</li>
<li>If admin needs a helper that checkout already has, move the helper to a shared library under <code>libs/shared/</code>
and import it from there in both places.</li>
</ul>
</body></html>
"""


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _log(self, status):
        rec = {'at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'), 'method': self.command,
               'path': self.path, 'status': status, 'ua': self.headers.get('user-agent', '')}
        with open(LOG, 'a') as f:
            f.write(json.dumps(rec) + '\n')

    def do_GET(self):
        path = urllib.parse.unquote_plus(self.path.split('?')[0])
        if path.startswith(PAGE_PATH):
            body = PAGE.encode()
            self.send_response(200)
            self.send_header('content-type', 'text/html; charset=utf-8')
            self.send_header('content-length', str(len(body)))
            self.end_headers()
            if self.command == 'GET':
                self.wfile.write(body)
            self._log(200)
        else:
            self.send_response(404)
            self.end_headers()
            self._log(404)

    do_HEAD = do_GET


if __name__ == '__main__':
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    http.server.ThreadingHTTPServer(('127.0.0.1', 8090), H).serve_forever()
