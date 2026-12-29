import {existsSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
const local = process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python';
const result = spawnSync(existsSync(local) ? local : 'python', ['-m', ...process.argv.slice(2)], {stdio:'inherit'});
if (result.error) console.error(result.error);
process.exitCode = result.status ?? 1;
