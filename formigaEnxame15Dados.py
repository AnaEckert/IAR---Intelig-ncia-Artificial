
import random
import math
import numpy as np

TAMANHO_MATRIZ = 50
QTD_FORMIGAS = 50
RAIO = 1
MAX_ITERACOES = 100000

class Formiga:
    def __init__(self, pos):
        self.pos = pos
        self.carregando = False 
        self.dado = None
        
class Dados:
    def __init__(self, pos, valores, peso):
        self.pos = pos
        self.valores = valores
        self.peso = peso # O peso volta, mas apenas como uma "etiqueta" visual

def montarMatriz(tamanho): 
    matrix = [[' ' for _ in range(tamanho + 2)] for _ in range(tamanho + 2)]
    
    for i in range (tamanho + 2):
        for j in range (tamanho + 2):
            if(i == 0 or i == (tamanho + 1) or j == 0 or j == (tamanho + 1 )):
                matrix[i][j] = '#'
    
    return matrix

def mostrarMatriz(matrix):
    for linha in matrix:
        print(' '.join('{:>2}'.format(item) for item in linha))

def moverBordas(pos, dx, dy):
    x, y = pos
    nx = ((x + dx - 1) % TAMANHO_MATRIZ) + 1
    ny = ((y + dy - 1) % TAMANHO_MATRIZ) + 1
    return (nx, ny)

# Função para checar se a posição de movimento é válida
def posicaoValida(matrix, pos):
    dx, dy = pos
    
    if (1 <= dx <= TAMANHO_MATRIZ and 1 <= dy <= TAMANHO_MATRIZ):
        return True
    
    return False

# Função para checar se na posição existe um corpo morto
def posicaoItem(matrix, pos):
    dx, dy = pos
    
    if (matrix[dx][dy].isdigit()):
        return True
    
    return False

# Função para checar se na posição existe uma formiga
def posicaoFormiga(matrix, pos):
    dx, dy = pos
    
    if (matrix[dx][dy] == 'X' or matrix[dx][dy] == '@'):
        return True
    else:
        return False

# Função para checar os itens vizinhos 
def checarItensVizinhos(matrix, pos, dictCorpos, raio=RAIO):
    fx, fy = pos
    itensVizinhos = list()
    
    for dx in range(-raio, raio + 1):
        for dy in range(-raio, raio + 1):
            if dx == dy == 0:
                continue 
            
            nx, ny = fx + dx, fy + dy
            if (1 <= nx <= TAMANHO_MATRIZ and 1 <= ny <= TAMANHO_MATRIZ):
                if (posicaoItem(matrix, (nx, ny))):
                    dado_vizinho = dictCorpos.get((nx, ny))
                    if (dado_vizinho):
                        itensVizinhos.append(dado_vizinho)
    
    return itensVizinhos

def distanciaEuclidiana(dado, vizinhos):
    distancias = []
    for v in vizinhos:
        dx = dado.valores[0] - v.valores[0]
        dy = dado.valores[1] - v.valores[1]
        distancias.append(math.sqrt(dx**2 + dy**2))
    return distancias

# Função para calcular a similaridade
def similaridade(matrix, dado, pos, dictCorpos, raio_base=RAIO, max_expande=3):
    alpha = 5.0
    raio_eff = raio_base
    tentativa = 0
    vizinhos = checarItensVizinhos(matrix, pos, dictCorpos, raio=raio_eff)
    s = len(vizinhos)

    if (s == 0):
        return 0.0
    
    while s <= 3 and tentativa < max_expande:
        tentativa += 1
        raio_eff += 1
        vizinhos = checarItensVizinhos(matrix, pos, dictCorpos, raio=raio_eff)
        s = len(vizinhos)

    distancias = distanciaEuclidiana(dado, vizinhos)

    funcao = 0.0
    for dist in distancias:
        funcao += 1.0 - (dist / alpha)

    resultado = (funcao / s)
    return max(0.0, min(1.0, resultado))

