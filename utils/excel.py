import pandas as pd

def generate_excel_file(general_file_name, csv_file_name):
    """Generate Excel file by calling an external script."""
    file_name = general_file_name
    csv_file_name = csv_file_name
    print("[INFO] Generating excel file: {}.xlsx".format(file_name))
    # reading the csv file
    cvsDataframe = pd.read_csv(csv_file_name)
    # creating an output excel file
    resultExcelFile = pd.ExcelWriter('{}.xlsx'.format(file_name))
    # converting the csv file to an excel file
    cvsDataframe.to_excel(resultExcelFile, index=False)
    # saving the excel file
    resultExcelFile._save()