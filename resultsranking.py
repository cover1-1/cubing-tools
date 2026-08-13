import re

filename = "data.txt"

numbers = []

with open(filename, "r", encoding="utf-8") as f:
    for line in f:
        # find all decimal numbers like 2.13, 10.45, etc.
        matches = re.findall(r"\b\d+\.\d+\b", line)
        
        for m in matches:
            numbers.append(float(m))

print("Total numbers found:", len(numbers))
#print(numbers)  # preview first 20


res = []
for n in numbers:
    if n <= 2.15:
        res.append(n)
res = sorted(res)
c=0
for i in range(1,len(res)):
    if res[i] == res[i-1]:
        c+=1

print(c, len(res),res)

