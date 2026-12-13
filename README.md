# ltlkit

A Python library for representing, parsing and formatting Linear Temporal Logic (LTL) formulas.

## Installation

```bash
pip install ltlkit
```

The package installs as `ltlkit` and is imported as `py_ltl`. The source is at
[TibiIC/py-linear-temporal-logic](https://github.com/TibiIC/py-linear-temporal-logic).

## Usage

```python
from py_ltl.formula import LTLFormula
from py_ltl.string_parser import LTLStringParser

parser = LTLStringParser()
formula = LTLFormula.parse("□(p → ◯(q U r))", parser)
print(formula)  # □((p → ◯((q U r))))
```

## Syntax of the string parser

| Formula | Written |
|---|---|
| atomic proposition | an identifier, such as `p`, `door_open` or `x1` (not `U` or `P` alone) |
| true, false | `⊤`, `⊥` |
| not | `¬φ` |
| next, previous | `◯φ`, `P φ` |
| globally, eventually | `□φ`, `◇φ` |
| until | `φ U ψ` |
| and, or | `φ ∧ ψ`, `φ ∨ ψ` |
| implies | `φ → ψ` |

From the tightest binding to the loosest, the operators are the unary ones, then `U`, `∧`, `∨` and `→`. `∧` and `∨`
group to the left, `U` and `→` to the right, and parentheses group as usual.

## Structure

- `py_ltl.formula` has the formula classes (`AtomicProposition`, `Not`, `And`, `Or`, `Implies`, `Next`, `Prev`,
  `Globally`, `Eventually`, `Until`, `Top`, `Bottom`).
- `py_ltl.parser` and `py_ltl.formatter` define the interfaces for parsers and formatters, so that other syntaxes
  can be read and written.
- `py_ltl.string_parser` is the parser above.

## Licence

MIT.
