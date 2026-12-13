// Invoke the public native assertion API; no provider or model calls.
import { createRequire } from 'node:module';
import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';

const [prefix, inputPath, outputPath] = process.argv.slice(2);
const require = createRequire(path.join(prefix, 'package.json'));
const { assertions } = require('promptfoo');
const pkg = JSON.parse(await readFile(path.join(prefix, 'node_modules/promptfoo/package.json'), 'utf8'));
if (pkg.version !== '0.127.0') throw new Error('unexpected version');
const cases = JSON.parse(await readFile(inputPath, 'utf8'));
const output = [];
for (const input of cases) {
  const grades = [];
  for (const check of input.checks) {
    const grade = await assertions.runAssertion({
      assertion: check.assertion, test: {}, providerResponse: { output: 'synthetic' },
      traceId: input.trace.traceId, traceData: input.trace,
    });
    grades.push({ operation: check.operation, pass: grade.pass,
      score: grade.score, reason: grade.reason });
  }
  output.push({ input, grades });
}
await writeFile(outputPath, JSON.stringify({ version: pkg.version, cases: output }, null, 2) + '\n');
