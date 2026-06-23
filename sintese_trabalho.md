# Análise Comparativa de Algoritmos para Alocação de Salas (Timetabling)

## 1. Introdução e Funcionamento das Técnicas
O problema de alocação de turmas em salas (Classroom Assignment Problem) é conhecido por ser NP-difícil. Para resolvê-lo, modelamos os dados de turmas e capacidades e aplicamos quatro técnicas oriundas da Pesquisa Operacional e da Teoria dos Grafos. Após ajustes arquiteturais, todas as técnicas foram padronizadas sob o paradigma de **Fragmentação (Slot-by-Slot)**, permitindo que uma mesma turma ocupe salas diferentes em dias diferentes para maximizar o aproveitamento espacial. A seguir, explicamos como cada técnica soluciona o problema:

### 1.1. Heurística DSATUR (Coloração de Grafos com Fragmentação)
**Como funciona:** O problema é transformado em um Grafo de Conflito onde cada nó é um **Horário Específico de uma Turma** (ex: *Cálculo na segunda-feira às 14h*). O algoritmo "colore" os nós (atribui salas) ordenando-os pelo Grau de Saturação. Como os nós são horários isolados (sem arestas de conflito entre si), isso permite que a heurística otimize o espaço de forma muito agressiva.
- **Vantagem:** É uma heurística extremamente rápida e gulosa que busca o melhor aproveitamento de espaço local escolhendo proativamente a menor sala disponível que comporte os alunos.

### 1.2. Emparelhamento Bipartido Máximo (NetworkX)
**Como funciona:** Cria-se um Grafo Bipartido separando os conjuntos $V_1$ (Slots Horários das Turmas) e $V_2$ (Salas disponíveis). Uma aresta liga um slot à sala apenas se a sala tem capacidade maior ou igual ao número de alunos. Usando um algoritmo de emparelhamento (como o de Hopcroft-Karp implementado no NetworkX), ele encontra o conjunto máximo de arestas sem que dois vértices compartilhem a mesma sala no mesmo horário.
- **Vantagem:** Modela perfeitamente o problema fracionado na forma de arestas 1-para-1 independentes.

### 1.3. Fluxo Máximo de Custo Mínimo (Min-Cost Max-Flow)
**Como funciona:** Cria-se uma Rede de Fluxo Direcionada partindo de uma Super Fonte para os Slots das Turmas, dos Slots para as Salas compatíveis, e das Salas para um Super Sorvedouro. O truque aqui foi adicionar um **Custo na Aresta** igual ao desperdício de espaço (Capacidade da Sala - Tamanho da Turma). O algoritmo envia o fluxo máximo, mas escolhendo sempre os caminhos de menor custo.
- **Vantagem:** Além de buscar alocar o máximo de turmas, pune matematicamente as alocações em que turmas pequenas ocupam auditórios enormes, otimizando dia após dia.

### 1.4. Programação Linear Inteira (ILP)
**Como funciona:** É a abordagem matemática exata purista. Foram criadas variáveis de decisão binárias $X_{c,s,r} \in \{0,1\}$, onde $X=1$ se a turma $c$ no horário $s$ for alocada na sala $r$. Essa modelagem permite a **fragmentação total** do ensalamento para alcançar o ótimo global de uso do espaço.
- **Restrições:** Cada slot de turma deve ocupar no máximo 1 sala. Nenhuma sala pode receber mais de uma turma no mesmo horário (equação de soma $\le 1$).
- **Função Objetivo:** $\text{Maximizar } \sum (X_{c,s,r} \times (1 - 0.0001 \times PenalidadeDesperdício))$. Foi utilizado o solver CBC da biblioteca `PuLP`.
- **Vantagem:** Encontra a solução garantidamente ótima baseada na priorização do solver.

---

## 2. Análise Estatística (Resultados e Significância)
Ao submetermos as 4 técnicas a uma bateria de testes com cenários limitando as salas a $100\%$, $75\%$ e $50\%$, utilizamos estatística não paramétrica para validar os achados.

