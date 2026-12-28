# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply AikaOS target configuration only inside Calamares' mounted target."""
from pathlib import Path
import os
import subprocess
import libcalamares


def pretty_name():
    languages = libcalamares.utils.gettext_languages() or ['en']
    return 'AikaOS wird eingerichtet' if languages[0].startswith('de') else 'Configuring AikaOS'


def run():
    target = Path(libcalamares.globalstorage.value('rootMountPoint') or '/')
    phase = libcalamares.job.configuration.get('phase')
    if phase not in ('prepare', 'finalize'):
        return ('Invalid AikaOS installer phase', 'Expected prepare or finalize.')
    if not target.is_absolute() or target.resolve() == Path('/') or not os.path.ismount(target):
        return ('Invalid installation target', 'A mounted target filesystem is required.')
    mounted = subprocess.run(
        ['findmnt', '-n', '-o', 'SOURCE', '--target', str(target)],
        text=True, capture_output=True, check=False,
    )
    if mounted.returncode or not mounted.stdout.strip().startswith('/dev/'):
        return ('Invalid installation target', 'The target must be a mounted block-device filesystem.')
    rc = libcalamares.utils.target_env_call([
        '/bin/bash', '/usr/local/lib/aikaos/configure-installed.sh', phase,
    ])
    if rc:
        message = f'The {phase} step exited with status {rc}.'
        try:
            failed = (target / 'var/lib/aikaos/failed-step').read_text(errors='replace').strip()
        except OSError:
            failed = ''
        if failed:
            message += f' Failed at {failed[:300]}'
        return ('AikaOS configuration failed', message)
    return None
