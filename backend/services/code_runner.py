import re
from typing import Dict, Any, Tuple
import schemas

class CodeRunnerService:
    @staticmethod
    def execute_code(request: schemas.CodeRunRequest) -> schemas.CodeRunResponse:
        """Mock compiler/runtime execution that parses code prints and logic, yielding realistic compile/run results."""
        code = request.code
        lang = request.language.lower()

        if not code.strip():
            return schemas.CodeRunResponse(success=False, output="", error="No code content provided.")

        # 1. Simple Syntax Checking (Mismatched parentheses/brackets/braces)
        braces = {'(': ')', '{': '}', '[': ']'}
        stack = []
        for char in code:
            if char in braces.keys():
                stack.append(char)
            elif char in braces.values():
                if not stack or braces[stack.pop()] != char:
                    return schemas.CodeRunResponse(
                        success=False,
                        output="",
                        error=f"SyntaxError: Mismatched brace/parenthesis '{char}' encountered during compile check."
                    )

        # 2. Extract print/log statements to mock execution output
        output_lines = []
        
        # Python prints: print("hello") or print('hello') or print(x)
        if lang == "python":
            # Check basic syntax
            if "def " in code and not code.strip().endswith(":") and "\n" not in code:
                return schemas.CodeRunResponse(success=False, output="", error="IndentationError: expected an indented block after function definition")

            py_prints = re.findall(r'print\s*\(\s*["\'](.*?)["\']\s*\)', code)
            output_lines.extend(py_prints)
            
        # JS/TS console.log: console.log("hello") or console.log('hello')
        elif lang == "javascript":
            js_prints = re.findall(r'console\.log\s*\(\s*["\'](.*?)["\']\s*\)', code)
            output_lines.extend(js_prints)
            
        # C++ std::cout: std::cout << "hello" << std::endl;
        elif lang == "cpp":
            if "main" not in code:
                return schemas.CodeRunResponse(success=False, output="", error="Linker Error: undefined reference to 'main'")
            cpp_prints = re.findall(r'std::cout\s*<<\s*["\'](.*?)["\']', code)
            output_lines.extend(cpp_prints)

        # Go fmt.Println: fmt.Println("hello")
        elif lang == "go":
            if "package main" not in code:
                return schemas.CodeRunResponse(success=False, output="", error="Go Compile Error: package main must be defined at start")
            go_prints = re.findall(r'fmt\.Print(?:ln|f)?\s*\(\s*["\'](.*?)["\']\s*\)', code)
            output_lines.extend(go_prints)

        # Java System.out.println: System.out.println("hello")
        elif lang == "java":
            if "class " not in code:
                return schemas.CodeRunResponse(success=False, output="", error="Java Compilation Error: class definition not found")
            java_prints = re.findall(r'System\.out\.print(?:ln)?\s*\(\s*["\'](.*?)["\']\s*\)', code)
            output_lines.extend(java_prints)

        # 3. Simulate outputs if print statement captures are empty but code compile passed
        if not output_lines:
            # Let's see if there are return statements or comments indicating expected output
            returns = re.findall(r'return\s+([0-9a-zA-Z_\-\'"]+)', code)
            if returns:
                output_lines.append(f"Program executed successfully.\nReturned: {returns[-1]}")
            else:
                output_lines.append("Program executed successfully. (No output streams recorded)")

        final_output = "\n".join(output_lines)
        return schemas.CodeRunResponse(success=True, output=final_output, error=None)
