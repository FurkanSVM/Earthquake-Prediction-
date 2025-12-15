import os
import pandas as pd
from analysistype.field import autoFieldAnalyzer

# Define Building Code/Name - Directories will be created with this name
building_code = "emaar_nt"
# building_code = "emaar_nt_rt"
# building_code = "emaar_se1"
# building_code = "emaar_se2"
# building_code = "yalova_devlet"

# Path to Sensor Data -
# filepath = "records"
filepath = "/TDG/SHM/Emaar/Data/DataDB/NT/log/Acc_TB"
# filepath = "/TDG/SHM/Emaar/Data/DataDB/NT/log/Acc_RT"
# filepath = "/TDG/SHM/Emaar/Data/DataDB/SE1/log/Acc_RT_test"
# filepath = "/TDG/SHM/Emaar/Data/DataDB/SE2/log/Acc_TB"
# filepath = "D:/TDG-SHM1/Binalar/Yalova Devlet Hastanesi/Data/Acc_TB"


# Get the absolute path using os.path.abspath()
absolute_path = os.path.abspath(filepath)
filenames = os.listdir(filepath)
totalfile = len(filenames)

counter = 0
for file in filenames:
    file_wo = file.split(".")[0]
    if file.split(".")[-1] != "tdms":
        continue

    results = autoFieldAnalyzer(filepath, file)

    if len(results) == 3:
        modal_freqs = results[0]
        modal_damping = results[1]
        wind_df = results[2]

        #############################################
        # Frequency and Damping
        #############################################

        for i in range(len(modal_freqs)):
            output_dir = f"outputs/{building_code}/outputs_modal"
            # Create the directory if it does not exist
            os.makedirs(output_dir, exist_ok=True)

            excel_file_name = f"{building_code}_m{i + 1}.xlsx"

            # Check if the Excel file exists
            if os.path.exists(
                f"outputs/{building_code}/outputs_modal/{excel_file_name}"
            ):
                # Read the existing Excel file into a DataFrame
                df = pd.read_excel(
                    f"outputs/{building_code}/outputs_modal/{excel_file_name}"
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

            # Append the new row to the DataFrame
            df = df.append(new_row, ignore_index=True)

            # Write the updated DataFrame back to the Excel file
            df.to_excel(
                f"outputs/{building_code}/outputs_modal/{excel_file_name}", index=False
            )

        #############################################
        # Wind
        #############################################
        wind_file_name = f"{building_code}_wind_{file_wo}.txt"
        # Define the output directory and file path
        output_dir = f"outputs/{building_code}/outputs_wind"
        # Create the directory if it does not exist
        os.makedirs(output_dir, exist_ok=True)

        wind_df.to_csv(
            f"outputs/{building_code}/outputs_wind/{wind_file_name}",
            sep="\t",
            index=False,
        )

    elif len(results) == 2:
        modal_freqs = results[0]
        modal_damping = results[1]

        #############################################
        # Frequency and Damping
        #############################################

        for i in range(len(modal_freqs)):
            output_dir = f"outputs/{building_code}/outputs_modal"
            # Create the directory if it does not exist
            os.makedirs(output_dir, exist_ok=True)

            excel_file_name = f"{building_code}_m{i + 1}.xlsx"

            # Check if the Excel file exists
            if os.path.exists(
                f"outputs/{building_code}/outputs_modal/{excel_file_name}"
            ):
                # Read the existing Excel file into a DataFrame
                df = pd.read_excel(
                    f"outputs/{building_code}/outputs_modal/{excel_file_name}"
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
                f"outputs/{building_code}/outputs_modal/{excel_file_name}", index=False
            )

    counter += 1
    print(f"{counter}/{totalfile}")
    print("######################")
