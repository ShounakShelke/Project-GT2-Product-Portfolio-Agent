/** Sample queries and OEM names from docs/Product_Portfolio_Agent.pdf and docs/demo.md */

export const STANDARD_COMPANY_NAMES = [
  "Tata Motors Commercial Vehicles",
  "Ashok Leyland",
  "Volvo Trucks",
  "Scania India",
  "Daimler India Commercial Vehicles",
] as const;

export const SAMPLE_QUERIES = [
  "Tell me everything about Tata Signa 5530.S",
  "What products does Daimler India Commercial Vehicles currently offer?",
  "Compare Volvo FM Electric and Scania 45R Electric",
  "Show me all electric trucks offered by Ashok Leyland",
  "What are the key specifications of BharatBenz 2823R?",
  "Compare Tata Motors CV and BharatBenz HCV lineups for last-mile and regional haulage.",
  "Given the generated portfolio, which OEM has the strongest EV readiness for last-mile deployment and why?",
  "Recommend an electric truck for urban logistics operations and explain why.",
  "Analyze Ashok Leyland commercial vehicle portfolio.",
  "Compare the electric vehicle portfolios of Volvo, Scania, and Tata Motors Commercial Vehicles and recommend the best OEM for regional freight transport.",
  "What electric commercial vehicles does Ashok Leyland currently offer, and which fleet segments do they target?",
  "Compare Ashok Leyland's electric vehicle strategy with Tata Motors Commercial Vehicles.",
  "Analyze Scania India's electric truck strategy and current product offerings.",
  "Compare Tata Ace EV, Tata Ultra E.12, and Tata Prima E.55S for different logistics use cases.",
  "Generate a procurement recommendation for a fleet operator choosing between Volvo, Scania, Tata, Ashok Leyland, and Daimler India commercial vehicle platforms.",
  "Which OEM currently appears best positioned for commercial EV adoption in India, and why?",
  "Analyze Tata Motors Commercial Vehicles' electrification strategy across last-mile, urban, and regional transport segments.",
  "Compare Daimler India's commercial vehicle strategy with Tata Motors CV.",
  "What products does Euler Motors currently offer for cargo transportation?",
  "Analyze Volvo Buses India's electric mobility strategy.",
] as const;

export type TestingScenario = {
  comparisonQuery: string;
  reasoningQuery: string;
  company: string;
};

function pickRandom<T>(items: readonly T[]): T {
  return items[Math.floor(Math.random() * items.length)];
}

export function pickRandomTestingScenario(): TestingScenario {
  let comparisonQuery = pickRandom(SAMPLE_QUERIES);
  let reasoningQuery = pickRandom(SAMPLE_QUERIES);
  let guard = 0;
  while (reasoningQuery === comparisonQuery && guard < 8) {
    reasoningQuery = pickRandom(SAMPLE_QUERIES);
    guard += 1;
  }
  return {
    comparisonQuery,
    reasoningQuery,
    company: pickRandom(STANDARD_COMPANY_NAMES),
  };
}
