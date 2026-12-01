import { formatPrice } from "./api";

test("formats prices as whole INR amounts", () => {
    expect(formatPrice(1299)).toBe("₹1,299");
});
