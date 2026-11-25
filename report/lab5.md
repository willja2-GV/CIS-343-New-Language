Design choices: This section of project sticks to lox very closely. In the backend, naming schemes were changed for
    convenience. No departures were made from the previous grammar rules. Variable access before declaration is handled by returning Undefined variable and the line. Missing initializer in the declaration is handled by returning Undefined variable and the line. Redeclaration is allowed, so the new value will take precedence in the same scope.

Dependency/setup instructions for tests: The Lab5.txt file contains the test cases. Each test case
    should be copied to the src/scanner.tempython file one at a time. This should be run by typing py src/tempython.py src/scanner.tempython into the terminal. The output will be printed to the terminal after running the file.

Test Cases:
    The following test case confirms that variable declaration, access, and assignment work as intented. The expected output and actual output is below which matches the intention.
        var a = 20;
        print a;
            20
        var a = 20;
        {
        var a = 10;
        print a;
        }
        print a;
            10
            20

    The following test case confirms that inputs with unmatched braces in blocks will not evaluate. The expected output and actual output is below which matches the intention.
        {
        var a = "outer a";
        var b = "outer b";
            [line 3] Error at end: Expect '}' after block.
        var a = "outer a";
        var b = "outer b";
        }
            [line 3] Error at '}': Expect expression.

    The following test case confirms that invalid assignment targets will not evaluate. The expected output and actual output is below which matches the intention.
        1 = 2;
            [line 1] Error at '=': Invalid assignment target.
        a = 10;
            Undefined variable 'a'.
            [line 1]

Limitations/failing tests: All tests are working as intended. There may be limitations in that not all possible combinations
    were tested.

Block Scope Explanation:
    var a = "global a";
    var b = "global b";
    var c = "global c";
    {
    var a = "outer a";
    var b = "outer b";
    {
    var a = "inner a";
    print a;
    print b;
    print c;
    }
    print a;
    print b;
    print c;
    }
    print a;
    print b;
    print c;

    The test above gives the output:
    inner a
    outer b
    global c
    outer a
    outer b
    global c
    global a
    global b
    global c

    The first print comes within the scope where var a = "inner a"; defines a as being inner a for that scope and overrides the outer a defining. The next print comes within the scope where var b = "outer b"; defines b as being outer b for that scope. The next print has c not being redefined, so it continues to be global c. The next print comes within the scope where var a = "outer a"; for that scope. The next print comes within the scope where var b = "outer b"; for that scope. The next print has c not being redefined, so it continues to be global c. The rest of the prints are outside the scope of the brackets, so all of the variables are their global values.