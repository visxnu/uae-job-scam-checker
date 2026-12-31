// Split the message into plain and marked parts.
// Python counts whole characters, but JavaScript counts an emoji as two,
// so the message is first turned into a list of whole characters.
export function splitMessage(message, signs) {
  const letters = Array.from(message);
  const quotes = signs
    .flatMap((sign, i) => sign.quotes.map((q) => ({ ...q, number: i + 1 })))
    .sort((a, b) => a.start - b.start || b.end - a.end);

  const parts = [];
  let position = 0;
  for (const quote of quotes) {
    const start = Math.max(quote.start, position);
    if (start >= quote.end) {
      // Inside the previous mark: show both numbers on it, most serious first.
      const last = parts.findLast((p) => p.numbers);
      if (!last.numbers.includes(quote.number)) last.numbers.push(quote.number);
      last.numbers.sort((a, b) => a - b);
      continue;
    }
    if (start > position) parts.push({ text: letters.slice(position, start).join("") });
    parts.push({ text: letters.slice(start, quote.end).join(""), numbers: [quote.number] });
    position = quote.end;
  }
  if (position < letters.length) parts.push({ text: letters.slice(position).join("") });
  return parts;
}
