from functools import reduce

from pyparsing import Keyword, Literal, MatchFirst, Regex, infix_notation, OpAssoc

from py_ltl.formula import AtomicProposition, Not, And, Implies, Or, Until, Next, Globally, Eventually, Prev, Top, \
    Bottom
from py_ltl.parser import ILTLParser

# Letters used as operators cannot also be atomic propositions.
RESERVED = {"U", "P"}

UNARY = {"¬": Not, "◯": Next, "P": Prev, "□": Globally, "◇": Eventually}


class LTLStringParser(ILTLParser):
    """
    Parser for LTL formulas from strings using pyparsing.

    Atomic propositions are identifiers (letters, digits and underscores, not starting with a digit), other than
    the operator letters U and P. ⊤ and ⊥ are the constants true and false. From the tightest binding to the
    loosest, the operators are the unary ¬, ◯ (next), P (previous), □ (globally) and ◇ (eventually); U (until,
    right-associative); ∧ and ∨ (left-associative); and → (right-associative). Parentheses group as usual.
    """

    def __init__(self):
        reserved = "|".join(sorted(RESERVED))
        identifier = Regex(rf"(?!(?:{reserved})(?![A-Za-z0-9_]))[A-Za-z_][A-Za-z0-9_]*")
        operand = (Literal("⊤").set_parse_action(lambda: Top())
                   | Literal("⊥").set_parse_action(lambda: Bottom())
                   | identifier.set_parse_action(self._parse_atomic))

        unary_op = MatchFirst([Keyword(op) if op.isalpha() else Literal(op) for op in UNARY])
        self.expression = infix_notation(operand, [
            (unary_op, 1, OpAssoc.RIGHT, self._parse_unary),
            (Keyword("U"), 2, OpAssoc.RIGHT, self._parse_until),
            (Literal("∧"), 2, OpAssoc.LEFT, self._fold(And)),
            (Literal("∨"), 2, OpAssoc.LEFT, self._fold(Or)),
            (Literal("→"), 2, OpAssoc.RIGHT, self._parse_implies),
        ])

    @staticmethod
    def _parse_atomic(tokens):
        return AtomicProposition(tokens[0])

    @staticmethod
    def _parse_unary(tokens):
        op, operand = tokens[0]
        return UNARY[op](operand)

    @staticmethod
    def _fold(cls):
        # A left-associative chain a ∧ b ∧ c arrives as one group [a, ∧, b, ∧, c].
        return lambda tokens: reduce(cls, tokens[0][2::2], tokens[0][0])

    @staticmethod
    def _parse_until(tokens):
        left, _, right = tokens[0]
        return Until(left, right)

    @staticmethod
    def _parse_implies(tokens):
        left, _, right = tokens[0]
        return Implies(left, right)

    def parse(self, expression: str):
        """Parse a string into an LTL formula object."""
        return self.expression.parse_string(expression, parse_all=True)[0]