def pegarItem(matrix, dado, dictCorpos):    
    k1 = 0.3

    if (dado):
        f = similaridade(matrix, dado, dado.pos, dictCorpos, raio_base=RAIO, max_expande=3)

        Pp = float((k1 / (k1 + f))**8)
    
        if (random.random() < Pp):
         return True
    
        return False
    
    return False
    
def largarItem(matrix, dado, dictCorpos):
    k2 = 0.6
    
    if (dado):
        f = similaridade(matrix, dado, dado.pos, dictCorpos, raio_base=RAIO, max_expande=3)
        
        Pd = float((f / (k2 + f))**2)
        
        if (random.random() < Pd):
            return True
        
        return False
    return False

def carregarDadosArquivo(nome_arquivo):
    dados_carregados = []
    try:
        with open(nome_arquivo, 'r') as f:
            for linha in f:
                # Ignora linhas que começam com # ou que estão vazias
                if linha.startswith('#') or not linha.strip():
                    continue
                
                partes = linha.strip().split('\t')
                if len(partes) >= 3:
                    vx = float(partes[0])
                    vy = float(partes[1])
                    peso = int(partes[2])
                    dados_carregados.append(((vx, vy), peso))
    except FileNotFoundError:
        print(f"Erro: O arquivo {nome_arquivo} não foi encontrado.")
    return dados_carregados
        
# Função para inserir formigas e corpos
def inserirFormigasCorpos(matrix, listaFormigas, dictCorpos, dados_arquivo):
    # 1. Inserir Formigas
    while len(listaFormigas) != QTD_FORMIGAS:
        pos = tuple(random.randint(1, TAMANHO_MATRIZ) for _ in range (2))
        
        if (posicaoValida(matrix, pos) and not posicaoItem(matrix, pos)):
            dx, dy = pos
            matrix[dx][dy] = 'X'
            nova_formiga = Formiga(pos)
            listaFormigas.append(nova_formiga)

    # 2. Inserir Corpos vindos do arquivo .txt
    for valores, peso in dados_arquivo:
        inserido = False
        while not inserido:
            pos = tuple(random.randint(1, TAMANHO_MATRIZ) for _ in range(2))
            
            # Garante que a posição está livre de outras formigas ou corpos
            if (posicaoValida(matrix, pos) and not posicaoFormiga(matrix, pos) and pos not in dictCorpos):
                dx, dy = pos
                
                # Exibe o rótulo (máscara visual) na matriz
                matrix[dx][dy] = str(peso) 
                
                # Cria o objeto Dados com os valores reais (vx, vy) do arquivo
                dictCorpos[pos] = Dados(pos, valores, peso)
                inserido = True

# Gera a matriz atual do checkpoint
def gerarMatrizAtual(listaFormigas, dictCorpos):
    matriz = [[' ' for _ in range(TAMANHO_MATRIZ + 2)] for _ in range(TAMANHO_MATRIZ + 2)]

    # Bordas
    for i in range(TAMANHO_MATRIZ + 2):
        matriz[0][i] = matriz[TAMANHO_MATRIZ + 1][i] = '#'
        matriz[i][0] = matriz[i][TAMANHO_MATRIZ + 1] = '#'

    # Corpos (Máscara Visual)
    for dado in dictCorpos.values():
        x, y = dado.pos
        matriz[x][y] = str(dado.peso)

    # Formigas
    for formiga in listaFormigas:
        x, y = formiga.pos
        if formiga.carregando:
            matriz[x][y] = '@' #formiga viva carregando 
        else:
            matriz[x][y] = 'X' #formiga viva não carregando

    return matriz

