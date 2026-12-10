from tokenType import TokenType
from errors import error_handling
from errors import RuntimeError
from environment import Environment
from TempythonCallable import TempythonCallable
from TempythonFunction import TempythonFunction
from Return import ReturnExcept
import time

class Interpreter():
    def __init__(self, visitor):
        self.visitor = visitor
        self.globals = Environment()
        self.environment = self.globals

    class Interpreter():
        def __init__(self):
            self.globals.define("clock", TempythonCallable())

            class TempythonCallable():
                def arity(self):
                    return 0
                def call(self, interpreter, arguments):
                    return float(int(time.time() * 1000)) / 1000.0
                def __str__(self):
                    return "<native fn>"

    def interpret(self, statements):
        try:
            for statement in statements:
                self.execute(statement)
        except RuntimeError as error:
            error_handling.runtimeError(error)

    def visitLiteralExpr(self, experssion):
        return experssion.value

    def visitLogicalExpr(self, expression):
        left = self.evaluate(expression.left)
        if expression.operator.type == TokenType.OR:
            if self.isTruthy(left):
                return left
            else:
                if not self.isTruthy(left):
                    return left
        return self.evaluate(expression.right)

    def visitGroupingExpr(self, expression):
        return self.evaluate(expression.expression)

    def evaluate(self, expression):
        return expression.accept(self)

    def execute(self, Stmt):
        Stmt.accept(self)

    def executeBlock(self, statements, environment):
        previous = self.environment
        try:
            self.environment = environment
            for statement in statements:
                self.execute(statement)
        finally:
            self.environment = previous

    def visitBlockStmt(self, Stmt):
        self.executeBlock(Stmt.statements, Environment(self.environment))
        return None

    def visitExpressionStmt(self, Stmt):
        self.evaluate(Stmt.expression)
        return None

    def visitFunctionStmt(self, Stmt):
        function = TempythonFunction(Stmt, self.environment)
        self.environment.define(Stmt.name.lexeme, function)
        return None

    def visitIfStmt(self, Stmt):
        if self.isTruthy(self.evaluate(Stmt.condition)):
            self.execute(Stmt.thenBranch)
        elif Stmt.elseBranch is not None:
            self.execute(Stmt.elseBranch)
        return None

    def visitPrintStmt(self, Stmt):
        value = self.evaluate(Stmt.expression)
        print(self.stringify(value))
        return None

    def visitReturnStmt(self, Stmt):
        value = None
        if Stmt.value is not None:
            value = self.evaluate(Stmt.value)
        raise ReturnExcept(value)

    def visitVarStmt(self, Stmt):
        value = None
        if Stmt.initializer is not None:
            value = self.evaluate(Stmt.initializer)
        self.environment.define(Stmt.name.lexeme, value)
        return None

    def visitWhileStmt(self, Stmt):
        while self.isTruthy(self.evaluate(Stmt.condition)):
            self.execute(Stmt.body)
        return None

    def visitAssignExpr(self, expr):
        value = self.evaluate(expr.value)
        self.environment.assign(expr.name, value)
        return value

    def visitUnaryExpr(self, expression):
        right = self.evaluate(expression.right)
        if expression.operator.type == TokenType.BANG:
            return not self.isTruthy(right)
        if expression.operator.type == TokenType.MINUS:
            self.checkNumberOperand(expression.operator, right)
            return -float(right)
        if expression.operator.type == TokenType.DOLLAR:
            return isinstance(right, float) and right % 1 == 0
        return None

    def visitVariableExpr(self, expr):
        return self.environment.get(expr.name)

    def checkNumberOperand(self, operator, operand):
        if isinstance(operand, float):
            return True
        raise RuntimeError(operator, "Operand must be a number.")

    def checkNumberOperands(self, operator, left, right):
        if isinstance(left, (float, bool)) and isinstance(right, (float, bool)):
            return True
        raise RuntimeError(operator, "Operands must be numbers.")

    def isTruthy(self, object):
        if object is None:
            return False
        if isinstance(object, bool):
            return bool(object)
        return True

    def isEqual(self, a, b):
        if a is None and b is None:
            return True
        if a is None:
            return False
        return a == b

    def stringify(self, object):
        if object is None:
            return "nil"
        if isinstance(object, float):
            text = str(object)
            if text.endswith(".0"):
                text = text[0:-2]
            return text
        return str(object)

    def convertValue(self, value):
        if isinstance(value, bool):
            return float(value)
        return value

    def visitBinaryExpr(self, expression):
        left =  self.evaluate(expression.left)
        right =  self.evaluate(expression.right)
        if expression.operator.type == TokenType.GREATER:
            self.checkNumberOperands(expression.operator, left, right)
            return self.convertValue(left) > self.convertValue(right)
        if expression.operator.type == TokenType.GREATER_EQUAL:
            self.checkNumberOperands(expression.operator, left, right)
            return self.convertValue(left) >= self.convertValue(right)
        if expression.operator.type == TokenType.LESS:
            self.checkNumberOperands(expression.operator, left, right)
            return self.convertValue(left) < self.convertValue(right)
        if expression.operator.type == TokenType.LESS_EQUAL:
            self.checkNumberOperands(expression.operator, left, right)
            return self.convertValue(left) <= self.convertValue(right)
        if expression.operator.type == TokenType.MINUS:
            self.checkNumberOperands(expression.operator, left, right)
            return self.convertValue(left) - self.convertValue(right)
        if expression.operator.type == TokenType.PLUS:
            if (isinstance(left, (float, bool)) and isinstance(right, (float, bool))):
                return self.convertValue(left) + self.convertValue(right)
            if isinstance(left, str) and isinstance(right, str):
                return str(left) + str(right)
            raise RuntimeError(expression.operator, "Operands must be two numbers or two strings.")
        if expression.operator.type == TokenType.SLASH:
            self.checkNumberOperands(expression.operator, left, right)
            if right == 0:
                raise RuntimeError(expression.operator, "Divide by 0 Error.")
            return self.convertValue(left) / self.convertValue(right)
        if expression.operator.type == TokenType.STAR:
            self.checkNumberOperands(expression.operator, left, right)
            return self.convertValue(left) * self.convertValue(right)
        if expression.operator.type == TokenType.BANG_EQUAL:
            return not self.isEqual(left, right)
        if expression.operator.type == TokenType.EQUAL_EQUAL:
            return self.isEqual(left, right)
        return None

    def visitCallExpr(self, expression):
        callee = self.evaluate(expression.callee)
        arguments = []
        for argument in expression.arguments: 
            arguments.append(self.evaluate(argument))
        if not isinstance(callee, TempythonCallable):
            raise RuntimeError(expression.paren, "Can only call functions and classes.")
        function = callee
        if len(arguments) != function.arity():
            raise RuntimeError(expression.paren, f"Expected {function.arity()} arguments but got {len(arguments)}.")
        return function.call(self, arguments)

    