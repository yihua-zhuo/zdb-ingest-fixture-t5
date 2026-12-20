import os
import sqlite3
import subprocess
from urllib.parse import urlsplit

from flask import Flask, abort, redirect, request

app = Flask(__name__)


@app.route('/ping')
def ping():
    host = request.args.get('host', '')
    result = subprocess.run(["ping", "-c", "1", "--", host], capture_output=True, text=True)
    return result.stdout


@app.route('/item')
def item():
    name = request.args.get('name', '')
    conn = sqlite3.connect('shop.db')
    rows = conn.execute("SELECT id, name FROM items WHERE name = ?", (name,)).fetchall()
    return {'items': rows}


@app.route('/file')
def read_file():
    name = request.args.get('name', '')
    docs_dir = os.path.realpath('docs')
    path = os.path.realpath(os.path.join(docs_dir, name))
    if os.path.commonpath([docs_dir, path]) != docs_dir:
        abort(403)
    with open(path) as fh:
        return fh.read()


@app.route('/item2')
def item2():
    name = request.args.get('name', '')
    conn = sqlite3.connect('shop.db')
    rows = conn.execute("SELECT id, name FROM items WHERE name = ?", (name,)).fetchall()
    return {'items': rows}


@app.route('/go')
def go():
    destination = request.args.get('next', '/')
    if (not destination.startswith('/') or destination.startswith('//')
            or '\\' in destination
            or any(ord(char) < 32 or ord(char) == 127 for char in destination)):
        destination = '/'
    else:
        parsed = urlsplit(destination)
        if parsed.scheme or parsed.netloc:
            destination = '/'
    return redirect(destination)
