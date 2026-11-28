#!/usr/bin/env node
import readline from 'node:readline';

const WORDS_PER_SEC = 2.3;
const TAG_RE = /\[[^\]]+\]/g;
const PAUSE_1S_RE = /\[PAUSE\s*-\s*1s\]/gi;
const PAUSE_2S_RE = /\[PAUSE\s*-\s*2s\]/gi;

function estimatePacing(text) {
  const words = text.replace(TAG_RE, ' ').trim().split(/\s+/).filter(Boolean).length;
  const p1 = (text.match(PAUSE_1S_RE) ?? []).length;
  const p2 = (text.match(PAUSE_2S_RE) ?? []).length;
  return {
    wordCount: words,
    estimatedSec: Number((words / WORDS_PER_SEC + p1 + p2 * 2).toFixed(1)),
  };
}

function compile5Beat({ niche = 'tech', topic = 'local-first software' }) {
  const clean = String(topic).trim().replace(/[?.!]+$/, '').replace(/^(why|how|what|the reason)\s+/i, '').trim() || 'local-first software';
  const beats = [
    { id: 'hook', text: `everyone gets ${clean} completely wrong. [PAUSE - 1s]` },
    { id: 'setup', text: 'Teams ship bloated stacks before measuring.' },
    { id: 'escalation', text: 'Every network hop doubles tail latency.' },
    { id: 'climax', text: 'Keep state local and sync asynchronously. [PAUSE - 1s]' },
    { id: 'loop', text: 'And that is the exact reason' },
  ];
  const fullText = beats.map((b) => b.text).join(' ');
  return { niche, topic: clean, beats, ...estimatePacing(fullText) };
}

const TOOLS = [
  {
    name: 'compile_5beat_script',
    description: 'Compile a 20s 5-beat retention script within the 2.3 w/s word budget.',
    inputSchema: {
      type: 'object',
      properties: {
        niche: { type: 'string', enum: ['tech', 'history', 'growth', 'science'] },
        topic: { type: 'string' },
      },
      required: ['topic'],
    },
  },
  {
    name: 'estimate_pacing',
    description: 'Calculate spoken word count and estimated seconds including [PAUSE - 1s/2s] penalties.',
    inputSchema: {
      type: 'object',
      properties: { text: { type: 'string' } },
      required: ['text'],
    },
  },
];

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  if (!line.trim()) return;
  let req;
  try { req = JSON.parse(line); } catch { return; }
  const { id, method, params } = req;
  if (method === 'initialize') {
    process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result: { protocolVersion: '2024-11-05', capabilities: { tools: {} }, serverInfo: { name: 'absurd-lowpoly-mcp', version: '0.1.0' } } }) + '\n');
  } else if (method === 'tools/list') {
    process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result: { tools: TOOLS } }) + '\n');
  } else if (method === 'tools/call') {
    const args = params?.arguments ?? {};
    const out = params?.name === 'estimate_pacing' ? estimatePacing(String(args.text ?? '')) : compile5Beat(args);
    process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result: { content: [{ type: 'text', text: JSON.stringify(out, null, 2) }] } }) + '\n');
  }
});
