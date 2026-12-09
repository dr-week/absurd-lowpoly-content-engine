import { describe, expect, it } from 'vitest';
import { validateAlgorithmSignals } from '../src/engine/script/algorithm_signals';
import { buildByokScriptPrompt, compileScript } from '../src/engine/script/script_compiler';

describe('3-Step Open-Loop + 6-Signal IG Optimizer', () => {
  it('tags beats with [ASK - CURIOSITY], [STRENGTHEN], [ANSWER] and validates all 6 signals', () => {
    const script = compileScript({
      niche: 'growth',
      topic: 'D2C ad hooks',
      targetDurationSec: 20,
      hookType: 'curiosity',
    });

    expect(script.resolvedHookType).toBe('curiosity');
    expect(script.beats[0].beatTag).toBe('[ASK - CURIOSITY]');
    expect(script.beats[1].beatTag).toBe('[STRENGTHEN]');
    expect(script.beats[script.beats.length - 1].beatTag).toBe('[ANSWER]');

    const issues = validateAlgorithmSignals(
      script.algorithmSignals,
      script.beats.map((b) => b.beatTag ?? ''),
    );
    expect(issues).toEqual([]);
  });

  it('supports rage_bait hookType and includes beatTag in BYOK prompt', () => {
    const script = compileScript({
      niche: 'tech',
      topic: 'AI wrappers',
      hookType: 'rage_bait',
    });

    expect(script.resolvedHookType).toBe('rage_bait');
    expect(script.beats[0].beatTag).toBe('[ASK - RAGE BAIT]');
    expect(script.beats[0].spokenText).toMatch(/Stop ruining|completely backwards|Hot take:|burns money/i);

    const prompt = JSON.parse(buildByokScriptPrompt(script));
    expect(prompt.hookType).toBe('rage_bait');
    expect(prompt.beats[0].beatTag).toBe('[ASK - RAGE BAIT]');
  });

  it('looks up slangs, meanings, and example dialogs in slang_dictionary', async () => {
    const { lookupSlang, searchSlangDictionary } = await import('../src/engine/script/slang_dictionary');
    const delulu = lookupSlang('delulu');
    expect(delulu?.meaning).toContain('delusional');
    expect(delulu?.exampleDialog.length).toBeGreaterThan(5);
    expect(searchSlangDictionary('', 'hinglish').length).toBeGreaterThanOrEqual(4);
  });

  it('classifies prompt intent locally via TF-IDF intent_classifier', async () => {
    const { classifyIntent } = await import('../src/engine/script/intent_classifier');
    const human = classifyIntent('what makes us human relatable waiter 10s');
    expect(human.intent).toBe('human_comedy');
    expect(human.confidence).toBeGreaterThan(0.1);
  });

  it('computes fuzzy match score and pacing metrics via match_math', async () => {
    const { fuzzyMatchScore, calculatePacingMetrics } = await import('../src/engine/script/match_math');
    expect(fuzzyMatchScore('white shirts stain', 'Hot water locks white shirt stains')).toBeGreaterThan(0.25);
    const pacing = calculatePacingMetrics('One two three four five six seven eight nine ten', 10, 4);
    expect(pacing.targetWords).toBe(23);
    expect(pacing.wordsPerBeat).toBe(5.8);
  });

  it('scores IG Reels and YouTube Shorts push signals via platform_algo', async () => {
    const { scorePlatformPush, PLATFORM_ALGO_INSIGHTS } = await import('../src/engine/script/platform_algo');
    expect(PLATFORM_ALGO_INSIGHTS.instagram.topSignals.length).toBeGreaterThan(0);
    expect(PLATFORM_ALGO_INSIGHTS.youtube.topSignals.length).toBeGreaterThan(0);
    const strong = scorePlatformPush(
      [
        'Wait why does hot water lock coffee stains?',
        'Everyone scrubs right away and makes it permanent.',
        'Cold water first saves your shirt—share with a friend.',
      ],
      ['[ASK - CURIOSITY]', '[STRENGTHEN]', '[ANSWER]'],
      1.0,
      'curiosity',
    );
    expect(strong.instagramScore).toBeGreaterThan(60);
    expect(strong.youtubeScore).toBeGreaterThan(60);
    expect(Array.isArray(strong.improviseTips)).toBe(true);

    const weak = scorePlatformPush(
      ['This is a very long opening hook that keeps rambling past nine words'],
      ['[OTHER]'],
      1.0,
      'curiosity',
    );
    expect(weak.improviseTips.length).toBeGreaterThan(0);
  });

  it('polishes spoken sentence contractions and beat sequence openers via sentence_polisher', async () => {
    const { polishSentence, polishBeatSequence } = await import('../src/engine/script/sentence_polisher');
    expect(polishSentence('  it is true that you are doing this in order to win.. ')).toBe(
      "It's true that you're doing this to win.",
    );
    const seq = polishBeatSequence([
      'Everyone thinks this is fine.',
      'Everyone forgets the second step.',
    ]);
    expect(seq[1].startsWith('Everyone ')).toBe(false);
    expect(/^(Meanwhile, |Plus, |Still, )/.test(seq[1])).toBe(true);
  });

  it('summarizes scripts and formats co-writer communication via summarizer', async () => {
    const { summarizeText, summarizeScriptBeats, formatCowriterBrief } = await import(
      '../src/engine/script/summarizer'
    );
    const short = summarizeText(
      'Why does morning coffee crash your focus? Cortisol peaks in hour one. Wait sixty minutes for better energy. Save this tip.',
      2,
      30,
    );
    expect(short.split(/\s+/).length).toBeLessThanOrEqual(30);
    const beatSum = summarizeScriptBeats([
      'Hot water locks shirt stains in forever.',
      'Soak in cold water and baking soda.',
    ], 'Shirt Stains');
    expect(beatSum.tldr).toContain('Shirt Stains');
    const note = formatCowriterBrief('Shirt Stains', 'rage_bait', beatSum.tldr);
    expect(note).toContain('TL;DR:');
  });

  it('fits beats into 10s word budget and detects premature endings via pacing_fitter', async () => {
    const { fitBeatsToDuration, checkEndingStructure } = await import('../src/engine/script/pacing_fitter');
    const tight = fitBeatsToDuration(
      [
        'That cart timer is completely fake pressure.',
        'Stores actually reset countdowns every time you refresh.',
        'Urgency tricks quietly make you skip price checks.',
        'Wait twenty-four hours—half the hype fades.',
      ],
      10,
    );
    const totalWords = tight.reduce((acc, l) => acc + l.split(/\s+/).filter(Boolean).length, 0);
    expect(totalWords).toBeLessThanOrEqual(25);
    const check = checkEndingStructure(tight);
    expect(check.hasPrematureEnding).toBe(false);
    expect(check.hasCleanClosure).toBe(true);
  });

  it('categorizes duration tiers and topic niches via duration_categorizer', async () => {
    const { categorizeDuration, categorizeTopic } = await import('../src/engine/script/duration_categorizer');
    expect(categorizeDuration(10).tier).toBe('micro_punch');
    expect(categorizeDuration(20).tier).toBe('short_reel');
    expect(categorizeDuration(45).tier).toBe('deep_story');
    expect(categorizeTopic('Morning Coffee')).toBe('food_and_drink');
    expect(categorizeTopic('Slow Wi-Fi')).toBe('tech_and_gear');
  });
});
