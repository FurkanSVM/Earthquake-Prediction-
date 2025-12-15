import os
import pandas as pd
from analysistype.field import autoFieldAnalyzer

# building_code = "emaar_nt"
# building_code = "emaar_nt_rt"
building_code = "emaar_se1"
# building_code = "emaar_se2"
# building_code = "yalova_devlet"


# filepath = "records"
# filepath = "/TDG/SHM/Emaar/Data/DataDB/NT/log/Acc_TB"
# filepath = "/TDG/SHM/Emaar/Data/DataDB/NT/log/Acc_RT"
# filepath = "/TDG/SHM/Emaar/Data/DataDB/SE1/log/Acc_TB"
# filepath = "/TDG/SHM/Emaar/Data/DataDB/SE2/log/Acc_TB"
# filepath = "D:/TDG-SHM1/Binalar/Yalova Devlet Hastanesi/Data/Acc_TB"


filepath = "/Users/tdg/Desktop/Caglar/frekans_sonum_aylik_rapor/data/SE1/Acc_TB"


# Get the absolute path using os.path.abspath()
absolute_path = os.path.abspath(filepath)

filenames = os.listdir(filepath)

totalfile = len(filenames)

counter = 0
for file in filenames:
    file_wo = file.split(".")[0]
    if file.split(".")[-1] != "tdms":
        continue

    modal_freqs, modal_damping = autoFieldAnalyzer(filepath, file)

    for i in range(len(modal_freqs)):
        excel_file_name = f"{building_code}_m{i + 1}.xlsx"

        # Check if the Excel file exists
        if os.path.exists(f"outputs/{building_code}/outputs_excel/{excel_file_name}"):
            # Read the existing Excel file into a DataFrame
            df = pd.read_excel(
                f"outputs/{building_code}/outputs_excel/{excel_file_name}"
            )
        else:
            # Create a new DataFrame
            df = pd.DataFrame(columns=["Filename", "Frequency", "Damping"])

        # Define the new row
        new_row = {
            "Filename": file_wo,
            "Frequency": modal_freqs[i],
            "Damping": modal_damping[i],
        }
        df_new_row = pd.DataFrame([new_row])
        # Append the new row to the DataFrame
        # df = df.append(new_row, ignore_index=True)
        df = pd.concat([df, df_new_row], ignore_index=True)

        # Write the updated DataFrame back to the Excel file
        df.to_excel(
            f"outputs/{building_code}/outputs_excel/{excel_file_name}", index=False
        )

        # print(modal_freqs[i], modal_damping[i])

    counter += 1
    print(f"{counter}/{totalfile}")
    print("######################")
