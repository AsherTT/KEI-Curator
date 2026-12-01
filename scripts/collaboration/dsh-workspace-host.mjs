import { spawn } from 'node:child_process';
import { mkdirSync, realpathSync, writeFileSync } from 'node:fs';
import { dirname, isAbsolute, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { json, projectStore } from '../../.agents/skills/codex-dsh-report-relay/scripts/store.mjs';

const workspace = realpathSync(fileURLToPath(new URL('../../', import.meta.url)));

function projectDirectory(...parts) {
  let directory = workspace;
  for (const part of parts) {
    const next = join(directory, part);
    mkdirSync(next, { recursive: true });
    directory = realpathSync(next);
    const rel = relative(workspace, directory);
    if (!rel || isAbsolute(rel) || rel === '..' || rel.startsWith('..' + sep)) {
      throw new Error('DSH data directory escaped the project workspace');
    }
  }
  return directory;
}

export function startWorkspaceHost(executablePath = 'E:/deepseek-Harness/DSH NEXT/DSH NEXT.exe', stdio = 'inherit') {
  const executable = realpathSync(executablePath);
  const bin = join(dirname(executable), 'resources', 'app.asar', 'node_modules', '@deepseek-ai', 'dsh', 'lib', 'bin.js');
  const configuredStore = projectStore(workspace);
  if (!configuredStore) throw new Error('Configure the project relay store in .agents/dsh-relay.json');
  const parts = relative(workspace, configuredStore).split(sep);
  const store = projectDirectory(...parts);
  const routeHome = json(join(store, 'route.json'))?.dshHandoffHome;
  if (routeHome && resolve(workspace, routeHome) !== join(store, 'home')) {
    throw new Error('The active relay is bound to the migrated DSH Desktop home. Start that desktop profile.');
  }
  const nativeHome = projectDirectory(...parts, 'home');
  const runtime = projectDirectory(...parts, 'runtime');
  const plugin = realpathSync(join(workspace, '.agents', 'skills', 'dsh-context-handoff', 'scripts', 'plugin.mjs'));
  const relay = realpathSync(join(workspace, '.agents', 'skills', 'codex-dsh-report-relay', 'scripts', 'relay.mjs'));
  const patch = join(runtime, 'workspace-host.patch.json');
  writeFileSync(patch, JSON.stringify([{ insert: [{
    id: 'dsh-context-handoff', name: pathToFileURL(plugin).href,
    config: { workspace, store, nativeStorageRoot: nativeHome, threshold: 0.8,
      reportRelay: { node: process.execPath, script: relay } },
  }] }], null, 2) + '\n');

  return spawn(executable, [bin, 'web', '--patch', patch, '--no-open', '--host', '127.0.0.1', '--port', '0'], {
    cwd: workspace, windowsHide: true, stdio,
    env: { ...process.env, ELECTRON_RUN_AS_NODE: '1', DSH_HOME: nativeHome,
      TEMP: runtime, TMP: runtime, TMPDIR: runtime, NODE_DISABLE_COMPILE_CACHE: '1' },
  });
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const child = startWorkspaceHost(process.argv[2]);
  child.on('error', error => {
    console.error('Unable to start the project DSH host (' + error.code + ')');
    process.exitCode = 1;
  });
  child.on('exit', status => { process.exitCode = status ?? 1; });
  for (const signal of ['SIGINT', 'SIGTERM']) process.once(signal, () => child.kill(signal));
}
