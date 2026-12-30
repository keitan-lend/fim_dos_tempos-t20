# Fim dos Tempos (T20) - Kit de montagem para Foundry v14

> [!IMPORTANT]
> **Projeto de fã, sem fins lucrativos e sem vínculo com a editora.**
> Tormenta 20 é propriedade da [Jambô Editora](https://jamboeditora.com.br/).
> Este módulo não substitui o livro.
>
> **Caso solicitado pela editora esse módulo será tirado do ar imediatamente!**

Material de apoio para mestrar com o livro em mãos. **Não contém a narrativa nem os perigos complexos.** Requer Tormenta20 1.6.7. Recomendado: [tormenta20-correcoes](https://github.com/keitan-lend/tormenta20-correcoes).

## Instalação
Em **Add-on Modules > Install Module**, cole:

`https://github.com/keitan-lend/fim_dos_tempos-t20/releases/latest/download/module.json`

## Uso
Ative o módulo, abra o compêndio **Fim dos Tempos: Aventuras**, escolha a parte e escolha o conteúdo e clique em **Importar**. Os poderes, parceiros e itens também ficam no compêndio próprio.

## Conteúdo (1.0.0)
- **Introdução:** mapas das Colinas Centrais e do Forte Cabeça-de-Martelo.
- **Personagens e vilões:** 22 retratos, Syvarian (duas formas), Torgo e os handouts da introdução.
- **00 - Regras para Grupos:** poderes Nome, Líder e Base, diário, ficha Base do Grupo e a macro **Atualizar Base do Grupo** (restaura os PM para a média dos personagens).
- **01 - Aventura 1:** 3 fichas, 2 parceiros, 2 armas de metal arco-íris e 2 handouts. 
- **02 - Aventura 2:** 6 fichas, 3 parceiros e 4 handouts. X’illirienn, Bhuluk e Gaspar usam ícone padrão.
- **03 - Aventura 3:** 5 fichas e 5 handouts. Só Lorelei tem token próprio.
- **04 - Aventura 4:** mapa da Harpia, Bandoleiro, Cão do Inferno, 9 handouts.

## Metal Arco-Íris
Material especial para armas, em **Extras**. O +1 de dano é automático. Contra habitantes corrompidos das Colinas o total é +6: some os 5 restantes à mão.

## Desenvolvimento
`python scripts/build.py && npm install && npm run pack`
