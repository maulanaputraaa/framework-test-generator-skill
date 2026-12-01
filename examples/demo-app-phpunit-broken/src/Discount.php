<?php

namespace Acme;

class Discount
{
    /**
     * 10% discount for orders of 100 or more, otherwise no discount.
     */
    public function calculate(float $total): float
    {
        if ($total >= 100) {
            return $total * 0.1;
        }

        return 0.0;
    }
}
