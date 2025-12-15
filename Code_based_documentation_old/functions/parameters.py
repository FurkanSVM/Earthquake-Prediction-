def readParams():
    from pandas import read_csv

    path = "inputs"
    filename = "/params.txt"

    df = read_csv(
        f"{path}{filename}", sep="=", header=None, names=["Parameter", "Value"]
    )

    return df


def readPlotParams():
    from pandas import read_csv

    path = "inputs"
    filename = "/plotparams.txt"

    df = read_csv(
        f"{path}{filename}", sep="=", header=None, names=["Parameter", "Value"]
    )

    return df
