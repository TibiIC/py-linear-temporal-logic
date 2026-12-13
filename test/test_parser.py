import unittest
from py_ltl.formula import LTLFormula
from py_ltl.string_parser import LTLStringParser
from py_ltl.formula import (
    AtomicProposition, Not, And, Or, Until, Next, Globally, Eventually, Implies, Prev, Top, Bottom
)


class TestLTLStringParser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = LTLStringParser()

    def test_parse_atomic(self):
        """Test parsing a simple atomic proposition using LTLFormula.parse()."""
        parsed = LTLFormula.parse("p", self.parser)
        self.assertIsInstance(parsed, AtomicProposition)
        self.assertEqual(parsed.name, "p")

    def test_parse_not(self):
        """Test parsing negation (¬p) using LTLFormula.parse()."""
        parsed = LTLFormula.parse("¬p", self.parser)
        self.assertIsInstance(parsed, Not)
        self.assertIsInstance(parsed.formula, AtomicProposition)
        self.assertEqual(parsed.formula._name, "p")

    def test_parse_and(self):
        """Test parsing conjunction (p ∧ q) using LTLFormula.parse()."""
        parsed = LTLFormula.parse("(p ∧ q)", self.parser)
        self.assertIsInstance(parsed, And)
        self.assertIsInstance(parsed.left, AtomicProposition)
        self.assertIsInstance(parsed.right, AtomicProposition)
        self.assertEqual(parsed.left._name, "p")
        self.assertEqual(parsed.right._name, "q")

    def test_parse_or(self):
        """Test parsing disjunction (p ∨ q) using LTLFormula.parse()."""
        parsed = LTLFormula.parse("(p ∨ q)", self.parser)
        self.assertIsInstance(parsed, Or)
        self.assertEqual(parsed.left._name, "p")
        self.assertEqual(parsed.right._name, "q")

    def test_parse_until(self):
        """Test parsing until operator (p U q) using LTLFormula.parse()."""
        parsed = LTLFormula.parse("(p U q)", self.parser)
        self.assertIsInstance(parsed, Until)
        self.assertEqual(parsed.left._name, "p")
        self.assertEqual(parsed.right._name, "q")

    def test_parse_next(self):
        """Test parsing next operator (◯p) using LTLFormula.parse()."""
        parsed = LTLFormula.parse("◯p", self.parser)
        self.assertIsInstance(parsed, Next)
        self.assertIsInstance(parsed.formula, AtomicProposition)
        self.assertEqual(parsed.formula._name, "p")

    def test_parse_globally(self):
        """Test parsing globally operator (□p) using LTLFormula.parse()."""
        parsed = LTLFormula.parse("□p", self.parser)
        self.assertIsInstance(parsed, Globally)
        self.assertEqual(parsed.formula._name, "p")

    def test_parse_eventually(self):
        """Test parsing eventually operator (◇p) using LTLFormula.parse()."""
        parsed = LTLFormula.parse("◇p", self.parser)
        self.assertIsInstance(parsed, Eventually)
        self.assertEqual(parsed.formula._name, "p")

    def test_parse_nested_expression(self):
        """Test parsing a more complex nested formula: (p ∧ (◇q)) using LTLFormula.parse()."""
        parsed = LTLFormula.parse("(p ∧ ◇(q))", self.parser)
        self.assertIsInstance(parsed, And)
        self.assertEqual(parsed.left._name, "p")
        self.assertIsInstance(parsed.right, Eventually)
        self.assertEqual(parsed.right.formula._name, "q")

    def test_parse_deeply_nested_expression(self):
        """Test parsing a deeply nested formula: (□(p → (q U r))) using LTLFormula.parse()."""
        parsed = LTLFormula.parse("□(p U (q U r))", self.parser)
        self.assertIsInstance(parsed, Globally)
        self.assertIsInstance(parsed.formula, Until)
        self.assertEqual(parsed.formula.left._name, "p")
        self.assertIsInstance(parsed.formula.right, Until)
        self.assertEqual(parsed.formula.right.left._name, "q")
        self.assertEqual(parsed.formula.right.right._name, "r")

    def test_invalid_formula(self):
        """Test that invalid formulas raise an exception when using LTLFormula.parse()."""
        with self.assertRaises(Exception):
            LTLFormula.parse("p & q", self.parser)  # Invalid symbol "&"

        with self.assertRaises(Exception):
            LTLFormula.parse("()", self.parser)  # Empty brackets

    def assertParsesTo(self, text, expected):
        self.assertEqual(str(LTLFormula.parse(text, self.parser)), str(expected))

    def test_precedence(self):
        """∧ binds tighter than ∨, which binds tighter than →; unary operators bind tightest."""
        p, q, r = AtomicProposition("p"), AtomicProposition("q"), AtomicProposition("r")
        self.assertParsesTo("p ∨ q ∧ r", Or(p, And(q, r)))
        self.assertParsesTo("p ∧ q → r", Implies(And(p, q), r))
        self.assertParsesTo("¬p ∧ q", And(Not(p), q))
        self.assertParsesTo("p U q ∧ r", And(Until(p, q), r))

    def test_chains(self):
        """∧ and ∨ chains associate to the left; U and → to the right; no operand is dropped."""
        p, q, r = AtomicProposition("p"), AtomicProposition("q"), AtomicProposition("r")
        self.assertParsesTo("p ∧ q ∧ r", And(And(p, q), r))
        self.assertParsesTo("p ∨ q ∨ r", Or(Or(p, q), r))
        self.assertParsesTo("p U q U r", Until(p, Until(q, r)))
        self.assertParsesTo("p → q → r", Implies(p, Implies(q, r)))

    def test_nested_unary(self):
        p = AtomicProposition("p")
        self.assertParsesTo("¬◯p", Not(Next(p)))
        self.assertParsesTo("□◇p", Globally(Eventually(p)))
        self.assertParsesTo("P p", Prev(p))

    def test_constants(self):
        self.assertIsInstance(LTLFormula.parse("⊤", self.parser), Top)
        self.assertIsInstance(LTLFormula.parse("⊥", self.parser), Bottom)
        self.assertParsesTo("⊤ ∧ ⊥", And(Top(), Bottom()))

    def test_identifiers(self):
        """Identifiers may contain digits and underscores; U and P alone are operators, inside a name they are not."""
        parsed = LTLFormula.parse("door_open U x1", self.parser)
        self.assertIsInstance(parsed, Until)
        self.assertEqual(parsed.left.name, "door_open")
        self.assertEqual(parsed.right.name, "x1")
        self.assertEqual(LTLFormula.parse("Pq", self.parser).name, "Pq")
        with self.assertRaises(Exception):
            LTLFormula.parse("U", self.parser)


if __name__ == "__main__":
    unittest.main()