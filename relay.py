from cubescrambler import scrambler222, scrambler333, scrambler444, scrambler555, scrambler666, scrambler777, skewbScrambler, pyraminxScrambler, megaminxScrambler, clockScrambler, squareOneScrambler



def main():
    i=input("begin (y/n)? ")
    d = {2:"2x2", 3:"3x3", 4:"4x4", 5:"5x5", 6:"6x6", 7:"7x7", 8:"pyra", 9:"clock", 10:"skewb", 11:"megaminx", 12:"oh", 13:"squan"}
    c = {2:scrambler222.get_WCA_scramble, 3:scrambler333.get_WCA_scramble, 4:scrambler444.get_WCA_scramble, 5:scrambler555.get_WCA_scramble, 6:scrambler666.get_WCA_scramble,
         7:scrambler777.get_WCA_scramble,8:pyraminxScrambler.get_WCA_scramble, 9:clockScrambler.get_WCA_scramble, 10:skewbScrambler.get_WCA_scramble, 11:megaminxScrambler.get_WCA_scramble,
         12:scrambler333.get_WCA_scramble, 13:squareOneScrambler.get_WCA_scramble
         }    
    c2 = {2:scrambler222.get_optimal_scramble, 3:scrambler333.get_random_scramble, 4:scrambler444.get_random_state_scramble, 5:scrambler555.get_WCA_scramble, 6:scrambler666.get_WCA_scramble,
         7:scrambler777.get_WCA_scramble,8:pyraminxScrambler.get_optimal_scramble, 9:clockScrambler.get_efficient_pin_order_scramble, 10:skewbScrambler.get_WCA_scramble, 11:megaminxScrambler.get_WCA_scramble,
         12:scrambler333.get_random_scramble, 13:squareOneScrambler.get_WCA_scramble
         } 
    while True:
        
        i = input("do you want to generate another relay (y/n)? ")
        if i == "y":
            print(d)
            ls=[]
            while True:
                x = input("pick events, enter 0 to quit: ")
                if x == "0":
                    break
                ls.append(x)

            for t in ls:
                print(c[int(t)]())
        if i == "n":
            break
main()