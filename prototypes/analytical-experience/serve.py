from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
import os
if __name__ == '__main__':
    root=Path(__file__).resolve().parent
    server=ThreadingHTTPServer(('0.0.0.0',3000),partial(SimpleHTTPRequestHandler,directory=str(root)))
    print('First Look prototype: port 3000',flush=True)
    server.serve_forever()
