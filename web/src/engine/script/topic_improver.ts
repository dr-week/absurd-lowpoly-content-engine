export interface ClearTopicIdea {
  niche: string;
  topic: string;
  hookType: 'curiosity' | 'rage_bait';
  hook: string;
}

export const CLEAR_TOPICS: ClearTopicIdea[] = [
  { niche: 'business', topic: 'Why Small Shops Lose Repeat Customers', hookType: 'curiosity', hook: 'Why do first-time buyers never come back?' },
  { niche: 'marketing', topic: 'Why Most Ads Get Skipped in 2 Seconds', hookType: 'rage_bait', hook: 'Your slow logo intro kills the whole ad.' },
  { niche: 'everyday', topic: 'Why We Always Oversleep After One Snooze', hookType: 'curiosity', hook: 'Why does five more minutes feel like two hours?' },
  { niche: 'money', topic: 'Where Your Monthly Salary Quietly Disappears', hookType: 'curiosity', hook: 'Small daily habits cost more than big bills.' },
  { niche: 'fitness', topic: 'Why Everyone Quits the Gym in Week Two', hookType: 'rage_bait', hook: 'Starting with a two-hour workout is a mistake.' },
  { niche: 'food', topic: 'Why Restaurant Food Tastes Better Than Home', hookType: 'curiosity', hook: 'One simple kitchen trick changes the entire dish.' },
  { niche: 'tech', topic: 'Why Your Phone Battery Dies at 20 Percent', hookType: 'curiosity', hook: 'One background setting drains half your battery daily.' },
  { niche: 'social', topic: 'How to Stop Awkward Silences in 3 Seconds', hookType: 'curiosity', hook: 'One simple question keeps any conversation flowing.' },
  { niche: 'shopping', topic: 'Why Big Discounts Often Mean Cheap Quality', hookType: 'rage_bait', hook: 'Fifty percent off usually hides a real catch.' },
  { niche: 'career', topic: 'Why Good Workers Get Passed Over for Promotions', hookType: 'rage_bait', hook: 'Working quietly never gets your effort noticed.' },
];

export function buildClearTitleAndPov(keyword: string): { title: string; pov: string } {
  const words = keyword.trim().split(/\s+/).filter(Boolean);
  const short = words.slice(0, 4).join(' ') || 'Everyday Habits';
  const titleKw = short.split(' ').map((w) => (w === w.toLowerCase() ? w.charAt(0).toUpperCase() + w.slice(1) : w)).join(' ');
  const seed = [...titleKw].reduce((acc, ch) => acc + ch.charCodeAt(0), 0);
  const titles = [
    `The Real Reason ${titleKw} Fails`,
    `What Nobody Tells You About ${titleKw}`,
    `How ${titleKw} Actually Works`,
    `The Simple Fix for ${titleKw}`,
  ];
  const povs = [
    `The mistake almost everyone makes with ${short}`,
    `What actually happens when you try ${short}`,
    `Why ${short} feels harder than it should`,
  ];
  return { title: titles[seed % titles.length], pov: povs[seed % povs.length] };
}
