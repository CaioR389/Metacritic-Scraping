from pathlib import Path
from config import cabeçalho
import pandas as pd


def limpar(pasta="dados"):
    partes = []

    arquivos = sorted(Path(pasta).glob("jogos*.csv"))

    for arq in arquivos:
        df = pd.read_csv(
            arq,
            sep="\t",
            dtype=str,
            keep_default_na=False
        )

        # Substituir valores tbd (to be determinated) por valores nulos para melhor leitura como N/A
        # OBS: Tinha escrito errado no scraping "tdb"
        df = df.replace(["tbd", "tdb"], "")

        # Retira vírgula das extremidades das plataformas (arquivo original poderia esperar mais um valor ser contatenado)
        df.iloc[:, 10] = df.iloc[:, 10].str.strip(" ,\xa0")

        # Retira ',' da quantidade de avaliações (ex: de "1,200" para "1200")
        df.iloc[:, 4] = df.iloc[:, 4].str.replace(",", "", regex=False)
        df.iloc[:, 7] = df.iloc[:, 7].str.replace(",", "", regex=False)

        # Corrigir valores duplicados entre as colunas metascore e userscore
        duplicados = (
            (df.iloc[:, 3] != "") &
            (df.iloc[:, 3] == df.iloc[:, 6])
        )

        for idx in df.index[duplicados]:
            try:
                if float(df.at[idx, df.columns[3]]) > 10:
                    df.at[idx, df.columns[6]] = ""
                else:
                    df.at[idx, df.columns[3]] = ""
            except ValueError:
                pass

        partes.append(df)

    if not partes:
        print("Nenhum arquivo encontrado.")
        return

    # Junta todos os anos
    todos = pd.concat(partes, ignore_index=True)

    # Configura o cabeçalho
    todos.columns = cabeçalho

    # Gera o arquivo geral
    todos.to_csv(
        "dados/dataset_metacritic.csv",
        sep="\t",
        index=False,
        encoding="utf-8"
    )

if __name__ == "__main__":
    limpar()