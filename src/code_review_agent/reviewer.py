import ast
import os
from dataclasses import dataclass
from typing import List, Optional

from rich.console import Console
from rich.table import Table
from rich.panel import Panel


@dataclass
class ReviewFinding:
    category: str
    message: str
    location: Optional[str] = None


@dataclass
class ReviewResult:
    file_path: str
    findings: List[ReviewFinding]


class ReviewEngine:
    SUPPORTED_EXTENSIONS = {".py"}

    def review_path(self, path: str) -> ReviewResult:
        extension = os.path.splitext(path)[1].lower()
        if extension == ".py":
            return self.review_file(path)
        return ReviewResult(
            file_path=path,
            findings=[
                ReviewFinding(
                    category="unsupported",
                    message=f"No review rules available for {extension} files."
                )
            ],
        )

    def review_file(self, file_path: str) -> ReviewResult:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as handle:
            text = handle.read()
        return self.review_text(text, file_path)

    def review_text(self, text: str, file_path: str) -> ReviewResult:
        extension = os.path.splitext(file_path)[1].lower()
        findings: List[ReviewFinding] = []
        if extension == ".py":
            findings.extend(self._review_python(text))
        else:
            findings.append(
                ReviewFinding(
                    category="unsupported",
                    message=f"No review rules available for {extension} files."
                )
            )
        if not findings:
            findings.append(
                ReviewFinding(
                    category="positive",
                    message="No issues found. The file looks good."
                )
            )
        return ReviewResult(file_path=file_path, findings=findings)

    def _review_python(self, text: str) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        try:
            tree = ast.parse(text)
        except SyntaxError as exc:
            findings.append(
                ReviewFinding(
                    category="correctness",
                    message=f"Syntax error: {exc.msg} at line {exc.lineno}",
                    location=f"line {exc.lineno}",
                )
            )
            return findings

        findings.extend(self._comment_checks(text))
        findings.extend(self._python_ast_checks(tree))
        findings.extend(self._complexity_checks(tree))
        return findings

    def _comment_checks(self, text: str) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        for index, line in enumerate(text.splitlines(), start=1):
            if "TODO" in line or "FIXME" in line:
                findings.append(
                    ReviewFinding(
                        category="maintainability",
                        message=line.strip(),
                        location=f"line {index}",
                    )
                )
        return findings

    def _python_ast_checks(self, tree: ast.AST) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                findings.extend(self._review_function(node))
            if isinstance(node, ast.ClassDef):
                findings.extend(self._review_class(node))
            if isinstance(node, ast.ExceptHandler):
                findings.extend(self._review_exception(node))
        return findings

    def _review_function(self, node: ast.FunctionDef) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        name = node.name
        if not ast.get_docstring(node):
            findings.append(
                ReviewFinding(
                    category="readability",
                    message=f"Function '{name}' is missing a docstring.",
                    location=f"line {node.lineno}",
                )
            )
        if len(node.body) > 40:
            findings.append(
                ReviewFinding(
                    category="maintainability",
                    message=f"Function '{name}' is long ({len(node.body)} top-level statements). Consider refactoring.",
                    location=f"line {node.lineno}",
                )
            )
        for arg in node.args.args:
            if arg.arg != "self" and arg.annotation is None:
                findings.append(
                    ReviewFinding(
                        category="readability",
                        message=f"Parameter '{arg.arg}' in function '{name}' has no type annotation.",
                        location=f"line {node.lineno}",
                    )
                )
        if node.returns is None:
            findings.append(
                ReviewFinding(
                    category="readability",
                    message=f"Function '{name}' has no return type annotation.",
                    location=f"line {node.lineno}",
                )
            )
        return findings

    def _review_class(self, node: ast.ClassDef) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        if not ast.get_docstring(node):
            findings.append(
                ReviewFinding(
                    category="readability",
                    message=f"Class '{node.name}' is missing a docstring.",
                    location=f"line {node.lineno}",
                )
            )
        return findings

    def _review_exception(self, node: ast.ExceptHandler) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        if node.type is None:
            findings.append(
                ReviewFinding(
                    category="correctness",
                    message="Bare except clause detected. Use specific exception types.",
                    location=f"line {node.lineno}",
                )
            )
        elif isinstance(node.type, ast.Tuple):
            findings.append(
                ReviewFinding(
                    category="correctness",
                    message="Tuple exception handling may hide errors. Consider separate except clauses.",
                    location=f"line {node.lineno}",
                )
            )
        return findings

    def _complexity_checks(self, tree: ast.AST) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.With, ast.AsyncWith, ast.AsyncFor)):
                depth = self._nesting_depth(node)
                if depth >= 4:
                    findings.append(
                        ReviewFinding(
                            category="maintainability",
                            message=f"Deep nesting ({depth}) detected in control flow. Flatten complex logic where possible.",
                            location=f"line {node.lineno}",
                        )
                    )
        return findings

    def _nesting_depth(self, node: ast.AST, level: int = 1) -> int:
        max_depth = level
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.Try, ast.With, ast.AsyncWith, ast.AsyncFor)):
                max_depth = max(max_depth, self._nesting_depth(child, level + 1))
        return max_depth

    def print_result(self, result: ReviewResult, verbose: bool = False) -> None:
        console = Console()
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Category", style="cyan", width=16)
        table.add_column("Message", overflow="fold")
        table.add_column("Location", style="green", width=12)

        has_issue = any(f.category != "positive" for f in result.findings)
        header = f"Review: {result.file_path}"
        if not has_issue:
            header = f"✅ {header}"
        console.print(Panel(header, style="bold white on blue"))

        for finding in result.findings:
            if not verbose and finding.category == "readability":
                style = "yellow"
            elif finding.category in {"correctness", "maintainability"}:
                style = "red"
            elif finding.category == "positive":
                style = "green"
            else:
                style = "white"
            table.add_row(f"[{style}]{finding.category}[/{style}]", finding.message, finding.location or "-")

        console.print(table)
        console.print()
