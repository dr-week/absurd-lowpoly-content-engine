export type GlyphName =
  | 'send'
  | 'play'
  | 'pause'
  | 'mirror'
  | 'copy'
  | 'eye'
  | 'shield'
  | 'sparkles'
  | 'sliders'
  | 'clock'
  | 'plus'
  | 'check'
  | 'close'
  | 'chat'
  | 'mic'
  | 'dice'
  | 'thumbsUp'
  | 'thumbsDown';

const PATHS: Record<GlyphName, string> = {
  send: '<path d="M22 2L11 13"/><path d="M22 2L15 22L11 13L2 9L22 2Z"/>',
  play: '<polygon points="6 3 20 12 6 21 6 3"/>',
  pause: '<rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/>',
  mirror: '<path d="M12 3v18"/><path d="M8 7l-4 5 4 5"/><path d="M16 7l4 5-4 5"/>',
  copy: '<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
  eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/>',
  sparkles: '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3Z"/>',
  sliders: '<line x1="4" y1="6" x2="20" y2="6"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="18" x2="20" y2="18"/><circle cx="9" cy="6" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="10" cy="18" r="2"/>',
  clock: '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/>',
  plus: '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>',
  check: '<polyline points="20 6 9 17 4 12"/>',
  close: '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
  chat: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  mic: '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/>',
  dice: '<rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.2"/><circle cx="15.5" cy="8.5" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="8.5" cy="15.5" r="1.2"/><circle cx="15.5" cy="15.5" r="1.2"/>',
  thumbsUp: '<path d="M7 10v12"/><path d="M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2.76a2 2 0 0 0 1.79-1.11L12 2h0a3.13 3.13 0 0 1 3 3.88Z"/>',
  thumbsDown: '<path d="M17 14V2"/><path d="M9 18.12 10 14H4.17a2 2 0 0 1-1.92-2.56l2.33-8A2 2 0 0 1 6.5 2H20a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-2.76a2 2 0 0 0-1.79 1.11L12 22h0a3.13 3.13 0 0 1-3-3.88Z"/>',
};

export function renderGlyph(name: GlyphName, cls = 'studio-glyph'): string {
  return `<svg class="${cls}" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${PATHS[name]}</svg>`;
}

export const uiGlyphs = {
  render: renderGlyph,
  send: (cls?: string) => renderGlyph('send', cls),
  play: (cls?: string) => renderGlyph('play', cls),
  pause: (cls?: string) => renderGlyph('pause', cls),
  mirror: (cls?: string) => renderGlyph('mirror', cls),
  copy: (cls?: string) => renderGlyph('copy', cls),
  eye: (cls?: string) => renderGlyph('eye', cls),
  shield: (cls?: string) => renderGlyph('shield', cls),
  sparkles: (cls?: string) => renderGlyph('sparkles', cls),
  sliders: (cls?: string) => renderGlyph('sliders', cls),
  clock: (cls?: string) => renderGlyph('clock', cls),
  plus: (cls?: string) => renderGlyph('plus', cls),
  check: (cls?: string) => renderGlyph('check', cls),
  close: (cls?: string) => renderGlyph('close', cls),
  frame: (cls?: string) => renderGlyph('shield', cls),
  chat: (cls?: string) => renderGlyph('chat', cls),
  mic: (cls?: string) => renderGlyph('mic', cls),
  dice: (cls?: string) => renderGlyph('dice', cls),
  thumbsUp: (cls?: string) => renderGlyph('thumbsUp', cls),
  thumbsDown: (cls?: string) => renderGlyph('thumbsDown', cls),
  save: (cls?: string) => renderGlyph('copy', cls),
  spark: (cls?: string) => renderGlyph('sparkles', cls),
  reset: (cls?: string) => renderGlyph('clock', cls),
  stage: (cls?: string) => renderGlyph('play', cls),
};
