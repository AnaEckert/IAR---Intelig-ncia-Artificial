import numpy as np
import random

class Formiga:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.carregando_item = False

class Ambiente:
    def __init__(self, largura, altura, num_itens, num_formigas):
        self.largura = largura
        self.altura = altura
        
        # Criando a matriz que será nosso ambiente
        self.matriz = np.zeros((largura, altura), dtype=int)
        self.formigas = []
        
        # Distribuindo itens de forma espalhada
        itens_posicionados = 0
        while itens_posicionados < num_itens:
            x_aleatorio = random.randint(0, largura - 1)
            y_aleatorio = random.randint(0, altura - 1)
            # Condição p/ não empilhar itens
            if self.matriz[x_aleatorio][y_aleatorio] == 0:
                self.matriz[x_aleatorio][y_aleatorio] = 1
                itens_posicionados += 1
                
        for _ in range(num_formigas):
            x_aleatorio = random.randint(0, largura - 1)
            y_aleatorio = random.randint(0, altura - 1)
            self.formigas.append(Formiga(x_aleatorio, y_aleatorio))

    def calcular_vizinhanca(self, x, y, raio=1):
        N = 0
        C = (2 * raio + 1)**2 - 1
        
        for dx in range(-raio, raio + 1):
            for dy in range(-raio, raio + 1):
                if dx == 0 and dy == 0: continue
                
                nx = (x + dx) % self.largura
                ny = (y + dy) % self.altura
                if self.matriz[nx][ny] == 1:
                    N += 1
        return N, C

    def executar_iteracao(self):
        # executando uma iteracao para todas as formigas

        for formiga in self.formigas:
            N, C = self.calcular_vizinhanca(formiga.x, formiga.y)
            
            if formiga.carregando_item:
                if self.matriz[formiga.x][formiga.y] == 0:
                    prob_largar = (N / C)**2 
                    if random.random() <= prob_largar:
                        self.matriz[formiga.x][formiga.y] = 1
                        formiga.carregando_item = False
            else:
                if self.matriz[formiga.x][formiga.y] == 1:
                    prob_pegar = (1 - (N / C))**8
                    if random.random() <= prob_pegar:
                        self.matriz[formiga.x][formiga.y] = 0
                        formiga.carregando_item = True

        # deslocamento posterior ao pegar/largar
        movimentos = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        dx, dy = random.choice(movimentos)
        
        formiga.x = (formiga.x + dx) % self.largura
        formiga.y = (formiga.y + dy) % self.altura

def imprimir_matriz_terminal(matriz, titulo):
    
    print(f"\n--- {titulo} ---")
    
    borda = "-" * (len(matriz[0]) * 2 + 2)
    print(borda)
    
    for linha in matriz:
        linha_formatada = "".join(["1 " if celula == 1 else "  " for celula in linha])
        print(f"|{linha_formatada}|")
        
    print(borda)


if __name__ == "__main__":
    LARGURA, ALTURA = 50, 50
    NUM_ITENS = 600
    NUM_FORMIGAS = 50
    ITERACOES = 300000

    ambiente = Ambiente(LARGURA, ALTURA, NUM_ITENS, NUM_FORMIGAS)

    imprimir_matriz_terminal(ambiente.matriz, "Estado Inicial (Itens espalhados)")

    for i in range(ITERACOES):
        ambiente.executar_iteracao()
        
        if i > 0 and i % 10000 == 0:
            print(f"Iteração {i} concluída...")


    print("\nIniciando fase de descarregamento e retirada das formigas...")
    
    # Enquanto houver formigas na lista
    while len(ambiente.formigas) > 0:
        # Percorremos a lista de trás para frente para remover itens com segurança
        for i in range(len(ambiente.formigas) - 1, -1, -1):
            formiga = ambiente.formigas[i]
            
            if not formiga.carregando_item:
                ambiente.formigas.pop(i)
                continue
            
            N, C = ambiente.calcular_vizinhanca(formiga.x, formiga.y)
            f = N / C
            
            if ambiente.matriz[formiga.x][formiga.y] == 0:
                prob_largar = (N / C)**2
                
                if random.random() < prob_largar:
                    ambiente.matriz[formiga.x][formiga.y] = 1
                    formiga.carregando_item = False
                    ambiente.formigas.pop(i)
                    continue
            
            movimentos = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            dx, dy = random.choice(movimentos)
            formiga.x = (formiga.x + dx) % ambiente.largura
            formiga.y = (formiga.y + dy) % ambiente.altura

    imprimir_matriz_terminal(ambiente.matriz, f"Agrupamento após {ITERACOES} iterações")


    # entender limiar 0.3 e entender pq raio = 5 fica tudo espalhado