import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

// With `globals: false` in vitest.config.ts, Testing Library's automatic
// cleanup does not register itself (it needs a global afterEach), so render
// output from one test leaks into the next and getByText finds duplicates.
// Register cleanup explicitly.
afterEach(() => {
  cleanup();
});