# Função para movimentar as formigas
def movimentarFormigas(matrix, listaFormigas, dictCorpos):
    for formiga in listaFormigas:
        fx, fy = formiga.pos
        
        # A formiga escolhe uma direção e calcula a nova posição
        dx, dy = random.choice([(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)])
        nova_pos = moverBordas((fx, fy), dx, dy)

        # Possibilidade da formiga largar o corpo se estiver carregando
        if (formiga.carregando):
            
            formiga.dado.pos = nova_pos
            formiga.pos = nova_pos
            if (not dictCorpos.get(nova_pos) and largarItem(matrix, formiga.dado, dictCorpos) and not posicaoFormiga(matrix, nova_pos)):
                formiga.carregando = False
                formiga.dado.pos = formiga.pos
                dictCorpos[formiga.dado.pos] = formiga.dado
                formiga.dado = None

        # Possibilidade da formiga pegar um corpo
        else:
            
            # A formiga está em cima de um corpo
            dado = dictCorpos.get(nova_pos)
            if (dado and pegarItem(matrix, dado, dictCorpos)):
                formiga.pos = nova_pos
                formiga.carregando = True
                formiga.dado = dado
                dictCorpos.pop(dado.pos, None)

            # A formiga não está em cima de um corpo e apenas se move
            else:
                formiga.pos = nova_pos

def refinarEntregaFinal(matrix, listaFormigas, dictCorpos):
    print("\nRealizando refino final para formigas carregadas...")
    for formiga in listaFormigas:
        if formiga.carregando:
            entregou = False
            tentativas_refino = 0
            # A formiga tenta por até 500 passos achar um bom lugar
            while not entregou and tentativas_refino < 500:
                tentativas_refino += 1
                fx, fy = formiga.pos
                
                # Movimentação aleatória para buscar um lugar
                dx, dy = random.choice([(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)])
                nova_pos = moverBordas((fx, fy), dx, dy)
                formiga.pos = nova_pos
                
                # Só tenta largar se a posição estiver vazia
                if not dictCorpos.get(nova_pos) and not posicaoFormiga(matrix, nova_pos):
                    # Se a similaridade for alta (ex: > 0.1) ou se as tentativas estiverem acabando
                    f = similaridade(matrix, formiga.dado, nova_pos, dictCorpos)
                    
                    if f > 0.1 or tentativas_refino > 450:
                        formiga.carregando = False
                        formiga.dado.pos = nova_pos
                        dictCorpos[nova_pos] = formiga.dado
                        formiga.dado = None
                        entregou = True
    
def main():
    listaFormigas = []
    dictCorpos = {}

    # 1. Carrega os dados do arquivo informado
    dados_da_base = carregarDadosArquivo('base2.txt')

    if not dados_da_base:
        return

    # 2. Inicialização
    matriz = montarMatriz(TAMANHO_MATRIZ)
    inserirFormigasCorpos(matriz, listaFormigas, dictCorpos, dados_da_base)

    # 3. Loop Principal de Simulação
    for iteracao in range(1, MAX_ITERACOES + 1):
        matriz_atualizada_para_logica = gerarMatrizAtual(listaFormigas, dictCorpos)
        movimentarFormigas(matriz_atualizada_para_logica, listaFormigas, dictCorpos)

        # Captura apenas nos checkpoints para visualização
        if (iteracao % 10000 == 0 or iteracao == 1):
            matriz_visual = gerarMatrizAtual(listaFormigas, dictCorpos)
            print(f"\nIteração: {iteracao} | Itens no chão: {len(dictCorpos)}")
            mostrarMatriz(matriz_visual)

    # 4. TRATAMENTO FINAL (REFINO)
    # Primeiro limpamos a matriz visual para o refino não ler posições antigas de formigas
    matriz_para_refino = montarMatriz(TAMANHO_MATRIZ) 
    
    # Chamamos a função APENAS UMA VEZ. Ela cuidará de todas as formigas carregadas.
    refinarEntregaFinal(matriz_para_refino, listaFormigas, dictCorpos)
                  
    # 5. Exibição FINAL
    matriz_final = gerarMatrizAtual(listaFormigas, dictCorpos)
    print(f"\nIteração FINAL: {MAX_ITERACOES}")
    print(f"--- SIMULAÇÃO E REFINO CONCLUÍDOS ---")
    mostrarMatriz(matriz_final)

if __name__ == "__main__":
    main()