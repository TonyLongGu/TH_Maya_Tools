"""集中讀寫工具的 JSON 偏好，保留其他欄位。"""

import json
import os
import tempfile


def preferencesPathF():
    packageDir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(packageDir, 'files', 'json', 'preferences.json')


def readPreferencesF(path):
    try:
        with open(path, encoding='utf-8') as stream:
            data = json.load(stream)
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict):
        raise ValueError('preferences.json must contain a JSON object')
    return data


def writePreferenceF(path, key, value, *, recover=False):
    try:
        data = readPreferencesF(path)
    except (OSError, ValueError):
        if not recover:
            raise
        data = {}
    data[key] = value
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=folder, prefix='.preferences.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as stream:
            json.dump(data, stream, ensure_ascii=False)
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise
