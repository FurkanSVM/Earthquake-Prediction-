import csv
import random
import os

# Kaydetmek istediğiniz dizin
save_directory = "/home/furkan/Desktop"  # Burayı kendi dizin yolunuzla değiştirin

# Dosya adı
file_name = "random_numbers.csv"

# Tam dosya yolu oluşturma
file_path = os.path.join(save_directory, file_name)

# Rastgele sayıları üretmek
numbers = [random.uniform(0, 20) for _ in range(13000)]

# CSV dosyasına yazma
with open(file_path, mode="w", newline="") as file:
    writer = csv.writer(file)
    for number in numbers:
        writer.writerow([number])

print(f"{len(numbers)} adet rastgele sayı {file_path} dosyasına yazıldı.")
