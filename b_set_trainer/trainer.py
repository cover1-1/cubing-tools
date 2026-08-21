from PIL import Image
from pathlib import Path

d = {1:" R U R' U' R' U2' R U R U' R2' U2 R",
     2: " R' U' R U R U2 R' U' R' U R2 U2' R",
     3 : " R2 U R2' U2 R U2' R U R' U' R U' R2' U2 R U R",
     4 : " R2' U' R2 U2' R' U2 R' U' R U R' U R2 U2' R' U' R"
     }
y=1


img = Image.open(Path(__file__).with_name("b_sets.png"))
img.show()
while y!=0:


    x = int(input("what is the case? "))
    if x == 0:
        break
    st = d[x]
    print()
    print()
    print(st)
    print()
    print()
    y=x
print("succesfully exited")
