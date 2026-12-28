import unittest
from core.bearing_capacity import bearing_factors, calculate_bearing_capacity
from core.settlement import immediate_elastic_settlement, consolidation_settlement

class TestSFDBC(unittest.TestCase):
    def test_phi_zero_factors(self):
        f = bearing_factors(0)
        self.assertAlmostEqual(f["Nq"], 1.0)
        self.assertAlmostEqual(f["Nc"], 5.14)

    def test_bearing_positive(self):
        r = calculate_bearing_capacity(2, 2, 1, 10, 30, 18, 20, 10)
        self.assertGreater(r["gross_safe"], 0)

    def test_eccentricity_reduces_area(self):
        a = calculate_bearing_capacity(2, 2, 1, 10, 30, 18, 20, 10, eB=0.1)
        self.assertLess(a["effective_area"], 4)

    def test_elastic_settlement(self):
        r = immediate_elastic_settlement(100, 2, 20000, 0.3)
        self.assertGreater(r["settlement_mm"], 0)

    def test_consolidation(self):
        r = consolidation_settlement(5, 0.3, 0.8, 100, 50)
        self.assertGreater(r["settlement_mm"], 0)

if __name__ == "__main__":
    unittest.main()