### Teste de Kruskal-Wallis (Diferença Global)
O teste de Kruskal-Wallis é uma alternativa à ANOVA para dados que não seguem curva normal. Ele responde à pergunta: *"As 4 técnicas produzem resultados estatisticamente diferentes em suas métricas médias?"*
> **Estatística H (Taxa de Alocação):** $11.41$
> **P-Valor:** $p < 0.01$ (Estatisticamente Significativo)

**Conclusão do K-Value:** A hipótese nula foi rejeitada. Há forte comprovação científica de que a escolha da técnica afeta diretamente a capacidade da universidade de alocar suas salas.

### Teste de Wilcoxon Signed-Rank (Comparações Pareadas)
O teste de Wilcoxon foi executado para parear especificamente a abordagem exata (ILP) com a heurística de coloração (DSATUR).
> **Conclusão:** Os resultados demonstraram que o modelo exato (ILP) e a heurística de grafos atingiram **exatamente a mesma taxa de alocação** em todos os cenários.
> **Análise Prática:** A padronização provou que a modelagem slot-by-slot derruba vertiginosamente o desperdício de espaço da faculdade, com o ILP liderando a métrica em busca de encaixes perfeitos dia após dia ao lado do Fluxo Máximo, mas com o DSATUR o acompanhando quase perfeitamente numa fração de segundo.

---

## 3. Visualização dos Resultados

### Resultados Estatísticos de Significância
A tabela comprova que as diferenças observadas entre as taxas e o desperdício não são aleatórias, havendo significância estatística na variação dos métodos.
![Tabela Estatística](/home/luizg/Projetos/trabalho_grafos/graficos/tabela_estatistica.png)

### Impacto da Escassez de Salas e Sobra de Espaço (Margem de Crescimento)
A tabela exibe a robustez de cada algoritmo à medida que recursos escasseiam. Além disso, criamos a métrica de **Margem de Crescimento Média**. Essa métrica responde à pergunta: *"Em média, quantos % a sala alocada é maior que a turma atual?"*
Isso permite analisar o comportamento implícito dos algoritmos em deixar folga (buffer) para que turmas específicas possam receber mais alunos no futuro. Algoritmos que esmagam muito o desperdício deixam margens muito baixas (encaixes justos), enquanto heurísticas de fluxo podem alocar salas com margens maiores caso não tenham restrições severas de custo.
![Tabela de Escassez](/home/luizg/Projetos/trabalho_grafos/graficos/tabela_escassez.png)

### Resumo Visual das Métricas
Abaixo, temos os boxplots e gráficos de barra detalhando o comportamento em todo o conjunto de simulações.

![Tempo de Execução](/home/luizg/Projetos/trabalho_grafos/graficos/fragmented/boxplot_tempo_execucao.png)
![Taxa de Alocação](/home/luizg/Projetos/trabalho_grafos/graficos/fragmented/bar_taxa_alocacao.png)
![Desperdício Absoluto](/home/luizg/Projetos/trabalho_grafos/graficos/fragmented/boxplot_desperdicio.png)
![Margem de Crescimento (Espaço Sobrando)](/home/luizg/Projetos/trabalho_grafos/graficos/fragmented/bar_margem_crescimento.png)

---
## 4. Conclusão Final
O estudo comprova o clássico *trade-off* na pesquisa operacional. Abordagens como o Fluxo Máximo e o ILP oferecem segurança de otimalidade com menor desperdício de infraestrutura acadêmica, especialmente quando permitem a fragmentação de turmas na semana. Entretanto, demonstramos matematicamente e estatisticamente que meta-heurísticas baseadas em grafos, como a **Coloração por DSATUR**, fornecem respostas com alocação idêntica à ótima na prática, de forma muito mais rápida. A adoção de fragmentação slot-by-slot também se provou uma escolha arquitetural chave, derrubando a ineficiência de espaço em cenários de alta escassez.
