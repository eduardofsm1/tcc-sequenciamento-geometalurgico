# Comparação de softwares de sequenciamento de lavra com modelo de blocos geometalúrgico

Dados e códigos do Trabalho de Conclusão de Curso de Eduardo Felipe Sousa Moreira e Vicenzo Zoia Contarine
(Engenharia de Minas, Universidade Federal de Minas Gerais, 2026), orientado pelo Prof. Dr. Douglas Batista Mazzinghy.

Os notebooks reproduzem, a partir dos dados deste repositório, os números, as tabelas e as figuras da monografia:
preparação do modelo de blocos, cava ótima de referência e regra de Taylor, comparação das cavas finais e dos
pushbacks, avanço vertical, produção, alimentação da usina e VPL equalizado dos três softwares.

Os softwares de sequenciamento não são identificados e são chamados de A, B e C, como na monografia. Os resultados
de cada um estão em um formato padronizado, comum aos três, gerado a partir dos arquivos exportados de cada software.

## Estrutura

```
dados/
  modelo_blocos.csv.gz           modelo de blocos geometalúrgico expandido (332.956 blocos), CSV compactado
  furos_sondagem.out             amostras dos furos de sondagem (formato GSLIB)
  premissas.yaml                 premissas econômicas e operacionais (Tabelas 2 e 3)
  sequenciamentos/
    software_X_blocos.csv        um bloco por linha: coordenadas, pushback e ano de lavra
    software_X_bancadas.csv      massa lavrada da cava por ano, pushback e bancada
    software_X_anual.csv         massas por destino, retomada, estoque, teor e cobre recuperado por ano
notebooks/
  01_modelo_de_blocos.ipynb      Equações 1 a 5, ponto de equilíbrio, teor por banco; Figuras 3, 4 e 13
  02_cava_de_referencia.ipynb    cava ótima de referência (fecho máximo) e regra de Taylor (Equação 6)
  03_cavas_e_pushbacks.ipynb     Tabelas 7 e 8; Figuras 5 a 8 e 10
  04_producao_usina_e_vpl.ipynb  Equações 7 e 8; Tabelas 6, 9 e 10; Figuras 9, 11, 12 e 14
tcc/                             funções usadas pelos notebooks
resultados/
  figuras/                       figuras geradas pelos notebooks
  tabelas/                       tabelas geradas pelos notebooks (CSV)
```

As Figuras 1 e 2 da monografia são esquemas conceituais e não são geradas por código.

## Como reproduzir

1. Instale o Python 3.11 ou mais recente.
2. Na pasta do repositório, instale as dependências:

   ```
   pip install -r requirements.txt
   ```

   No Windows, se a exportação das Figuras 5 a 8 travar, use `pip install kaleido==0.1.0.post1`.
3. Abra os notebooks com o Jupyter (`jupyter lab` ou `jupyter notebook`) e rode na ordem, de 01 a 04.
   Cada notebook pode ser rodado de forma independente. As figuras e tabelas são gravadas em `resultados/`.

O notebook 01 leva alguns minutos por causa da Figura 4 (vista 3D do modelo). Os demais rodam em menos de um minuto.

## Dados

**Modelo de blocos.** Deriva do banco de dados público e sintético de um depósito pórfiro de cobre de Garrido et al.
(2020), disponível em https://github.com/exepulveda/geomet_datasets. Em relação ao banco original, o modelo tem:

- densidade calculada pela mineralogia dentro do envelope mineralizado (Equação 1);
- teor recuperável e valores de processo e de estéril de cada bloco (Equações 2 a 4);
- expansão de 300 m em cada lado nas direções X e Y com blocos de estéril, porque a cava ótima de referência
  ultrapassava a borda do modelo original;
- só os blocos com centro abaixo da topografia.

Colunas principais: `x`, `y`, `z` (centro do bloco, m), `orig` (1 = bloco do modelo original), `min` (1 = envelope
mineralizado), `sg` (densidade, t/m³), `ton` (massa, t), `cu` (teor de Cu, %), `rec` (recuperação metalúrgica, %),
`curec` (teor recuperável, %), `vproc` e `vwast` (valores de processo e de estéril, US$), e a mineralogia em % em
massa (`clay`, `cc`, `bn`, `cpy`, `tn`, `mol`, `py`).

**Furos de sondagem.** Arquivo `Drillholes3.out` do conjunto `porphyry_03` do mesmo repositório público.

**Sequenciamentos.** Resultado de cada software com as premissas do cenário final (Tabela 3 da monografia), já
padronizado:

- `software_X_blocos.csv`: blocos dos cinco pushbacks projetados; `ano_lavra` vazio = bloco do pushback que não foi lavrado.
- `software_X_bancadas.csv`: massa lavrada da cava (t) por ano, pushback e cota do centro da bancada.
- `software_X_anual.csv`: por ano, em t, `lavra_t` (lavra da cava, sem retomada), `direto_usina_t`,
  `entrada_pilha_retomada_t` (minério enviado à pilha e depois retomado), `entrada_pilha_total_t` (tudo o que foi
  enviado à pilha), `esteril_t` (inclui o material enviado à pilha e nunca retomado), `retomada_t`, `alimentacao_t`,
  `estoque_fim_ano_t`, `teor_alim_cu_pct`, `cobre_recuperado_t`, e as cotas médias do material lavrado e do minério
  alimentado (m).

O fluxo de caixa e o VPL não fazem parte dos dados: são recalculados nos notebooks com as mesmas premissas para os
três softwares (Equações 7 e 8).

## Licenças

- Código (`tcc/` e notebooks): licença MIT (arquivo `LICENSE`).
- Dados (`dados/`) e resultados (`resultados/`): Creative Commons Atribuição-NãoComercial-CompartilhaIgual 4.0
  Internacional (CC BY-NC-SA 4.0), a mesma do banco de dados de Garrido et al. (2020), do qual derivam
  (arquivo `LICENCA_DADOS.md`).

## Como citar

MOREIRA, E. F. S.; CONTARINE, V. Z. **Comparação de softwares de sequenciamento de lavra com modelo de blocos
geometalúrgico**: dados e códigos. [S. l.]: GitHub, 2026. Disponível em:
https://github.com/eduardofsm1/tcc-sequenciamento-geometalurgico.

Referência do banco de dados original: GARRIDO, M.; SEPÚLVEDA, E.; ORTIZ, J.; TOWNLEY, B. Simulation of synthetic
exploration and geometallurgical database of porphyry copper deposits for educational purposes. Natural Resources
Research, v. 29, n. 6, p. 3527-3545, 2020. DOI: https://doi.org/10.1007/s11053-020-09692-6.

## Uso de ferramentas de IA

Ferramentas de inteligência artificial generativa foram usadas como apoio na escrita dos códigos e na geração de
gráficos e imagens. Todo o material foi revisado pelos autores, e os notebooks foram executados de ponta a ponta para
conferir que reproduzem os valores da monografia.
