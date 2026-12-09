export interface ClearTopicIdea {
  niche: string;
  topic: string;
  hookType: 'curiosity' | 'rage_bait';
  hook: string;
}

export const CLEAR_TOPICS: ClearTopicIdea[] = [
  { niche: 'business', topic: 'The 1 Mistake That Makes Customers Never Come Back', hookType: 'curiosity', hook: 'A customer buys once—and then vanishes forever.' },
  { niche: 'marketing', topic: 'Your Ad Loses Everyone Before Second 3', hookType: 'rage_bait', hook: 'Your slow logo intro just killed the sale.' },
  { niche: 'everyday', topic: 'The Snooze Button Trick That Ruins Your Morning', hookType: 'curiosity', hook: 'Hitting snooze once actually makes you twice as tired.' },
  { niche: 'money', topic: 'You Spent 5,000 Rupees Without Even Noticing', hookType: 'curiosity', hook: 'Small daily taps drain more cash than big bills.' },
  { niche: 'fitness', topic: 'Stop Doing 2-Hour Workouts on Day One', hookType: 'rage_bait', hook: 'Two-hour gym sessions on day one make you quit.' },
  { niche: 'food', topic: 'The 1 Ingredient Restaurants Hide From You', hookType: 'curiosity', hook: 'One extra spoonful changes the whole dish at home.' },
  { niche: 'tech', topic: 'Turn Off This 1 Setting Saving Half Your Battery', hookType: 'curiosity', hook: 'This hidden phone switch eats battery while you sleep.' },
  { niche: 'social', topic: 'Never Run Out of Things to Say Again', hookType: 'curiosity', hook: 'Ask this one simple question to kill awkward silence.' },
  { niche: 'shopping', topic: 'The Hidden Catch Behind 50% Off Sales', hookType: 'rage_bait', hook: 'Half-price sales usually mean you are overpaying.' },
  { niche: 'career', topic: 'Hard Work Alone Never Gets You Promoted', hookType: 'rage_bait', hook: 'Doing extra work silently just gets you more work.' },
];

export function buildClearTitleAndPov(keyword: string): { title: string; pov: string } {
  const words = keyword.trim().split(/\s+/).filter(Boolean);
  if (!words.length) {
    return { title: 'Everyday Habits That Cost You', pov: 'Most people miss this every single day' };
  }
  const fullTitle = words.map((w) => (w === w.toLowerCase() ? w.charAt(0).toUpperCase() + w.slice(1) : w)).join(' ');
  const seed = [...fullTitle].reduce((acc, ch) => acc + ch.charCodeAt(0), 0);
  if (words.length >= 5) {
    const povs = [
      'Most people learn this the hard way',
      'Wait until you hear the real reason',
      'Nobody notices this until it is too late',
    ];
    return { title: fullTitle, pov: povs[seed % povs.length] };
  }
  const short = words.slice(0, 3).join(' ');
  const titleKw = short.split(' ').map((w) => (w === w.toLowerCase() ? w.charAt(0).toUpperCase() + w.slice(1) : w)).join(' ');
  const titles = [
    `The 1 Mistake With ${titleKw}`,
    `Stop Doing ${titleKw} Wrong`,
    `This Tiny ${titleKw} Fix Works`,
    `What Nobody Says About ${titleKw}`,
  ];
  const povs = [
    `You just tried ${short} for the first time`,
    `Everyone gets ${short} wrong at first`,
    `Wait until you see what ${short} does`,
  ];
  return { title: titles[seed % titles.length], pov: povs[seed % povs.length] };
}
