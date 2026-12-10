from TempythonCallable import TempythonCallable
from environment import Environment
from Return import ReturnExcept

class TempythonFunction(TempythonCallable):
    def __init__(self, declaration, closure):
        self.declaration = declaration
        self.closure = closure


    def call(self, interpreter, arguments):
        environment = Environment(self.closure)
        i = 0
        while i < len(self.declaration.params):
            environment.define(self.declaration.params[i].lexeme, arguments[i])
            i += 1
        try:
            interpreter.executeBlock(self.declaration.body, environment)
        except ReturnExcept as return_value:
            return return_value.value
        return None

    def arity(self):
        return len(self.declaration.params)

    def toString(self):
        return f"<fn {self.declaration.name.lexeme} >"
