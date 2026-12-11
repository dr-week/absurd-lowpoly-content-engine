/**
 * Shared gate for the free public AI provider (one reply per 45s per IP).
 * Topic generation, script expansion and chat all use the same quota, so they
 * must share one cooldown instead of stealing each other's slot.
 */
const KEY = 'absurd_studio_free_ai_next_at';
const GAP_MS = 46_000;
let memNextAt = 0;

export class FreeAiCoolingError extends Error {
  constructor(public readonly waitMs: number) {
    super(`Free AI cooling down for ${Math.ceil(waitMs / 1000)}s`);
    this.name = 'FreeAiCoolingError';
  }
}

function readNextAt(): number {
  if (typeof localStorage !== 'undefined') {
    const raw = Number(localStorage.getItem(KEY) || '0');
    return Number.isFinite(raw) ? raw : 0;
  }
  return memNextAt;
}

export function waitMsUntilFreeAi(): number {
  return Math.max(0, readNextAt() - Date.now());
}

export function noteFreeAiCall(gapMs = GAP_MS): void {
  const next = Date.now() + gapMs;
  memNextAt = next;
  if (typeof localStorage !== 'undefined') localStorage.setItem(KEY, String(next));
}

/** Throws before a request that the provider will reject anyway. */
export function assertFreeAiReady(): void {
  const waitMs = waitMsUntilFreeAi();
  if (waitMs > 0) throw new FreeAiCoolingError(waitMs);
}

/** Reads the provider's "Retry after 20s" hint so the next attempt waits the exact time. */
export function noteRetryAfterFromBody(body: string): boolean {
  const m = body.match(/retry after\s*(\d+)\s*s/i);
  if (!m) return false;
  noteFreeAiCall(Number(m[1]) * 1000 + 1000);
  return true;
}

export function isFreeAiQuotaError(status: number, body: string): boolean {
  return status === 402 || status === 429 || /FREE_LIMIT|free limit reached/i.test(body);
}
