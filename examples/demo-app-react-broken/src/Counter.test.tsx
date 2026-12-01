import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import Counter from "./Counter";

// STUB TESTS — deliberately weak:
// - the first test renders the widget and asserts nothing: Vitest passes it
//   silently. A render-only test proves the component mounts, not that it
//   behaves. The assertion-count gate (scripts/assertion-count.py) catches it.
// - the second test only checks the initial render, never the interaction.
describe("Counter", () => {
  it("renders without crashing", () => {
    render(<Counter />);
  });

  it("shows the initial count", () => {
    render(<Counter />);
    expect(screen.getByText("Count: 0")).toBeInTheDocument();
  });
});
