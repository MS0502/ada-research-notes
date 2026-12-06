import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const workspace = mkdtempSync(join(tmpdir(), 'ada-stale-build-'));
const source = join(workspace, 'source.html');
const dist = join(workspace, 'dist');
const output = join(dist, 'index.html');

function digest(file) {
  return createHash('sha256').update(readFileSync(file)).digest('hex');
}

function build() {
  copyFileSync(source, output);
  return { source: digest(source), output: digest(output) };
}

function verify(checkBuild, recordedBuild) {
  if (checkBuild &&
      (recordedBuild.source !== digest(source) || recordedBuild.output !== digest(output))) {
    return { probeCalls: 0, result: 'BUILD_NOT_READY' };
  }

  // Stand in for a browser probe by reading the file it would receive.
  return { probeCalls: 1, result: readFileSync(output, 'utf8') };
}

try {
  mkdirSync(dist);
  writeFileSync(source, '<p>v1</p>');
  const firstBuild = build();
  writeFileSync(source, '<p>v2</p>');

  const unchecked = verify(false, firstBuild);
  const blocked = verify(true, firstBuild);
  const rebuilt = verify(true, build());

  assert.deepEqual(unchecked, { probeCalls: 1, result: '<p>v1</p>' });
  assert.deepEqual(blocked, { probeCalls: 0, result: 'BUILD_NOT_READY' });
  assert.deepEqual(rebuilt, { probeCalls: 1, result: '<p>v2</p>' });
  console.table({ unchecked, blocked, rebuilt });
} finally {
  rmSync(workspace, { recursive: true, force: true });
}
