from lox.expr import AssignExpr, VariableExpr
from lox.stmt import BlockStmt, VarStmt
from .stmt import *
from .expr import *
from .interpreter import Interpreter
from .lox import resolver_error
from typing import List

class Resolver(ExprVisitor,StmtVisitor):
    def __init__(self, interpreter: Interpreter) -> None:
        self.interpreter = interpreter
        self.scopes = []


    def visit_block_stmt(self, stmt: BlockStmt) -> None:
        self.begin_scope()
        self.resolve(stmt.statements)
        self.end_scope()

    def begin_scope(self) -> None:
        self.scopes.append({})

    def end_scope(self) -> None:
        self.scopes.pop()

    def resolve(self, statements: List[Stmt]) -> None:
        for statement in statements:
            self.resolve_stmt(statement)

    def resolve_stmt(self, stmt: Stmt) -> None:
        stmt.accept(self)

    def resolve_expr(self, expr: Expr) -> None:
        expr.accept(self)

    def visit_var_stmt(self, stmt: VarStmt) -> None:
        self.declare(stmt.name)
        if stmt.initializer != None:
            self.resolve_expr(stmt.initializer)
        self.define(stmt.name)

    def declare(self, name: Token) -> None:
        if len(self.scopes) == 0: return

        self.scopes[-1][name.lexeme] = False

    def define(self, name: Token) -> None:
        if len(self.scopes) == 0: return

        self.scopes[-1][name.lexeme] = True

    def visit_variable_expr(self, expr: VariableExpr) -> None:
        if len(self.scopes) > 0 and self.scopes[-1].get(expr.name.lexeme) is False:
            resolver_error(expr.name, "Can't read local variable in its own initializer.")
        self.resolve_local(expr, expr.name)

    def resolve_local(self, expr: Expr, name: Token):
        for i in range(len(self.scopes)-1,-1,-1):
            if name.lexeme in self.scopes[i]:
                self.interpreter.resolve(expr, len(self.scopes) - 1 - i)
                return
            
    def visit_assign_expr(self, expr: AssignExpr):
        self.resolve_expr(expr.value)
        self.resolve_local(expr, expr.name)