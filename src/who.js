// The people one can play. How they look and what hangs in their wardrobe is in wardrobe.js, how they are put together in cast.js.
export const WHO = [
  { id: 'arjun', n: 'Arjun', about: 'Rider and dreamer. Knows every short cut.' },
  { id: 'riya', n: 'Riya', about: 'Paints the harbor at sunrise and races home.' },
  { id: 'veer', n: 'Veer', about: 'Fixes engines by day, listens to them by night.' },
  { id: 'maya', n: 'Maya', about: 'Fastest courier on the six islands.' },
  { id: 'sunny', n: 'Sunny', about: 'Always early, never in a hurry.' },
  { id: 'tina', n: 'Tina', about: 'Knows the name of every song on Lantern FM.' },
];
export const whoIs = (id) => WHO.find((w) => w.id === id) || WHO[0];
