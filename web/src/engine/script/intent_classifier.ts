const INTENT_PROTOTYPES: Record<string, string> = {
  human_comedy: 'what makes us human relatable everyday overthinking awkward introvert sleep 3am waiter fridge towel text',
  business_marketing: 'random business fail marketing problem ads roas funnel ctr conversion brand retention customer lead',
  auto_ad: 'car bike superbike motorcycle sedan suv scooter headlight exhaust drift highway showroom test drive',
  event_promo: 'job fair hiring walk-in career recruitment event expo workshop festival college fest goa pune promo',
  food_chai: 'chai tea coffee cold brew maggi food samosa pizza biryani cafe stall restaurant street',
  tech_saas: 'ai software app saas code bug startup pitch deck founder demo developer',
};

function tokenize(text: string): string[] {
  return text.toLowerCase().match(/[a-z0-9']+/g) ?? [];
}

export function classifyIntent(query: string): { intent: string; confidence: number } {
  const qTokens = tokenize(query);
  if (!qTokens.length) return { intent: 'general', confidence: 0 };

  const docs = Object.entries(INTENT_PROTOTYPES).map(([k, v]) => [k, tokenize(v)] as const);
  const df = new Map<string, number>();
  for (const [, toks] of docs) {
    for (const t of new Set(toks)) df.set(t, (df.get(t) ?? 0) + 1);
  }
  const nDocs = docs.length;
  const tfidf = (toks: string[]): Map<string, number> => {
    const tf = new Map<string, number>();
    for (const t of toks) tf.set(t, (tf.get(t) ?? 0) + 1);
    const out = new Map<string, number>();
    for (const [t, c] of tf) {
      const idf = Math.log((nDocs + 1) / ((df.get(t) ?? 0) + 1)) + 1;
      out.set(t, (c / toks.length) * idf);
    }
    return out;
  };

  const qVec = tfidf(qTokens);
  const qNorm = Math.sqrt([...qVec.values()].reduce((a, v) => a + v * v, 0)) || 1;
  let bestIntent = 'general';
  let bestScore = 0;

  for (const [intent, toks] of docs) {
    const dVec = tfidf(toks);
    const dNorm = Math.sqrt([...dVec.values()].reduce((a, v) => a + v * v, 0)) || 1;
    let dot = 0;
    for (const [t, qv] of qVec) dot += qv * (dVec.get(t) ?? 0);
    const score = dot / (qNorm * dNorm);
    if (score > bestScore) {
      bestScore = score;
      bestIntent = intent;
    }
  }
  return bestScore < 0.08
    ? { intent: 'general', confidence: Number(bestScore.toFixed(3)) }
    : { intent: bestIntent, confidence: Number(bestScore.toFixed(3)) };
}
