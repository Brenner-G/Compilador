from lex import tokenizar

def ler_arquivo(caminho):
    try:
        with open(caminho, 'r') as f:
            conteudo = f.read()
        return conteudo
    except FileNotFoundError:
        print("File not found!")

class ErroSintatico(Exception):
    pass

class Parser:
    def __init__(self,tokens):
        self.tokens = tokens
        self.pos = 0
    
    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        else:
            return None

    def avancar(self):
        tokens = self.peek()
        self.pos += 1
        return tokens
    
    def match(self,tipo_esperado,lexema_esperado=None):
        atual = self.peek()
        if atual is None:
            raise ErroSintatico(f"Fim inesperado do arquivo")
        tipo, lexema, linha = atual
        if tipo != tipo_esperado:
            raise ErroSintatico(f"Erro sintático na linha {linha}: esperava {tipo_esperado}, encontrado {tipo} ('{lexema}')")
        if lexema_esperado is not None and lexema != lexema_esperado:
            raise ErroSintatico(f"Erro sintático na linha {linha}: esperava {tipo_esperado}, encontrado {tipo} ('{lexema}')")
        return self.avancar()

    def parse_program(self):
        while self.peek() != None:
            self.parse_class()
            self.match("SEMI")

    def parse_class(self):
        self.match('palavra reservada', 'class')

        self.match('TYPE_ID')

        token_atual = self.peek()
        if token_atual is not None and token_atual[0] == 'palavra reservada' and token_atual[1] == 'inherits':
            self.match('palavra reservada','inherits')
            self.match('TYPE_ID')

        self.match('LBRACE')
        token_atual = self.peek()
        while token_atual is not None and token_atual[0] != 'RBRACE':
            self.parse_feature()
            self.match("SEMI")
            token_atual = self.peek()
        self.match('RBRACE')

    def parse_feature(self):
        self.match("OBJECT_ID")

        token_atual = self.peek()
        if token_atual is not None and token_atual[0] == 'LPAREN':
            self.match("LPAREN")
            token_atual = self.peek()
            while token_atual is not None and token_atual[0] != 'RPAREN':
                self.match("OBJECT_ID")
                self.match("COLON")
                self.match('TYPE_ID')
                token_atual = self.peek()
                if token_atual is not None and token_atual[0] == 'COMMA':
                    self.match('COMMA')
                    token_atual = self.peek()
            self.match("RPAREN")
            self.match("COLON")
            self.match("TYPE_ID")
            self.match("LBRACE")
            self.parse_expr()
            self.match("RBRACE")

        elif token_atual is not None and token_atual[0] == 'COLON':
            self.match("COLON")
            self.match("TYPE_ID")
            token_atual = self.peek()
            if token_atual is not None and token_atual[0] == 'ASSIGN':
                self.match("ASSIGN")
                self.parse_expr()


                

    def parse_expr(self):
        return self.parse_comparacao()


    def parse_let_decl(self):
        self.match("OBJECT_ID")
        self.match("COLON")
        self.match('TYPE_ID')
        token_atual = self.peek()
        if token_atual is not None and token_atual[0] == 'ASSIGN':
            self.match('ASSIGN')
            self.parse_expr()

    def parse_case_branch(self):
        self.match("OBJECT_ID")
        self.match("COLON")
        self.match('TYPE_ID')
        self.match('DARROW')
        self.parse_expr()

    def parse_primary(self):
        token_atual = self.peek()
        if token_atual is None:
            raise ErroSintatico("Fim inesperado do arquivo, esperava uma expressão")
        tipo, lexema, linha = token_atual

        if tipo == 'Int':
            return self.match('Int')
        elif tipo == 'String':
            return self.match('String')
        elif tipo == 'Bool':
            return self.match('Bool')
        elif tipo == 'OBJECT_ID':
            self.match('OBJECT_ID')
            token_atual = self.peek()
            if token_atual is not None and token_atual[0] == 'LPAREN':
                self.match('LPAREN')
                token_atual = self.peek()
                while token_atual is not None and token_atual[0] != 'RPAREN':
                    self.parse_expr()
                    token_atual = self.peek()
                    if token_atual is not None and token_atual[0] == 'COMMA':
                        self.match('COMMA')
                        token_atual = self.peek()
                return self.match('RPAREN')

            elif token_atual is not None and token_atual[0] == 'ASSIGN':
                self.match('ASSIGN')
                return self.parse_expr()
            
            else:
                #provisorio
                return True
        elif tipo == 'LPAREN':
            self.match('LPAREN')
            self.parse_expr()
            return self.match('RPAREN')
        elif tipo == 'palavra reservada' and lexema == 'if':
            self.match('palavra reservada','if')
            self.parse_expr()
            self.match('palavra reservada','then')
            self.parse_expr()
            self.match('palavra reservada','else')
            self.parse_expr()
            self.match('palavra reservada','fi')
            #provisorio
            return True
        
        elif tipo == 'palavra reservada' and lexema == 'while':
            self.match('palavra reservada','while')
            self.parse_expr()
            self.match('palavra reservada','loop')
            self.parse_expr()
            self.match('palavra reservada','pool')
            #provisorio
            return True
        
        elif tipo == 'LBRACE':
            self.match('LBRACE')
            token_atual = self.peek()
            while token_atual is not None and token_atual[0] != 'RBRACE':
                self.parse_expr()
                self.match('SEMI')
                token_atual = self.peek()
            self.match('RBRACE')
            return True

        elif tipo == 'palavra reservada' and lexema == 'new':
            self.match('palavra reservada','new')
            self.match('TYPE_ID')
            return True

        elif tipo == 'palavra reservada' and lexema == 'isvoid':
            self.match('palavra reservada','isvoid')
            self.parse_expr()
            return True

        elif tipo == 'NEG':
            self.match('NEG')
            self.parse_expr()
            return True
        elif tipo == 'palavra reservada' and lexema == 'not':
            self.match('palavra reservada','not')
            self.parse_expr()
            return True

        elif tipo == 'palavra reservada' and lexema == 'let':
            self.match('palavra reservada','let')
            self.parse_let_decl()
            token_atual = self.peek()
            while token_atual is not None and token_atual[1] != 'in':
                self.match('COMMA')
                self.parse_let_decl()
                token_atual = self.peek()
            self.match('palavra reservada','in')
            self.parse_expr()
            return True

        elif tipo == 'palavra reservada' and lexema == 'case':
            self.match('palavra reservada','case')
            self.parse_expr()
            self.match('palavra reservada','of')
            token_atual = self.peek()
            while token_atual is not None and token_atual[1] != 'esac':
                self.parse_case_branch()
                self.match('SEMI')
                token_atual = self.peek()
            self.match('palavra reservada','esac')
            return True


        elif tipo == 'identificador':
            return self.match('identificador')
        else:
            raise ErroSintatico(f"Erro sintatico na linha {linha}: expressão inesperada, encontrado {tipo} ('{lexema}')")

    def parse_dispatch(self):
        expr = self.parse_primary()
        token_atual = self.peek()
        while token_atual is not None and token_atual[0] in ('DOT','AT'):
            if token_atual[0] == 'DOT':
                self.match('DOT')
            elif token_atual[0] == 'AT':
                self.match('AT')
                self.match('TYPE_ID')
                self.match('DOT')

            self.match('OBJECT_ID')
            self.match('LPAREN')
            token_atual = self.peek()
            while token_atual is not None and token_atual[0] != 'RPAREN':
                self.parse_expr()
                token_atual = self.peek()
                if token_atual is not None and token_atual[0] == 'COMMA':
                    self.match("COMMA")
                    token_atual = self.peek()
            self.match('RPAREN')
            token_atual = self.peek()
        return expr


    def parse_fator(self):
        expr = self.parse_dispatch()
        token_atual = self.peek()
        while token_atual is not None and token_atual[0] in ('TIMES','DIVIDE'):
            if token_atual[0] == 'TIMES':
                self.match('TIMES')
            elif token_atual[0] == 'DIVIDE':
                self.match('DIVIDE')
            self.parse_dispatch()
            token_atual = self.peek()
        return expr

    def parse_termo(self):
        expr = self.parse_fator()
        token_atual = self.peek()
        while token_atual is not None and token_atual[0] in ('PLUS','MINUS'):
            if token_atual[0] == 'PLUS':
                self.match('PLUS')
            elif token_atual[0] == 'MINUS':
                self.match('MINUS')
            self.parse_fator()
            token_atual = self.peek()
        return expr


    def parse_comparacao(self):
        expr = self.parse_termo()
        token_atual = self.peek()
        if token_atual is not None and token_atual[0] in ('LE','LT','EQ'):
            if token_atual[0] == 'LE':
                self.match('LE')
            elif token_atual[0] == 'LT':
                self.match('LT')
            elif token_atual[0] == 'EQ':
                self.match('EQ')
            self.parse_termo()
        return expr


codigo = ler_arquivo("test.cl")
tamanho = len(codigo)
tokens = tokenizar(codigo, tamanho)
p = Parser(tokens)
p.parse_program()
print("Parse concluído com sucesso!")