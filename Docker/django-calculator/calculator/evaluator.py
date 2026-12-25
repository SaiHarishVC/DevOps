"""Recursive descent arithmetic parser. Never uses eval()."""
import re
from decimal import Decimal, DecimalException, localcontext

MAX_LENGTH = 200
TOKEN = re.compile(r"\s*(?:([0-9]+(?:\.[0-9]*)?|\.[0-9]+)|([-+*/()]))")


class CalculationError(ValueError):
    pass


def tokenize(text):
    text, pos, tokens = text.strip(), 0, []
    while pos < len(text):
        match = TOKEN.match(text, pos)
        if not match:
            raise CalculationError("Invalid character or number")
        number, operator = match.groups()
        tokens.append(Decimal(number) if number else operator)
        pos = match.end()
    return tokens


def evaluate(text):
    if len(text) > MAX_LENGTH:
        raise CalculationError("Expression is too long")
    tokens = tokenize(text)
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take():
        nonlocal pos
        token = peek()
        pos += 1
        return token

    def expression():  # term (+|- term)*
        value = term()
        while peek() in ("+", "-"):
            value = value + term() if take() == "+" else value - term()
        return value

    def term():  # factor (*|/ factor)*
        value = factor()
        while peek() in ("*", "/"):
            if take() == "*":
                value *= factor()
            else:
                divisor = factor()
                if divisor == 0:
                    raise CalculationError("Cannot divide by zero")
                value /= divisor
        return value

    def factor():  # number, unary sign, or parentheses
        token = take()
        if isinstance(token, Decimal):
            return token
        if token == "-":
            return -factor()
        if token == "+":
            return factor()
        if token == "(":
            value = expression()
            if take() != ")":
                raise CalculationError("Missing closing parenthesis")
            return value
        raise CalculationError("Invalid syntax")

    try:
        with localcontext() as ctx:
            ctx.prec = 28
            result = expression()
            if pos != len(tokens):
                raise CalculationError("Invalid syntax")
            ctx.prec = 15  # displayed precision
            result = +result
    except DecimalException:
        raise CalculationError("Number out of range")

    if result == 0:
        return "0"
    if not -20 < result.adjusted() < 20:
        return f"{result.normalize():e}"
    text = f"{result:f}"
    return text.rstrip("0").rstrip(".") if "." in text else text
