from functions.get_file_content import get_file_content

file1 = get_file_content("calculator", "main.py")
file2 = get_file_content("calculator", "pkg/calculator.py")
file3 = get_file_content("calculator", "/bin/cat")
file4 = get_file_content("calculator", "pkg/does_not_exist.py")

print(file1)
print(file2)
print(file3)
print(file4)