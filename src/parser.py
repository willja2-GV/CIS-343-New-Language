from tokenType import TokenType
from errors import error_handling
from syntax import Expr as expr
from syntax import binary, literal, unary, grouping, variable
from syntax import Stmt
from syntax import expression, Print, Var, block, assign, If, Logical, While, Call, Function, Return
Stmt.block = block
Stmt.Print = Print
Stmt.expression = expression
Stmt.Var = Var
expr.binary = binary
expr.unary = unary
expr.literal = literal
expr.grouping = grouping
expr.variable = variable
expr.assign = assign
Stmt.If = If
expr.Logical = Logical
Stmt.While = While
expr.Call = Call
Stmt.Function = Function
Stmt.Return = Return

class Parser():
    class ParseError(RuntimeError):
        pass

    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def expression(self):
        return self.assignment()

    def declaration(self):
        try:
            if self.match(TokenType.FUN):
                return self.function("function")
            if self.match(TokenType.VAR):
                return self.vardeclaration()
            return self.statement()
        except self.ParseError:
            self.synchronize()
            return None

    def equality(self):
        expression = self.comparison()
        while self.match(TokenType.BANG_EQUAL, TokenType.EQUAL_EQUAL):
            operator = self.previous()
            right = self.comparison()
            expression = expr.binary(expression, operator, right)
        return expression

    def comparison(self):
        expression = self.term()
        while self.match(TokenType.GREATER, TokenType.GREATER_EQUAL, TokenType.LESS, TokenType.LESS_EQUAL):
            operator = self.previous()
            right = self.term()
            expression = expr.binary(expression, operator, right)
        return expression

    def term(self):
        expression = self.factor()
        while self.match(TokenType.MINUS, TokenType.PLUS):
            operator = self.previous()
            right = self.factor()
            expression = expr.binary(expression, operator, right)
        return expression

    def factor(self):
        expression = self.unary()
        while self.match(TokenType.SLASH, TokenType.STAR):
            operator = self.previous()
            right = self.unary()
            expression = expr.binary(expression, operator, right)
        return expression

    def unary(self):
        if self.match(TokenType.BANG, TokenType.MINUS, TokenType.DOLLAR):
            operator = self.previous()
            right = self.unary()
            return expr.unary(operator, right)
        return self.call()

    def call(self):
        expression = self.primary()
        while(True):
            if self.match(TokenType.LEFT_PAREN):
                expression = self.finishCall(expression)
            else:
                break
        return expression

    def finishCall(self, callee):
        arguments = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                if len(arguments) >= 255:
                    self.error(self.peek(), "Can't have more than 255 arguments.")
                arguments.append(self.expression())
                if not self.match(TokenType.COMMA):
                    break
        paren = self.consume(TokenType.RIGHT_PAREN, "Expect ')' after arguments.")
        return expr.Call(callee, paren, arguments)

    def primary(self):
        if (self.match(TokenType.FALSE)):
            return expr.literal(False)
        if (self.match(TokenType.TRUE)):
            return expr.literal(True)
        if (self.match(TokenType.NIL)): 
            return expr.literal(None)
        if (self.match(TokenType.NUMBER, TokenType.STRING)):
            return expr.literal(self.previous().literal);
        if (self.match(TokenType.IDENTIFIER)):
            return expr.variable(self.previous())
        if (self.match(TokenType.LEFT_PAREN)):
            expression = self.expression()
            self.consume(TokenType.RIGHT_PAREN, "Expect ')' after expression.")
            return expr.grouping(expression)
        raise self.error(self.peek(), "Expect expression.")

    def match(self, *types: TokenType):
        for type in types:
            if self.check(type):
                self.advance()
                return True
        return False

    def consume(self, type, message):
        if self.check(type):
            return self.advance()
        raise self.error(self.peek(), message)

    def check(self, type):
        if self.isatend():
            return False
        return self.peek().type == type 

    def advance(self):
        if not self.isatend():
            self.current += 1
        return self.previous()

    def isatend(self): 
        return self.peek().type == TokenType.EOF

    def peek(self):
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def error(self, token, message):
        error_handling.errors(token, message)
        return Parser.ParseError()

    def synchronize(self):
        self.advance()
        while not self.isatend():
            if self.previous().type == TokenType.SEMICOLON:
                return
            match self.peek().type:
                case TokenType.CLASS:
                    return
                case TokenType.FUN:
                    return
                case TokenType.VAR:
                    return
                case TokenType.FOR:
                    return
                case TokenType.IF:
                    return
                case TokenType.WHILE:
                    return
                case TokenType.PRINT:
                    return
                case TokenType.RETURN:
                    return
            self.advance()

    def parse(self):
        statement = []
        while not self.isatend():
            statement.append(self.declaration())
        return statement

    def statement(self):
        if self.match(TokenType.FOR):
            return self.forStatement()
        if self.match(TokenType.IF):
            return self.ifStatement()
        if self.match(TokenType.PRINT):
            return self.printStatement()
        if self.match(TokenType.RETURN):
            return self.returnStatement()
        if self.match(TokenType.WHILE):
            return self.whileStatement()
        if self.match(TokenType.LEFT_BRACE):
            return Stmt.block(self.block([]))
        return self.expressionStatement()

    def forStatement(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'for'.")
        if self.match(TokenType.SEMICOLON):
            initializer = None
        elif self.match(TokenType.VAR):
            initializer = self.vardeclaration()
        else:
            initializer = self.expressionStatement()
        condition = None
        if not self.check(TokenType.SEMICOLON):
            condition = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after loop condition.")
        increment = None
        if not self.check(TokenType.RIGHT_PAREN):
            increment = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after for clauses.")
        body = self.statement()
        if increment is not None:
            body = Stmt.block([body, Stmt.expression(increment)])
        if condition is None:
            condition = expr.literal(True)
        body = Stmt.While(condition, body)
        if initializer is not None:
            body = Stmt.block([initializer, body])
        return body
        
    def ifStatement(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'if'.")
        condition = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after if condition.")
        thenBranch = self.statement()
        elseBranch = None
        if self.match(TokenType.ELSE):
            elseBranch = self.statement()
        return Stmt.If(condition, thenBranch, elseBranch)

    def block(self, statements):
        while not self.check(TokenType.RIGHT_BRACE) and not self.isatend():
            statements.append(self.declaration())
        self.consume(TokenType.RIGHT_BRACE, "Expect '}' after block.")
        return statements

    def printStatement(self):
        value = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after expression.")
        return Stmt.Print(value)

    def returnStatement(self):
        keyword = self.previous()
        value = None
        if not self.check(TokenType.SEMICOLON):
            value = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after return value.")
        return Stmt.Return(keyword, value)
    
    def vardeclaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect variable name.")
        initializer = None
        if self.match(TokenType.EQUAL):
            initializer = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after variable declaration.")
        return Stmt.Var(name, initializer)

    def whileStatement(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'while'.")
        condition = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after condition.")
        body = self.statement()
        return Stmt.While(condition, body)

    def expressionStatement(self):
        expressions = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after expression.")
        return Stmt.expression(expressions)

    def function(self, kind):
        name = self.consume(TokenType.IDENTIFIER, "Expect " + kind + " name.")
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after " + kind + " name.")
        parameters = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                if len(parameters) >= 255:
                    self.error(self.peek(), "Can't have more than 255 parameters.")
                parameters.append(self.consume(TokenType.IDENTIFIER, "Expect parameter name."))
                if not self.match(TokenType.COMMA):
                    break
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after parameters.")
        self.consume(TokenType.LEFT_BRACE, "Expect '{' before " + kind + " body.")
        body = self.block([])
        return Stmt.Function(name, parameters, body)

    def assignment(self):
        expression = self.Or()
        if self.match(TokenType.EQUAL):
            equals = self.previous()
            value = self.assignment()
            if isinstance(expression, expr.variable):
                name = expression.name
                return expr.assign(name, value)
            self.error(equals, "Invalid assignment target.")
        return expression

    def Or(self):
        expression = self.And()
        while self.match(TokenType.OR):
            operator = self.previous()
            right = self.And()
            expression = expr.Logical(expression, operator, right)
        return expression

    def And(self):
        expression = self.equality()
        while self.match(TokenType.AND):
            operator = self.previous()
            right = self.equality()
            expression = expr.Logical(expression, operator, right)
        return expression

