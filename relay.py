#from cubescrambler import scrambler222, scrambler333, scrambler444, #scrambler555, scrambler666, scrambler777, skewbScrambler, #pyraminxScrambler, megaminxScrambler, clockScrambler, squareOneScrambler
from m import ( scramble_2x2, scramble_3x3, scramble_4x4, scramble_5x5, scramble_6x6, scramble_7x7, scramble_clock, scramble_megaminx, scramble_pyraminx, scramble_skewb, scramble_sq1)


def main():
    i=input("begin (y/n)? ")
    d = {2:"2x2", 3:"3x3", 4:"4x4", 5:"5x5", 6:"6x6", 7:"7x7", 8:"pyra", 9:"clock", 10:"skewb", 11:"megaminx", 12:"oh", 13:"squan"}
    c = {2:scramble_2x2,
         3:scramble_3x3,
         4:scramble_4x4,
         5:scramble_5x5,
         6:scramble_6x6,
         7:scramble_7x7,
         8:scramble_pyraminx,
         9:scramble_clock,
         10:scramble_skewb,
         11:scramble_megaminx,
         12:scramble_3x3,
         13:scramble_sq1
         }    

    while True:
        
        i = input("do you want to generate another relay (y/n)? ")
        if i == "y":
            print(d)
            ls=[]
            while True:
                x = input("pick events, enter 1 to confirm: ")

                if x == "1":
                    break
                ls.append(x)
            k=1
            for t in ls:
                print(k, ": ", c[int(t)]())
                k+=1
        if i == "n":
            break
main()