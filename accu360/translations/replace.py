from tempfile import NamedTemporaryFile
import shutil
import csv
import os


def replace_in_csv(filename):
	tempfile = NamedTemporaryFile(mode='w', delete=False)
	with open(filename, 'r') as csvfile, tempfile:
		reader = csv.reader(csvfile, delimiter = ',')
		writer =csv.writer(tempfile)
		for row in reader:
			print(row[0])
	
			if "erpnext" in row[0]:
				line = row[0].replace("erpnext", "accu360")
			else:
				line = row[0]
			row = [line, row[1], row[2]]
	
			writer.writerow(row)

	shutil.move(tempfile.name, filename)


count = 0
for i in os.listdir(os.getcwd()):

	print("\n\n\n\n\n\n\n ---------------------------    ", i, "   ----------------------\n\n\n\n\n\n")

	if not i == "bo.csv" and not i == "replace.py":
		
		replace_in_csv(i)
		print("\nUpdated: ", count)
		
	

	count+=1




		
          
