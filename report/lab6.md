Design choices: This section of project sticks to lox very closely. In the backend, naming schemes were changed for
    convenience. No departures were made from the previous grammar rules. Variable declaration used as the body of an if statement without braces is not allowed and it will give a detected error. This can be seen with the third test case. The dangling else problem is solved by assinging the else to the nearest if when parsing if/else statements. This can be seen with the fourth test case. The directly below this section parses for statements. The code makes use of desugaring where the front end is easier for users to write, and the backend translates the easier to write implementation into the already existing structure without having to make new stuctures for user driven capabilities. The code below makes use of Stmt.While and Stmt.block that were created for different functionality to implement for loops. Reusing these structures allowed the implementation of for without having to create new analogous structures.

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

Dependency/setup instructions for tests: The Lab6.txt file contains the test cases. Each test case
    should be copied to the src/scanner.tempython file one at a time. This should be run by typing py src/tempython.py src/scanner.tempython into the terminal. The output will be printed to the terminal after running the file.

Test Cases:
    The following test cases confirm that if/while, if without braces, the dangling else, and error catching works as intented. The expected output and actual output is below which matches the intention.
        var x = true;
        if (x == true)
            print x;

            True
        
        var x = 0;
        while (x <= 5){
            print x;
            x = x + 1;
        }

            0                
            1              
            2                
            3  
            4
            5

        if (true)
            var x = 10;

            [line 2] Error at 'var': Expect expression.
        
        var x = true;
        var y = false;
        if (x == true)
            print x;
            if (x == true or y == true)
                print y;
        else
            print x;

            True
            False

        var x = true;
        if (x == true
            print x;

            [line 3] Error at 'print': Expect ')' after if condition.

        var x = true;
        if x == true)
            print x;

            [line 2] Error at 'x': Expect '(' after 'if'.

    The following test cases confirm that for works as intented along with errors being caught. The expected output and actual output is below which matches the intention.
        for (var b = 1; b <= 5; b = 1 + b) {
            print b;
        }

            1
            2
            3
            4
            5

        for (var b = 1; b <= 5; b = 1 + b {
            print b;
        }

            [line 1] Error at '{': Expect ')' after for clauses.
            [line 3] Error at '}': Expect expression.

        for var b = 1; b <= 5; b = 1 + b) {
            print b;
        }

            [line 1] Error at 'var': Expect '(' after 'for'.
            [line 1] Error at ')': Expect ';' after expression.
            [line 3] Error at '}': Expect expression.

    The following test cases confirm that and/or works as intented. The expected output and actual output is below which matches the intention.
        var sell_asset = false;
        var debt = 100;
        var asset = 50;
        var declared_bankruptcy = false;
        if ((debt > 0 and asset >= debt) or declared_bankruptcy)
            sell_asset = true;
        print sell_asset;

            False

Limitations/failing tests: All tests are working as intended. There may be limitations in that not all possible combinations
    were tested.