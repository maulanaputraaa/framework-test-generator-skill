import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import Counter from "./Counter";

// MEANINGFUL TESTS — assert state before and after the interaction.
// The click test kills the Counter mutants the broken suite survived:
// - onClick → () => undefined dies (count never becomes 1)
// - c + 1 → c - 1 dies (count becomes -1, not 1)
describe("Counter", () => {
  it("shows the initial count", () => {
    render(<Counter />);
    expect(screen.getByText("Count: 0")).toBeInTheDocument();
  });

  it("increments the count when the button is clicked", async () => {
    const user = userEvent.setup();
    render(<Counter />);
    await user.click(screen.getByRole("button", { name: "Increment" }));
    expect(screen.getByText("Count: 1")).toBeInTheDocument();
  });

  it("increments twice on two clicks", async () => {
    const user = userEvent.setup();
    render(<Counter />);
    const button = screen.getByRole("button", { name: "Increment" });
    await user.click(button);
    await user.click(button);
    expect(screen.getByText("Count: 2")).toBeInTheDocument();
  });
});
