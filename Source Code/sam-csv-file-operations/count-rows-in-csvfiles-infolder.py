
import os
import csv

def count_rows_in_csv_folder(folder_path):
    total_rows = 0
    for filename in os.listdir(folder_path):
        if filename.endswith('.csv'):
            file_path = os.path.join(folder_path, filename)
            with open(file_path, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile)
                header = next(reader, None)  # Skip header row
                row_count = sum(1 for _ in reader)
                print(f"{filename}: {row_count} rows")
                total_rows += row_count
    print(f"\nTotal rows across all CSV files: {total_rows}")

# Example usage:
folder_path = r'D:\\Sam-AlgoQuant\\Project-samkconnect-Dec25\\Source Data\\Historical-India-VIX'  # Replace with your folder path
count_rows_in_csv_folder(folder_path)
