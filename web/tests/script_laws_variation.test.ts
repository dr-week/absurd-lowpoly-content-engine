import { describe, expect, it } from 'vitest';
import { pickScriptCast, pickScriptEnvironments, pickScriptStyle, pickScriptVenue } from '../src/engine/chat/script_laws';

describe('cast, environment and style variation', () => {
  it('gives different named casts and distinct locations', () => {
    const casts = new Set(Array.from({ length: 60 }, (_v, i) => pickScriptCast(i / 60).leadName));
    const envs = new Set(pickScriptEnvironments(3, 0.42));
    expect(casts.size).toBeGreaterThan(8);
    expect(envs.size).toBe(3);
  });

  it('uses names from around the world, not one region only', () => {
    const names = Array.from({ length: 80 }, (_v, i) => pickScriptCast(i / 80).leadName);
    const world = names.filter((n) => /^(Daniel|Kenji|Marcus|Tunde|Rafael|Lukas|Emma|Yuki|Grace|Amara|Sofia|Hannah)/.test(n));
    expect(world.length).toBeGreaterThan(10);
  });

  it('matches the venue to the topic and keeps five corners of that place', () => {
    expect(pickScriptVenue('a wedding DJ fights a power cut').id).toBe('wedding');
    expect(pickScriptVenue('a bank cashier counts 2000 coins').id).toBe('bank');
    const venue = pickScriptVenue('a barber gives free haircuts');
    expect(venue.id).toBe('barber');
    expect(venue.zones.length).toBe(5);
    expect(new Set(venue.zones).size).toBe(5);
  });

  it('puts a clear gender word at the start of every look', () => {
    const casts = Array.from({ length: 40 }, (_v, i) => pickScriptCast(i / 40));
    for (const c of casts) {
      expect(c.leadLook).toMatch(/^(?:thin|tall|small|broad|lean|boyish|round|old|young|short)?\s*(?:man|woman|boy|girl)\b/);
      expect(c.npcLook).toMatch(/^(?:thin|tall|small|broad|lean|boyish|round|old|young|short)?\s*(?:man|woman|boy|girl)\b/);
    }
  });

  it('keeps the lead young for an intern topic', () => {
    for (let i = 0; i < 12; i += 1) {
      const cast = pickScriptCast(i / 12, 'office intern fights the printer');
      expect(Number(cast.leadLook.match(/\b(\d{2})\b/)?.[1])).toBeLessThanOrEqual(30);
    }
  });

  it('always uses a real place with an anime character layer', () => {
    const looks = Array.from({ length: 40 }, (_v, i) => pickScriptStyle(i / 40));
    for (const look of looks) {
      expect(look.id).toMatch(/^hybrid-/);
      expect(look.label.toLowerCase()).toContain('anime');
      expect(look.vidDesc.toLowerCase()).toContain('real');
    }
    expect(new Set(looks.map((l) => l.id)).size).toBe(2);
  });
});\n