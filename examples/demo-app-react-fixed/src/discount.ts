/** 10% discount for orders of 100 or more, otherwise no discount. */
export function calculateDiscount(total: number): number {
  if (total >= 100) {
    return total * 0.1;
  }
  return 0;
}
