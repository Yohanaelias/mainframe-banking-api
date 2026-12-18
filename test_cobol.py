import subprocess

balance = 5000.000
deposit = 250.00

result = subprocess.run(
    ['./deposit'],
    input=f"{balance:.2f}\n{deposit:.2f}\n",
    text=True,
    capture_output=True
)
print("Return code:", result.returncode)
print("Cobol output:",result.stdout.strip())