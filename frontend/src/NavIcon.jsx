// Line icons for the menu (decorative; the label carries the meaning).
const PATHS = {
  overview: "M3 11l9-8 9 8M5 10v10h14V10",
  pestel: "M12 3a9 9 0 100 18 9 9 0 000-18zM3 12h18M12 3c3 3 3 15 0 18-3-3-3-15 0-18z",
  industry: "M4 20V10l5 3V9l5 3V4h6v16z",
  operation: "M12 8a4 4 0 100 8 4 4 0 000-8zM12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2",
  financial: "M4 20V12M10 20V5M16 20v-9M2 20h20",
  insights: "M9 18h6M10 21h4M12 3a6 6 0 00-4 10c1 1 1 2 1 2h6s0-1 1-2a6 6 0 00-4-10z",
  jobs: "M4 8h16v12H4zM9 8V4h6v4",
  sources: "M5 4h14v16H5zM8 8h8M8 12h8M8 16h5",
  glossary: "M4 5a2 2 0 012-2h14v16H6a2 2 0 00-2 2zM4 19V5",
  team: "M9 11a3.5 3.5 0 100-7 3.5 3.5 0 000 7zM2 20c0-4 3-6 7-6s7 2 7 6M17 5a3 3 0 010 6M18 14c2.5.5 4 2.5 4 6",
};

export default function NavIcon({ id }) {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
      strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d={PATHS[id]} />
    </svg>
  );
}
