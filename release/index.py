#!/usr/bin/env python3
"""Puts a tested package into the folder that Homebrew reads: spappstore.json and packages/.

  index.py artifact.zip folder/       artifact.zip is what GitHub kept of the run in beta.json; any other file is refused

The format is described in aaayd/SPAppstore, docs/repositories.md."""
import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path

want = json.loads((Path(__file__).parent / 'beta.json').read_text())
outer, to = Path(sys.argv[1]).read_bytes(), Path(sys.argv[2])
if hashlib.sha256(outer).hexdigest() != want['sha256']: sys.exit('this is not the tested package')
with zipfile.ZipFile(io.BytesIO(outer)) as z:
    name, = z.namelist()
    package = z.read(name)
with zipfile.ZipFile(io.BytesIO(package)) as z:
    manifest, store = z.read('ManifestFile.ini').decode('utf-16'), json.loads(z.read('store.json'))
value = lambda key: re.search(rf'^{key}\s*=\s*"?([^"\r\n]+?)"?\s*$', manifest, re.M)[1]
app = f'0x{int(value("PackageID"), 0):08X}'
file = f'packages/{app}-{store["version"]}.zip'
(to / 'packages').mkdir(parents=True, exist_ok=True)
(to / file).write_bytes(package)
(to / 'spappstore.json').write_text(json.dumps({'format': 1, 'name': 'V90 Car Health beta', 'discoverable': False, 'apps': [{
    'id': app, 'name': value('ApplicationName'), 'version': store['version'], 'versionCode': int(value('ApplicationVersion'), 0), 'summary': store['summary'],
    'author': store['author'], 'url': file, 'size': len(package), 'sha256': hashlib.sha256(package).hexdigest(), 'ihu': store['ihu']}]}, indent=2) + '\n')
(to / 'README.md').write_text(f'''# V90 Car Health, beta

Made by a job from the package that was tested in run {want["run"]}, commit {want["commit"][:7]}. Nothing here is edited by hand.
It has not been tried in a car yet. See the `master` branch.
''')
