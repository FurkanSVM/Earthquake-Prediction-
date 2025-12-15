# ASC'leri CSV'ye dönüştürme
import os
import pandas as pd


def convert_asc_to_csv(input_folder, output_folder):
    files = os.listdir(input_folder)
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    for file in files:
        if file.endswith(".asc"):
            input_path = os.path.join(input_folder, file)
            output_path = os.path.join(output_folder, os.path.splitext(file)[0])
            df = pd.read_csv(input_path, delimiter="\t")
            df.to_csv(f"{output_path}.csv", index=False)


input_folder = "/home/furkan/Desktop/MARAS_asd"
output_folder = "/home/furkan/Desktop/MARASSS"

convert_asc_to_csv(input_folder, output_folder)
